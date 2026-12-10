# Copilot instructions: FDE engagement kit

You are helping a forward-deployed Technical Program Manager turn raw customer conversations into engineering artifacts.

## Non-negotiable rule: cite the customer
- Customer sources live in `customer/`. Every line has an ID like `[T1-L014]`.
- Every item you write (MET, REQ, RISK, ADR, ISSUE) must cite at least one source line ID that supports it, in square brackets, e.g. `[T1-L014] [E1-L003]`.
- Never invent a line ID. If nothing in the sources supports an idea, do not write it as a requirement. Put it under a `## Open questions` heading (no item ID) instead.
- Any number you write (money, percentages, volumes, targets) must appear in a line you cite. If the customer didn't give a number, don't make one up.

## Stakeholder conflicts
- Lines tagged `#conflict/Cxx` are disagreements between stakeholders.
- Never silently pick a side. Each conflict becomes a `RISK` that cites BOTH sides, states the tradeoff, and recommends an option with the owner who must decide.

## Constraints
- Lines tagged `#constraint/Kxx` are hard constraints (security, residency, compliance, integration). Every one must be cited by at least one `ADR`.

## Item format (the validator parses this)
- Items are headings: `### REQ-001: Short title` (also MET-, RISK-, ADR-, ISSUE-). IDs are unique and zero-padded.
- Requirements need at least one acceptance criterion as a bullet starting with `- AC:`.
- Backlog items need `Implements: REQ-001, REQ-002` and `Sources: [..]` lines.
- Write to `engagement/01-problem.md`, `02-spec.md`, `03-adr.md`, `04-risks.md`, `05-backlog.md`.

## Style
Plain, specific language a customer CFO and a customer engineer can both read. No marketing words. Short items.

After writing, run `python -m validator.trace_check` and fix every FAIL before you finish.
