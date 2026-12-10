"""Create GitHub Issues and milestones from engagement/05-backlog.md.

Dry run by default: prints the gh commands. Add --apply to create them.
Each issue body links back to its requirements and the customer lines it came
from, so traceability survives into the engineering backlog.

Usage:
    python scripts/create_issues.py                       # dry run
    python scripts/create_issues.py --apply --repo you/fde-engagement-kit
"""

from __future__ import annotations

import argparse
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from validator.trace_check import CITE_RE, load_items, load_sources  # noqa: E402

MILESTONE_RE = re.compile(r"^##\s+Milestone\s+(?P<name>.+)$")
ISSUE_RE = re.compile(r"^###\s+(?P<id>ISSUE-\d{3})\b")


def milestones_by_issue(backlog: Path) -> dict[str, str]:
    current, out = None, {}
    for line in backlog.read_text(encoding="utf-8").splitlines():
        if m := MILESTONE_RE.match(line):
            current = m.group("name").strip()
        elif (m := ISSUE_RE.match(line)) and current:
            out[m.group("id")] = current
    return out


def run(cmd: list[str], apply: bool) -> None:
    print("$ " + shlex.join(cmd))
    if apply:
        subprocess.run(cmd, check=False)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--engagement", type=Path, default=Path("engagement"))
    p.add_argument("--sources", type=Path, default=Path("customer"))
    p.add_argument("--repo", help="owner/name; defaults to the current gh repo")
    p.add_argument("--apply", action="store_true", help="Actually create milestones and issues")
    args = p.parse_args()

    backlog = args.engagement / "05-backlog.md"
    if not backlog.exists():
        print(f"{backlog} not found. Generate it with .github/prompts/05-backlog.prompt.md first.", file=sys.stderr)
        return 1

    sources = load_sources(args.sources)
    items = load_items(args.engagement)
    reqs = {i.id: i for i in items if i.kind == "REQ"}
    issues = [i for i in items if i.kind == "ISSUE" and i.file == backlog.name]
    milestones = milestones_by_issue(backlog)
    repo = ["--repo", args.repo] if args.repo else []

    for name in dict.fromkeys(milestones.values()):
        api = f"repos/{args.repo}/milestones" if args.repo else "repos/{owner}/{repo}/milestones"
        run(["gh", "api", api, "-f", f"title={name}"], args.apply)

    for issue in issues:
        lines = ["## Implements"]
        for rid in issue.implements:
            req = reqs.get(rid)
            lines.append(f"- **{rid}**: {req.title if req else '(missing requirement!)'}")
        lines += ["", "## Customer evidence"]
        for cid in dict.fromkeys(CITE_RE.findall(issue.body)):
            src = sources.get(cid)
            lines.append(f"> `{cid}` {src.text if src else '(unknown line)'}")
        lines += ["", f"_Generated from `{backlog}` by fde-engagement-kit. Traceability checked in CI._"]
        cmd = ["gh", "issue", "create", *repo, "--title", f"[{issue.id}] {issue.title}", "--body", "\n".join(lines)]
        if issue.id in milestones:
            cmd += ["--milestone", milestones[issue.id]]
        run(cmd, args.apply)

    if not args.apply:
        print(f"\nDry run: {len(issues)} issues. Re-run with --apply to create them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
