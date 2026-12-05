"""Terminology conventions (scripts/terminology.py) hold in every source file."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_no_terminology_violations():
    r = subprocess.run([sys.executable, "scripts/terminology.py"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
