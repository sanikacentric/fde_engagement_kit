---
description: "Draft the pilot specification: requirements with acceptance criteria"
agent: agent
---
Read `customer/` and `engagement/01-problem.md`. Write `engagement/02-spec.md`:

- State the pilot site and mode, with citations.
- Under `## Requirements`, write `### REQ-00n` items. Each has a one-sentence description with citations and at least one `- AC:` acceptance criterion that a tester could check.
- Every line tagged `#pain/Pxx` must be addressed by at least one requirement.
- Where stakeholders disagree (`#conflict/Cxx`), do NOT write a requirement that takes one side. Write the requirement neutrally or leave it for the risk register.
- Put anything unsupported by the sources under `## Open questions`, without an ID.

Then run `python -m validator.trace_check` and fix failures.
