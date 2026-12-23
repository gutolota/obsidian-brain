"""Run setup.sh against a throwaway HOME. A stub git keeps the test offline."""
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
TOKEN = "~/.agents/obsidian-brain"


def install(home: Path, choice: str, git: str = "exit 1") -> str:
    stub = home / "bin"
    stub.mkdir(parents=True, exist_ok=True)
    (stub / "git").write_text(f"#!/bin/sh\n{git}\n")
    (stub / "git").chmod(0o755)
    env = {**os.environ, "HOME": str(home), "PATH": f"{stub}:{os.environ['PATH']}"}
    env.pop("HERMES_HOME", None)
    result = subprocess.run(
        ["bash", str(ROOT / "setup.sh")], input=choice + "\n", env=env, capture_output=True, text=True
    )
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout


def skill_text(folder: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted(folder.rglob("*.md")))


@pytest.mark.parametrize(
    "choice, folder, expected",
    [
        ("1", ".hermes", "${HERMES_HOME:-~/.hermes}/obsidian-brain"),
        ("2", ".claude", "~/.claude/obsidian-brain"),
        ("3", ".agents", TOKEN),
    ],
)
def test_installed_files_point_at_the_agent_data_directory(tmp_path, choice, folder, expected):
    install(tmp_path, choice)
    text = skill_text(tmp_path / folder / "skills")
    config = (tmp_path / folder / "obsidian-brain" / "config.md").read_text(encoding="utf-8")
    assert expected + "/config.md" in text
    # config.md holds a real path, so a script can use it as is.
    assert f"`{tmp_path / folder}/obsidian-brain/knowledge.db`" in config
    if expected != TOKEN:
        assert TOKEN not in text + config


def test_reinstall_keeps_user_data_and_backs_up_edited_skills(tmp_path):
    install(tmp_path, "3")
    data = tmp_path / ".agents" / "obsidian-brain"
    skill = tmp_path / ".agents" / "skills" / "obsidian-brain-learn" / "SKILL.md"
    (data / "brain-rules.md").write_text("my rules\n", encoding="utf-8")
    skill.write_text("my edit\n", encoding="utf-8")

    install(tmp_path, "3")

    assert (data / "brain-rules.md").read_text(encoding="utf-8") == "my rules\n"
    assert skill.read_text(encoding="utf-8") != "my edit\n"
    backups = list((data / "skill-backups").rglob("SKILL.md"))
    assert [b.read_text(encoding="utf-8") for b in backups] == ["my edit\n"]


def test_repository_has_one_skill_source():
    assert not (ROOT / ".claude" / "skills").exists()
    assert "HERMES_HOME" not in skill_text(ROOT / ".agents" / "skills")


@pytest.mark.parametrize("layout", ["skills", "plugins/obsidian/skills"])
def test_companion_skills_install_from_either_layout(tmp_path, layout):
    # The stub git creates one skill in the clone target, its last argument.
    git = f'for d; do :; done; mkdir -p "$d/{layout}/json-canvas"; echo x > "$d/{layout}/json-canvas/SKILL.md"'
    first = install(tmp_path, "2", git)
    assert (tmp_path / ".claude/skills/json-canvas/SKILL.md").is_file()
    assert "already installed" not in first
    assert "already installed" in install(tmp_path, "2", git)
