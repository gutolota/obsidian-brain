"""Skills install one by one, so shared files are copied. The copies must not drift."""
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / ".agents" / "skills"


def test_bundled_scripts_match_root_scripts():
    for name in ("knowledge_base.py", "vault_report.py"):
        root = (ROOT / "scripts" / name).read_bytes()
        assert (SKILLS / "obsidian-brain" / "scripts" / name).read_bytes() == root, name
