.PHONY: validate demo-good demo-bad issues test

validate:      ## Check engagement/ against the customer sources
	python -m validator.trace_check --engagement engagement --json metrics/run-01.json

demo-good:     ## Show a passing reference engagement
	python -m validator.trace_check --engagement examples/good --review-log none

demo-bad:      ## Show what the gate catches in a sloppy AI draft
	python -m validator.trace_check --engagement examples/bad --review-log none || true

issues:        ## Dry-run GitHub issue creation from the backlog
	python scripts/create_issues.py

test:
	pytest -q
