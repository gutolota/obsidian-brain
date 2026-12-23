import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_relative_links_exist():
    links = [t for t in re.findall(r"\]\(([^)#]+)\)", README) if not t.startswith("http")]
    assert links
    assert [t for t in links if not (ROOT / t).exists()] == []


def test_every_skill_is_documented():
    names = [
        re.search(r"^name:\s*(\S+)", p.read_text(encoding="utf-8"), re.M).group(1)
        for p in (ROOT / ".agents/skills").glob("*/SKILL.md")
    ]
    assert len(names) == 17
    assert [n for n in names if f"`/{n}`" not in README] == []


def test_readme_does_not_mention_removed_installers():
    for gone in ("setup.ps1", "adapters/", "{BRAIN_DATA_DIR}"):
        assert gone not in README
