# T2 — Technical deep dive — Northwind Manufacturing (synthetic)

## Attendees: Ingrid Kowalski (IT Director), Tomás Ortega (SAP Lead), Lena Brandt (Security & Compliance), FDE crew. Date: 2026-11-25

[T2-L001] TPM: Let's walk the invoice path end to end, from arrival to posting.
[T2-L002] Tomás: PDFs land in a shared mailbox. A legacy OCR tool reads them and exports a CSV to SAP every night.
[T2-L003] Tomás: OCR is fine on header fields, around 95% accurate. Line items are the problem, closer to 70%. #pain/P04
[T2-L004] Ingrid: Monterrey paper invoices are scanned on a shared plant scanner. The images are often skewed or low resolution. #pain/P04
[T2-L005] Tomás: Duplicate detection today is an exact match on invoice number plus vendor ID. That's why "INV-00123" and "123" both got paid. #pain/P03
[T2-L006] Tomás: The vendor master has about 9,400 active vendors, and roughly 600 duplicate vendor records we know about. #pain/P03
[T2-L007] Tomás: Exception reason codes are messy. SAP has 41 codes and AP uses maybe 8 of them consistently. #pain/P02
[T2-L008] Tomás: The integration layer exposes OData APIs to read POs and goods receipts and to park or post invoices. Rate limit is 50 requests per second.
[T2-L009] Tomás: Parking an invoice means it's staged in SAP but not posted to the ledger. Posting needs a release step.
[T2-L010] Lena: Any solution has to use our Entra ID groups for access. No shared service accounts with standing access. #constraint/K04
[T2-L011] Lena: Audit needs every automated decision logged with who or what made it, and why. Seven-year retention. #constraint/K05
[T2-L012] Lena: Invoice images must not end up in application logs. Supplier bank details are on them. #constraint/K06
[T2-L013] Ingrid: We'd prefer Azure-native services. We already have an Azure OpenAI deployment in Sweden Central approved for internal documents.
[T2-L014] Lena: That approval only covers internal documents. Supplier invoices are third-party data, so the AI review board has to sign off again. #constraint/K03
[T2-L015] Tomás: Here's the problem with Dana's timeline. There's an SAP upgrade freeze from February 1 to April 15. No new integrations go live in that window. #conflict/C02
[T2-L016] Ingrid: Q2 close is end of June, so technically a pilot could go live after April 15. But it's tight.
[T2-L017] TPM: What would you need to see before production go-live?
[T2-L018] Lena: A threat model, a data flow diagram showing where Stuttgart data lives, and the review board approval.
[T2-L019] Ingrid: And a rollback plan. If the AI starts misbehaving, AP has to be able to switch back to the manual process the same day.
