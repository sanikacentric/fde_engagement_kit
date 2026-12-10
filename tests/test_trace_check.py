from pathlib import Path

import pytest

from scripts.number_lines import number_lines
from validator.trace_check import load_items, load_sources, main, numbers_in, run_checks

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "customer"


def checks_for(engagement: Path) -> dict[str, set[str]]:
    findings = run_checks(load_sources(SOURCES), load_items(engagement))
    out: dict[str, set[str]] = {}
    for f in findings:
        out.setdefault(f.check, set()).add(f.item)
    return out


def test_sources_are_numbered_and_tagged():
    sources = load_sources(SOURCES)
    assert len(sources) > 50
    tags = {t for line in sources.values() for t in line.tags}
    assert ("conflict", "C01") in tags and ("constraint", "K01") in tags


def test_good_example_passes():
    assert main(["--sources", str(SOURCES), "--engagement", str(ROOT / "examples/good"), "--review-log", "none"]) == 0


def test_bad_example_fails():
    assert main(["--sources", str(SOURCES), "--engagement", str(ROOT / "examples/bad"), "--review-log", "none"]) == 1


@pytest.mark.parametrize(
    "check,item",
    [
        ("unsupported_items", "REQ-008"),     # invented Coupa integration
        ("invalid_citations", "REQ-005"),     # cites a line that doesn't exist
        ("reqs_missing_ac", "REQ-005"),
        ("unsurfaced_conflicts", "C01"),      # AI silently sided with touchless posting
        ("broken_links", "ISSUE-007"),        # implements a REQ that doesn't exist
        ("ungrounded_numbers", "REQ-008"),    # "$3M a year" from nowhere
    ],
)
def test_bad_example_catches(check, item):
    assert item in checks_for(ROOT / "examples/bad").get(check, set())


def test_constraint_must_be_cited_by_adr(tmp_path):
    good = (ROOT / "examples/good")
    for f in good.glob("*.md"):
        text = f.read_text()
        if f.name == "03-adr.md":
            text = text.replace("[T1-L023]", "")  # drop the EU residency citation
        (tmp_path / f.name).write_text(text)
    assert "K01" in checks_for(tmp_path).get("unhonored_constraints", set())


def test_numbers_ignore_ids_and_years():
    assert numbers_in("### REQ-012: Cut exceptions to 10% by 2026 [T1-L021]") == {"10%"}
    assert numbers_in("Recovered $1.2M of 45,000 invoices") == {"1.2m", "45000"}


def test_number_lines_is_idempotent_and_continues():
    once = number_lines("# Title\n\nA: hello\nB: world\n", "T9")
    assert "[T9-L002] B: world" in once
    twice = number_lines(once + "C: new line\n", "T9")
    assert "[T9-L003] C: new line" in twice and twice.count("[T9-L001]") == 1
