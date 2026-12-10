# Playbook: running a forward-deployed engagement with AI and a traceability gate

A repeatable way for an embedded crew (TPM, engineers, data scientist, designer) to go from first customer call to a build-ready backlog in a day, without losing the customer's trust.

## Day 0: Capture

- Record and transcribe every discovery conversation. Save emails that change decisions.
- Number every source line (`scripts/number_lines.py`). From now on, a line ID is the unit of evidence.
- The TPM tags lines while the conversation is fresh:
  - `#pain/Pxx`: a problem the customer feels, preferably with a number attached
  - `#constraint/Kxx`: something we must not violate (residency, security, integration, approvals)
  - `#conflict/Cxx`: two stakeholders want incompatible things

**Tagging is the human judgment step.** It takes about 15 minutes, and it's what lets the gate hold the AI to account.

## Day 1: Draft with agents, review as a crew

| Step | Prompt | Human review focus |
|---|---|---|
| 1 | `01-problem` | Are the baselines and targets the customer's numbers, not ours? |
| 2 | `02-spec` | Could a tester check every AC? Is anything gold-plated? |
| 3 | `03-adr` | Did we reuse what the customer already runs and has approved? |
| 4 | `04-risks` | Is each conflict stated fairly enough that both stakeholders would sign it? |
| 5 | `05-backlog` | Are the milestones ordered by the customer's real calendar? |

Rules for the crew:
1. **Validate, don't rubber-stamp.** Log every correction in `metrics/corrections.csv`. The correction rate is the honest measure of how much the AI helped.
2. **Conflicts go to the customer, not into the spec.** The AI's job is to make the disagreement visible and propose options. A named stakeholder decides.
3. **Unsupported ideas are open questions.** Take them to the next customer call; don't build them.

## Day 1, evening: Gate and publish

- Open a PR. CI runs `trace_check`. Nothing merges on FAIL.
- `create_issues.py --apply` pushes the backlog. Every issue carries the customer's own words, so an engineer joining in week 3 can see why the work exists.

## Weekly: Measure

Track across engagements:
- First-draft gate failures by check type. This shows where prompts need work.
- Human corrections by type. This shows where the AI is weak.
- Time from first call to an approved backlog.

## Reuse

- Fork this repo per engagement. Keep `validator/` and `.github/` and replace `customer/`.
- When a prompt improvement lands in one engagement, upstream it here so the next crew starts better.
