"""Checks that the validation documents and the tests stay connected."""
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
DOCS = ROOT / "docs" / "validation"


def test_every_requirement_has_an_existing_test():
    requirements = set(re.findall(
        r"^\| (URS-\d+)", (DOCS / "requirements.md").read_text(encoding="utf-8"), re.M))
    rows = dict(re.findall(
        r"^\| (URS-\d+) (.*)$", (DOCS / "tests.md").read_text(encoding="utf-8"), re.M))
    code = "".join(p.read_text(encoding="utf-8") for p in Path(__file__).parent.glob("test_*.py"))
    existing = set(re.findall(r"^def (test_\w+)", code, re.M))

    assert requirements and set(rows) == requirements
    for requirement, row in rows.items():
        named = set(re.findall(r"`(test_\w+)`", row))
        assert named and named <= existing, requirement
