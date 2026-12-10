# Risk register

### RISK-001: Touchless processing vs. human approval of every posting
Marcus wants 80% touchless processing [T1-L016]; Dana requires a human to approve every GL posting [T1-L017] [E1-L003].
- Tradeoff: Full touchless processing maximizes capacity but breaks the CFO's control requirement; per-invoice approval keeps control but changes little for AP.
- Recommendation: Batch approval of fully matched invoices by a named approver (REQ-006), as Marcus suggested [E1-L002]. Revisit touchless processing after the external auditors review the controls. [E1-L004]
- Owner: TPM to confirm with Dana and Marcus.

### RISK-002: Board deadline vs. SAP upgrade freeze
Dana needs pilot numbers for the April 30 board review [E1-L005] [T1-L025], but no integration goes live between February 1 and April 15 [T2-L015] [E1-L006].
- Tradeoff: A live pilot after April 15 leaves about two weeks of data; shadow mode starts sooner but makes no writes.
- Recommendation: Run shadow mode during the freeze and report agreement with AP's actual decisions [E1-L007] [E1-L008].

### RISK-003: AI review board timing
Approval is needed for third-party invoice data and the board meets monthly. [T1-L028] [T2-L014]
- Mitigation: Submit in the first week of the engagement.

### RISK-004: Poor scan quality limits Monterrey extraction
Skewed, low-resolution scans may keep line-item accuracy low. [T2-L004]
- Mitigation: Keep Monterrey out of the Dayton pilot and route low-confidence extractions to humans (REQ-004).
