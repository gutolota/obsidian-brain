"""Skills install one by one, so shared files are copied. The copies must not drift."""
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / ".agents" / "skills"


def test_bundled_scripts_match_root_scripts():
    for name in ("knowledge_base.py", "vault_report.py"):
        root = (ROOT / "scripts" / name).read_bytes()
        assert (SKILLS / "obsidian-brain" / "scripts" / name).read_bytes() == root, name


def test_shared_references_are_identical():
    copies = defaultdict(set)
    for path in SKILLS.glob("*/references/*.md"):
        copies[path.name].add(path.read_bytes())
    assert [name for name, versions in copies.items() if len(versions) > 1] == []
