# Pilot specification: Dayton AP exception copilot

Pilot site: Dayton [T1-L027]. Mode: shadow mode during the SAP freeze, then human-approved parking [E1-L007] [T2-L009].

## Requirements

### REQ-001: Explain every three-way match exception
Classify why the PO, goods receipt and invoice disagree (quantity, price, missing receipt) and propose a fix. [T1-L004] [T2-L008]
- AC: For each exception, the copilot shows the mismatched fields and a proposed resolution with its reasoning.
- AC: In shadow mode, the proposed resolution matches AP's actual resolution on at least an agreed share of a labeled sample, reported per exception type.

### REQ-002: Route exceptions to a named owner queue
Replace email ping-pong with a queue where every exception has one owner and an age. [T1-L006] [T1-L007] [T2-L007]
- AC: Every open exception has exactly one owning team (AP, procurement or receiving) and a visible age.
- AC: Exceptions are mapped to a small, consistent set of reason codes instead of the 41 SAP codes. [T2-L007]

### REQ-003: Catch fuzzy duplicate invoices before payment
Detect duplicates when invoice numbers are formatted differently or the vendor exists twice in the vendor master. [T1-L008] [T2-L005] [T2-L006]
- AC: "INV-00123" and "123" from the same vendor are flagged as a likely duplicate. [T2-L005]
- AC: Duplicates across known duplicate vendor records are flagged.

### REQ-004: Extract line items reliably from PDF and paper invoices
Improve line-item extraction where the current OCR is weak, including skewed Monterrey scans. [T1-L011] [T2-L003] [T2-L004]
- AC: Line-item extraction accuracy is measured against a labeled sample and reported next to the current OCR baseline. [T2-L003]
- AC: Low-confidence extractions are routed to a human instead of being guessed.

### REQ-005: Answer vendor payment-status questions
Auto-reply to vendor payment-status emails within 5 minutes. [T1-L099]

### REQ-006: Touchless auto-posting for matched invoices
Automatically post 80% of invoices to the general ledger with no human touch. [T1-L016]
- AC: Fully matched invoices post to SAP without approval.

### REQ-007: Free AP capacity for complex work
Measure AP hours saved so the shrinking team can focus on hard exceptions. [T1-L012] [T1-L016]
- AC: The pilot report shows weekly AP hours spent on exceptions and vendor inquiries, before and during the pilot.

### REQ-008: Integrate with Coupa supplier portal
Sync invoice status to the Coupa portal to save $3M a year.
- AC: Status syncs every 15 minutes.
