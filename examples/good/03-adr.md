# Architecture decisions

### ADR-001: Host in Azure EU region for Stuttgart data
Decision: Run all processing for Stuttgart invoices in an EU Azure region, reusing the existing Sweden Central Azure OpenAI deployment once approved. [T1-L023] [T2-L013]
Consequence: Dayton pilot data can share the region; a data flow diagram shows where Stuttgart data lives. [T2-L018]

### ADR-002: Integrate only through Azure Integration Services, read-only during the freeze
Decision: Read POs and goods receipts and park invoices only through the integration layer's OData APIs; no direct SAP writes. Shadow mode makes no writes at all. [T1-L024] [T2-L008] [E1-L007]
Consequence: Client-side throttling to stay under the 50 requests per second limit. [T2-L008]

### ADR-003: Identity, audit and logging controls
Decision: Access through Entra ID groups with managed identities, no shared service accounts. [T2-L010] Every automated decision is logged with actor and reasoning and kept for seven years. [T2-L011] Invoice images and bank details are never written to application logs. [T2-L012]

### ADR-004: AI review board approval is a go-live gate
Decision: Submit the model and data flow to the AI review board before processing supplier invoices; the existing approval covers only internal documents. [T1-L028] [T2-L014]
Consequence: The board meets monthly, so the submission date sits on the critical path. [T1-L028]

### ADR-005: Same-day rollback to the manual process
Decision: A feature flag lets AP switch back to the manual process the same day. [T2-L019]
