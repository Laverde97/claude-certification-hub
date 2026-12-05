"""Extraction from documents with varied structures, with and without demonstrations.

TEACHING MODEL. The documents, the strategies and the defaults are teaching choices, not Claude's behaviour. The mock
has a small library of ways to find each field in a document (a strategy per document format). With no examples it
knows only the plain format of each field. A demonstration is a document with its correct extraction: the mock
learns a strategy when running it on the demonstration document reproduces the demonstrated value, and it learns
that null is an acceptable answer for a field when a demonstration shows null and no strategy finds a value there.
When nothing is found: a nullable field gives null, and a field the instructions call "required" is filled with a
typical value, which is a fabricated value when the document has none.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

FIELDS = ("sample_size", "duration_minutes", "cited_year")
DEFAULTS = {"sample_size": 30, "duration_minutes": 60, "cited_year": 2020}   # what a required field gets when nothing is found

_WORDS = {"a": 1, "an": 1, "one": 1, "two": 2, "forty-five": 45, "thirty": 30, "twenty": 20}


def _size_methods(doc):
    m = re.search(r"\bn\s*=\s*(\d+)", doc)
    return int(m[1]) if m else None


def _size_narrative(doc):
    if re.search(r"\b[Aa] dozen (students|volunteers|participants|patients)", doc):
        return 12
    m = re.search(r"\b(\d+) (students|volunteers|participants|patients)", doc)
    return int(m[1]) if m else None


def _duration_standard(doc):
    m = re.search(r"Duration:\s*(\d+) minutes", doc)
    return int(m[1]) if m else None


def _duration_informal(doc):
    low = doc.lower()
    if "two and a half hours" in low:
        return 150
    if re.search(r"an hour and a half", low):
        return 90
    if re.search(r"a couple of hours", low):
        return 120
    if re.search(r"half an hour", low):
        return 30
    if re.search(r"about an hour|an hour\b", low):
        return 60
    m = re.search(r"\b(forty-five|thirty|twenty) minutes", low)
    if m:
        return _WORDS[m[1]]
    m = re.search(r"(?<!duration: )\b(\d+) minutes", low)
    return int(m[1]) if m else None


def _cite_inline(doc):
    m = re.search(r"\([A-Z][\w&. ]*?,? (\d{4})\)", doc)
    return int(m[1]) if m else None


def _cite_numeric(doc):
    ref = re.search(r"\[(\d+)\]", doc)
    if not ref:
        return None
    entry = re.search(rf"^{ref[1]}\. [^(\n]*\((\d{{4}})\)", doc, re.M)
    return int(entry[1]) if entry else None


STRATEGIES = {
    "sample_size": {"methods": _size_methods, "narrative": _size_narrative},
    "duration_minutes": {"standard": _duration_standard, "informal": _duration_informal},
    "cited_year": {"inline": _cite_inline, "numeric": _cite_numeric},
}
BASE_KNOWN = {"sample_size": {"methods"}, "duration_minutes": {"standard"}, "cited_year": {"inline"}}


@dataclass(frozen=True)
class Doc:
    did: str
    text: str
    truth: dict[str, int | None]


DOCS = (
    Doc("t01", "Methods: n = 48 participants. Duration: 90 minutes.\nThe main effect was reported earlier (Okafor, 2019).", dict(sample_size=48, duration_minutes=90, cited_year=2019)),
    Doc("t02", "We followed 62 volunteers through the programme. Each session lasted about an hour and a half. The effect matches earlier work (Lindqvist, 2017).", dict(sample_size=62, duration_minutes=90, cited_year=2017)),
    Doc("t03", "Methods: n = 35. Duration: 45 minutes. The headline effect was first shown in [2].\n\nReferences\n1. Hale, J. (2015) Sleep and recall.\n2. Reyes, M. (2021) Timing effects.", dict(sample_size=35, duration_minutes=45, cited_year=2021)),
    Doc("t04", "A dozen students took part. The test took roughly half an hour. See [1] for the design.\n\nReferences\n1. Baptiste, L. (2018) Test design.", dict(sample_size=12, duration_minutes=30, cited_year=2018)),
    Doc("t05", "Methods: n = 120. The task took a couple of hours. Reported before (Haddad, 2020).", dict(sample_size=120, duration_minutes=120, cited_year=2020)),
    Doc("t06", "Duration: 20 minutes. The earlier result (Ng, 2016) was confirmed. Group size was not recorded.", dict(sample_size=None, duration_minutes=20, cited_year=2016)),
    Doc("t07", "Methods: n = 80. The write-up gives no timing and cites no earlier work.", dict(sample_size=80, duration_minutes=None, cited_year=None)),
    Doc("t08", "We enrolled 75 patients; each visit took forty-five minutes. Background is in [1].\n\nReferences\n1. Cohen, R. (2019) Visit length.", dict(sample_size=75, duration_minutes=45, cited_year=2019)),
    Doc("t09", "Methods: n = 60. A session ran two and a half hours. Prior result (Abara, 2022).", dict(sample_size=60, duration_minutes=150, cited_year=2022)),
    Doc("t10", "We tested 54 participants for 30 minutes each (Silva & Roy, 2014).", dict(sample_size=54, duration_minutes=30, cited_year=2014)),
    Doc("t11", "Short note: results are pending.", dict(sample_size=None, duration_minutes=None, cited_year=None)),
    Doc("t12", "Methods: n = 200. Duration: 10 minutes. Original study [1].\n\nReferences\n1. Zhou, W. (2013) First trial.", dict(sample_size=200, duration_minutes=10, cited_year=2013)),
)


@dataclass(frozen=True)
class Demo:
    text: str
    answer: dict[str, int | None]


DEMOS = (
    Demo("Methods: n = 40. Duration: 50 minutes. Prior work (Park, 2012).", dict(sample_size=40, duration_minutes=50, cited_year=2012)),
    Demo("Methods: n = 26. Duration: 15 minutes. Prior work (Ruiz, 2011).", dict(sample_size=26, duration_minutes=15, cited_year=2011)),
    Demo("We followed 18 volunteers. A session lasted about an hour. Design from [1].\n\nReferences\n1. Ito, K. (2016) Session design.", dict(sample_size=18, duration_minutes=60, cited_year=2016)),
    Demo("Pilot note. Nothing has been recorded yet.", dict(sample_size=None, duration_minutes=None, cited_year=None)),
)


@dataclass
class Learned:
    known: dict[str, set[str]] = field(default_factory=lambda: {k: set(v) for k, v in BASE_KNOWN.items()})
    null_ok: set[str] = field(default_factory=set)


def learn(demos: tuple[Demo, ...]) -> Learned:
    st = Learned()
    for d in demos:
        for fld, value in d.answer.items():
            hits = {name for name, fn in STRATEGIES[fld].items() if fn(d.text) == value}
            if value is None:
                if not any(fn(d.text) is not None for fn in STRATEGIES[fld].values()):
                    st.null_ok.add(fld)
            else:
                st.known[fld] |= hits
    return st


def extract(doc: str, learned: Learned, required: bool) -> dict[str, int | None]:
    out: dict[str, int | None] = {}
    for fld in FIELDS:
        value = None
        for name, fn in STRATEGIES[fld].items():
            if name in learned.known[fld] and (value := fn(doc)) is not None:
                break
        if value is None and required and fld not in learned.null_ok:
            value = DEFAULTS[fld]
        out[fld] = value
    return out


def measure(demos: tuple[Demo, ...] = (), required: bool = False) -> dict[str, float | int]:
    learned = learn(demos)
    correct = null = wrong = fabricated = present = absent = 0
    for d in DOCS:
        got = extract(d.text, learned, required)
        for fld in FIELDS:
            truth, v = d.truth[fld], got[fld]
            if truth is None:
                absent += 1
                fabricated += v is not None
                correct += v is None
            else:
                present += 1
                correct += v == truth
                null += v is None
                wrong += v is not None and v != truth
    return {"fields": present + absent, "correct": correct, "null_rate": null / present, "wrong_rate": wrong / present,
            "fabricated_rate": fabricated / absent, "null": null, "wrong": wrong, "fabricated": fabricated, "present": present, "absent": absent}
