"""Security and privacy: nothing private or sensitive is tracked or published."""
from __future__ import annotations

import re
import subprocess

import pytest

from conftest import ROOT, SITE

# Personal folder names are not written here: they are read from an untracked local file.
_LOCAL = ROOT / "_private" / "private_patterns.txt"
_EXTRA = [re.escape(x) for x in _LOCAL.read_text(encoding="utf-8").splitlines() if x.strip()] if _LOCAL.exists() else []
PRIVATE_PATH = re.compile("(" + "|".join([r"/mnt/c/Users/", r"C:\\\\?Users\\\\?", r"/home/[a-z]", *_EXTRA]) + ")", re.I)
SECRET = re.compile(r"(sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.)[A-Za-z0-9.-]+\.[a-z]{2,}")
# Files allowed to mention local paths for operational reasons (documented exceptions).
PATH_ALLOWLIST = {"tests/unit/test_privacy.py"}


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [f for f in out.splitlines() if f]


def test_gitignore_protects_sensitive_material():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ("_private/", ".env", "*.pdf", "_site/", "node_modules/", ".venv/"):
        assert pattern in gi, pattern
    ignored = subprocess.run(["git", "check-ignore", "_private/x", ".env", "guide.pdf", "en/_shared/x"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    assert ignored == ["_private/x", ".env", "guide.pdf", "en/_shared/x"]


def test_no_pdf_or_private_files_would_be_committed():
    files = tracked_files()
    assert not [f for f in files if f.lower().endswith(".pdf")]
    assert not [f for f in files if f.startswith("_private/") or f == ".env"]


def test_tracked_text_has_no_secrets_private_paths_or_emails():
    problems = []
    for f in tracked_files():
        p = ROOT / f
        if p.suffix in {".png", ".jpg", ".ico", ".woff"} or not p.is_file() or f.startswith("node_modules/"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        if SECRET.search(text):
            problems.append(f"secret-like token in {f}")
        if f not in PATH_ALLOWLIST and PRIVATE_PATH.search(text):
            problems.append(f"absolute personal path in {f}")
        for m in EMAIL.finditer(text):
            if "noreply" not in m.group(0):
                problems.append(f"email address in {f}: {m.group(0)}")
    assert not problems, "\n".join(problems)


@pytest.mark.site
def test_rendered_site_has_no_private_material(site):
    problems = []
    for p in site.rglob("*"):
        if p.is_dir():
            continue
        rel = p.relative_to(site).as_posix()
        if p.suffix.lower() == ".pdf" or "_private" in rel or p.name == ".env":
            problems.append(f"private file published: {rel}")
        if p.suffix in {".html", ".json", ".js", ".css", ".xml", ".txt"}:
            text = p.read_text(encoding="utf-8", errors="ignore")
            if SECRET.search(text):
                problems.append(f"secret-like token in {rel}")
            if PRIVATE_PATH.search(text):
                problems.append(f"absolute personal path in {rel}")
    assert not problems, "\n".join(problems[:20])
