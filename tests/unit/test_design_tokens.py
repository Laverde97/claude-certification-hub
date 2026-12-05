"""WCAG 2.2 contrast checks for the design tokens of both colour schemes."""
from __future__ import annotations

import re

import pytest

from conftest import ROOT


def tokens(name):
    text = (ROOT / "shared" / "css" / f"theme-{name}.scss").read_text(encoding="utf-8")
    return {k: v for k, v in re.findall(r"^\$(cch-[\w-]+):\s*(#[0-9A-Fa-f]{6});", text, re.M)}


def luminance(hex_):
    def ch(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(hex_[i:i + 2]) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# (foreground, background, minimum ratio) — 4.5 for body text, 3 for large text / UI parts
PAIRS = [
    ("cch-text", "cch-bg", 4.5), ("cch-text", "cch-surface", 4.5), ("cch-text", "cch-beige", 4.5),
    ("cch-muted", "cch-bg", 4.5), ("cch-muted", "cch-surface", 4.5), ("cch-muted", "cch-beige", 4.5),
    ("cch-accent", "cch-bg", 4.5), ("cch-accent", "cch-surface", 4.5),
    ("cch-accent-strong", "cch-accent-soft", 4.5),
    ("cch-accent", "cch-beige", 3.0),
    ("cch-accent-strong", "cch-beige", 4.5),  # inline code
]


@pytest.mark.parametrize("scheme", ["light", "dark"])
@pytest.mark.parametrize("fg,bg,minimum", PAIRS)
def test_contrast(scheme, fg, bg, minimum):
    t = tokens(scheme)
    assert contrast(t[fg], t[bg]) >= minimum, f"{scheme}: {fg} on {bg} = {contrast(t[fg], t[bg]):.2f}"


def test_text_on_accent_buttons():
    assert contrast("#FFFFFF", tokens("light")["cch-accent"]) >= 4.5
    assert contrast("#1A1816", tokens("dark")["cch-accent"]) >= 4.5
