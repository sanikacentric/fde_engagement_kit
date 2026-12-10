---
description: "Turn the spec into a milestone backlog ready for GitHub Issues"
agent: agent
---
Read `engagement/02-spec.md`, `engagement/04-risks.md` and `customer/`. Write `engagement/05-backlog.md`.

- Group work under `## Milestone M1: <name>` headings, ordered by the customer's timeline constraints (cite them in the milestone intro if needed).
- Each `### ISSUE-00n: <title>` has `Implements: REQ-...` and `Sources: [..]` lines.
- Every REQ should be implemented by at least one ISSUE. Keep issues small enough for one engineer for 1 to 3 days.

Run `python -m validator.trace_check`, fix failures, then stop. Do not create GitHub issues yourself; the TPM runs `scripts/create_issues.py` after review.
