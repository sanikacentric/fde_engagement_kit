---
description: "Draft architecture decision records that honor every customer constraint"
agent: agent
---
Read `customer/` and `engagement/02-spec.md`. Write `engagement/03-adr.md` with `### ADR-00n` items.

Each ADR has a `Decision:` line and, where useful, a `Consequence:` line, both with citations. Prefer the customer's existing Azure services when the sources mention them.

Every line tagged `#constraint/Kxx` must be cited by at least one ADR. Group related constraints (identity, audit, logging) into one ADR rather than one ADR each.
