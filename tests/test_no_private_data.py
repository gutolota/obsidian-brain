"""Generic guard: tracked files must not carry data from a real machine or person.

Keep personal terms out of this file. A public denylist would itself be the leak.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
PATTERNS = {
    "home path": re.compile(r"/(?:Users|home)/(?!user\b|<)[A-Za-z0-9._-]+"),
    "email": re.compile(r"\b[\w.+-]+@(?!users\.noreply\.github\.com|example\.)[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b", re.I),
    "private IP": re.compile(
        r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3}\b"
    ),
    "token": re.compile(
        r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|"
        r"AIza[\w-]{30,}|xox[baprs]-[A-Za-z0-9-]{20,}|\d{8,10}:[A-Za-z0-9_-]{35})\b"
    ),
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def findings(text: str) -> list[str]:
    return [f"{label}: {m.group(0)}" for label, rx in PATTERNS.items() for m in rx.finditer(text)]


def test_guard_detects_each_kind():
    # Built by concatenation so this file does not trip its own scan.
    samples = {
        "home path": "/Users" + "/alice/notes",
        "email": "alice" + "@" + "mail.test",
        "private IP": "100." + "100.1.2",
        "token": "ghp_" + "a" * 36,
        "private key": "-----BEGIN " + "OPENSSH PRIVATE KEY-----",
    }
    for label, sample in samples.items():
        assert any(f.startswith(label) for f in findings(sample)), label


def test_tracked_files_have_no_private_data():
    names = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, check=True, capture_output=True, text=True
    ).stdout.split("\0")
    bad = {}
    for name in filter(None, names):
        path = ROOT / name
        if path.is_file():
            hits = findings(path.read_text(encoding="utf-8", errors="replace"))
            if hits:
                bad[name] = hits
    assert not bad, bad
