"""Both scripts must skip private notes however the YAML value is written."""
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("script", ["knowledge_base", "vault_report"])
@pytest.mark.parametrize(
    "line",
    [
        "visibility: private",
        'visibility: "private"',
        "visibility: 'secret'",
        "visibility: [private]",
        'visibility: ["private"]',
        "visibility:\n  - private",
        'type: "credential"',
    ],
)
def test_private_markers(script, line):
    pattern = load(script).SENSITIVE_CONTENT_RE
    assert pattern.search(f"---\n{line}\n---\ntexto\n")
    assert not pattern.search("---\nvisibility: public\ntype: idea\n---\ntexto\n")