"""trace_check — traceability gate for AI-generated engagement artifacts.

Rule: every requirement, risk, decision, metric and backlog item an AI agent
writes must cite the customer's own words (line IDs like ``[T1-L014]``).
If it doesn't, the build fails.

Checks (FAIL = exit code 1, WARN = reported only):
  FAIL  unsupported_items     item has no citation at all            -> possibly invented
  FAIL  invalid_citations     cites a line ID that doesn't exist     -> hallucinated source
  FAIL  uncovered_pains       a #pain/Pxx tagged in sources is not addressed by any item
  FAIL  unsurfaced_conflicts  a #conflict/Cxx is not raised as a RISK citing BOTH sides
  FAIL  unhonored_constraints a #constraint/Kxx is not cited by any ADR
  FAIL  reqs_missing_ac       a REQ has no "- AC:" acceptance criterion
  FAIL  broken_links          an ISSUE implements a REQ that doesn't exist
  WARN  ungrounded_numbers    a number in an item doesn't appear in the lines it cites
  WARN  reqs_without_issue    a REQ that no backlog ISSUE implements

Usage:
  python -m validator.trace_check --sources customer --engagement engagement
  python -m validator.trace_check --engagement examples/bad --json metrics/run.json --github
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

LINE_ID_RE = re.compile(r"^\[(?P<id>[A-Z]\d+-L\d{3})\]\s?(?P<text>.*)$")
CITE_RE = re.compile(r"\[([A-Z]\d+-L\d{3})\]")
TAG_RE = re.compile(r"#(pain|conflict|constraint)/([A-Z]\d{2})")
ITEM_HEAD_RE = re.compile(r"^(?P<hashes>#{2,4})\s+(?P<id>(?:REQ|RISK|ADR|ISSUE|MET)-\d{3})\b[:\s-]*(?P<title>.*)$")
HEADING_RE = re.compile(r"^(#{1,4})\s")
AC_RE = re.compile(r"^\s*[-*]\s*AC\d*\s*:", re.IGNORECASE)
IMPLEMENTS_RE = re.compile(r"^\s*(?:[-*]\s*)?Implements\s*:\s*(?P<refs>.+)$", re.IGNORECASE)
REQ_REF_RE = re.compile(r"\bREQ-\d{3}\b")
# Numbers worth grounding: money, percentages, or numbers with 2+ digits.
NUMBER_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?\s?[KkMmBb]?|\d[\d,]*(?:\.\d+)?\s?%|\b\d{2,}[\d,]*(?:\.\d+)?\b")
DATE_LIKE_RE = re.compile(r"\b(19|20)\d{2}\b")


# --------------------------------------------------------------------------- model
@dataclass
class SourceLine:
    id: str
    text: str
    file: str
    tags: list[tuple[str, str]]  # [("pain", "P01"), ...]


@dataclass
class Item:
    id: str
    kind: str
    title: str
    file: str
    body: str
    citations: list[str] = field(default_factory=list)
    has_ac: bool = False
    implements: list[str] = field(default_factory=list)


@dataclass
class Finding:
    check: str
    severity: str  # FAIL | WARN
    item: str
    message: str


# --------------------------------------------------------------------------- parsing
def load_sources(source_dir: Path) -> dict[str, SourceLine]:
    lines: dict[str, SourceLine] = {}
    for path in sorted(source_dir.glob("*.md")):
        for raw in path.read_text(encoding="utf-8").splitlines():
            m = LINE_ID_RE.match(raw.strip())
            if not m:
                continue
            text = m.group("text")
            lines[m.group("id")] = SourceLine(
                id=m.group("id"), text=text, file=path.name, tags=TAG_RE.findall(text)
            )
    return lines


def load_items(engagement_dir: Path) -> list[Item]:
    items: list[Item] = []
    for path in sorted(engagement_dir.glob("*.md")):
        current: Item | None = None
        level = 0
        body: list[str] = []

        def close() -> None:
            if current is None:
                return
            current.body = "\n".join(body)
            current.citations = CITE_RE.findall(current.title + "\n" + current.body)
            current.has_ac = any(AC_RE.match(b) for b in body)
            for b in body:
                im = IMPLEMENTS_RE.match(b)
                if im:
                    current.implements += REQ_REF_RE.findall(im.group("refs"))
            items.append(current)

        for raw in path.read_text(encoding="utf-8").splitlines():
            head = ITEM_HEAD_RE.match(raw)
            if head:
                close()
                body = []
                level = len(head.group("hashes"))
                item_id = head.group("id")
                current = Item(item_id, item_id.split("-")[0], head.group("title").strip(), path.name, "")
                continue
            plain_head = HEADING_RE.match(raw)
            if current is not None and plain_head and len(plain_head.group(1)) <= level:
                close()
                current, body = None, []
                continue
            if current is not None:
                body.append(raw)
        close()
    return items


# --------------------------------------------------------------------------- checks
def _norm_number(tok: str) -> str:
    return re.sub(r"[\s,$]", "", tok).lower()


def numbers_in(text: str) -> set[str]:
    text = CITE_RE.sub(" ", text)
    text = re.sub(r"\b(?:REQ|RISK|ADR|ISSUE|MET|[A-Z]\d+-L)\-?\d+\b", " ", text)
    text = re.sub(r"\b[PCK]\d{2}\b", " ", text)
    found = set()
    for tok in NUMBER_RE.findall(text):
        if DATE_LIKE_RE.fullmatch(tok.strip()):
            continue
        found.add(_norm_number(tok))
    return found


def run_checks(sources: dict[str, SourceLine], items: list[Item]) -> list[Finding]:
    findings: list[Finding] = []
    if not items:
        return [Finding("no_items", "FAIL", "-", "No REQ/RISK/ADR/ISSUE/MET items found in engagement folder.")]

    req_ids = {i.id for i in items if i.kind == "REQ"}

    # duplicate IDs
    for item_id, n in Counter(i.id for i in items).items():
        if n > 1:
            findings.append(Finding("duplicate_ids", "FAIL", item_id, f"ID used {n} times."))

    for item in items:
        if not item.citations:
            findings.append(Finding("unsupported_items", "FAIL", item.id,
                                    f"'{item.title}' cites no customer source — possibly invented."))
        for cid in item.citations:
            if cid not in sources:
                findings.append(Finding("invalid_citations", "FAIL", item.id,
                                        f"cites [{cid}], which does not exist in the customer sources."))
        if item.kind == "REQ" and not item.has_ac:
            findings.append(Finding("reqs_missing_ac", "FAIL", item.id, "requirement has no '- AC:' line."))
        if item.kind == "ISSUE":
            if not item.implements:
                findings.append(Finding("broken_links", "FAIL", item.id, "backlog item has no 'Implements: REQ-xxx'."))
            for ref in item.implements:
                if ref not in req_ids:
                    findings.append(Finding("broken_links", "FAIL", item.id, f"implements {ref}, which doesn't exist."))

        cited_text = " ".join(sources[c].text for c in item.citations if c in sources)
        grounded = numbers_in(cited_text)
        for num in sorted(numbers_in(item.title + "\n" + item.body) - grounded):
            findings.append(Finding("ungrounded_numbers", "WARN", item.id,
                                    f"number '{num}' does not appear in any line this item cites."))

    # tag coverage
    tag_lines: dict[tuple[str, str], set[str]] = defaultdict(set)
    for line in sources.values():
        for kind, tag in line.tags:
            tag_lines[(kind, tag)].add(line.id)

    cited_by_kind: dict[str, set[str]] = defaultdict(set)
    for item in items:
        cited_by_kind[item.kind].update(item.citations)
    all_cited = set().union(*cited_by_kind.values()) if cited_by_kind else set()

    for (kind, tag), line_ids in sorted(tag_lines.items()):
        if kind == "pain" and not (line_ids & all_cited):
            findings.append(Finding("uncovered_pains", "FAIL", tag,
                                    f"customer pain {tag} ({', '.join(sorted(line_ids))}) is not addressed by any item."))
        if kind == "constraint" and not (line_ids & cited_by_kind["ADR"]):
            findings.append(Finding("unhonored_constraints", "FAIL", tag,
                                    f"constraint {tag} ({', '.join(sorted(line_ids))}) is not cited by any ADR."))
        if kind == "conflict":
            speakers = {sources[l].text.split(":", 1)[0].strip() for l in line_ids}
            surfaced = False
            for risk in (i for i in items if i.kind == "RISK"):
                hit = line_ids & set(risk.citations)
                hit_speakers = {sources[l].text.split(":", 1)[0].strip() for l in hit}
                if len(hit_speakers) >= 2 or (len(speakers) < 2 and hit):
                    surfaced = True
                    break
            if not surfaced:
                findings.append(Finding("unsurfaced_conflicts", "FAIL", tag,
                                        f"stakeholder conflict {tag} between {', '.join(sorted(speakers))} is not raised "
                                        f"as a RISK citing both sides — the AI may have silently picked one."))

    implemented = {r for i in items if i.kind == "ISSUE" for r in i.implements}
    for rid in sorted(req_ids - implemented):
        findings.append(Finding("reqs_without_issue", "WARN", rid, "no backlog ISSUE implements this requirement."))
    return findings


# --------------------------------------------------------------------------- review log
def load_review_log(path: Path | None) -> dict:
    """Human corrections made after the AI drafted the artifacts (metrics/corrections.csv)."""
    if not path or not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as fh:
        rows = [r for r in csv.DictReader(fh) if (r.get("item_id") or "").strip()]
    return {"corrections_total": len(rows), "corrections_by_type": dict(Counter(r["type"].strip() for r in rows))}


# --------------------------------------------------------------------------- reporting
def build_metrics(sources, items, findings, review) -> dict:
    fails = [f for f in findings if f.severity == "FAIL"]
    by_check = Counter(f.check for f in findings)
    kinds = Counter(i.kind for i in items)
    pains = {t for l in sources.values() for k, t in l.tags if k == "pain"}
    uncovered = {f.item for f in findings if f.check == "uncovered_pains"}
    conflicts = {t for l in sources.values() for k, t in l.tags if k == "conflict"}
    unsurfaced = {f.item for f in findings if f.check == "unsurfaced_conflicts"}
    unsupported = {f.item for f in findings if f.check in ("unsupported_items", "invalid_citations")}
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "FAIL" if fails else "PASS",
        "source_lines": len(sources),
        "items_total": len(items),
        "items_by_kind": dict(kinds),
        "items_fully_traced_pct": round(100 * (len(items) - len(unsupported)) / len(items), 1) if items else 0.0,
        "unsupported_or_invalid_items": sorted(unsupported),
        "pain_coverage": f"{len(pains) - len(uncovered)}/{len(pains)}",
        "conflicts_surfaced": f"{len(conflicts) - len(unsurfaced)}/{len(conflicts)}",
        "findings_by_check": dict(by_check),
        **review,
    }


def render_markdown(metrics: dict, findings: list[Finding]) -> str:
    icon = "✅" if metrics["status"] == "PASS" else "❌"
    out = [
        f"## {icon} Traceability check: {metrics['status']}",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Items checked | {metrics['items_total']} ({', '.join(f'{k} {v}' for k, v in sorted(metrics['items_by_kind'].items()))}) |",
        f"| Fully traced to customer words | {metrics['items_fully_traced_pct']}% |",
        f"| Customer pains covered | {metrics['pain_coverage']} |",
        f"| Stakeholder conflicts surfaced | {metrics['conflicts_surfaced']} |",
    ]
    if "corrections_total" in metrics:
        out.append(f"| Human corrections after AI draft | {metrics['corrections_total']} {metrics['corrections_by_type']} |")
    if findings:
        out += ["", "| Severity | Check | Item | Detail |", "|---|---|---|---|"]
        for f in sorted(findings, key=lambda f: (f.severity != "FAIL", f.check, f.item)):
            out.append(f"| {f.severity} | `{f.check}` | {f.item} | {f.message} |")
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Fail the build when AI-written artifacts can't be traced to the customer.")
    p.add_argument("--sources", type=Path, default=Path("customer"))
    p.add_argument("--engagement", type=Path, default=Path("engagement"))
    p.add_argument("--review-log", type=Path, default=Path("metrics/corrections.csv"))
    p.add_argument("--json", type=Path, help="Write metrics JSON here")
    p.add_argument("--github", action="store_true", help="Also write a summary to $GITHUB_STEP_SUMMARY")
    p.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = p.parse_args(argv)

    sources = load_sources(args.sources)
    if not sources:
        print(f"No numbered source lines found in {args.sources}/ — run scripts/number_lines.py first.", file=sys.stderr)
        return 2
    items = load_items(args.engagement)
    findings = run_checks(sources, items)
    if args.strict:
        for f in findings:
            f.severity = "FAIL"
    metrics = build_metrics(sources, items, findings, load_review_log(args.review_log))
    report = render_markdown(metrics, findings)
    print(report)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({**metrics, "findings": [f.__dict__ for f in findings]}, indent=2), encoding="utf-8")
    if args.github and os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(report)
    return 1 if metrics["status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
