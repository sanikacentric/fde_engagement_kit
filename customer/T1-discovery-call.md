# T1 — Discovery call — Northwind Manufacturing (synthetic)

## Attendees: Dana Whitfield (CFO), Marcus Lee (AP Manager), Ingrid Kowalski (IT Director), FDE crew (TPM, engineer). Date: 2026-11-18

[T1-L001] TPM: Thanks for making time. We'd like to understand how supplier invoices flow today and where it hurts most.
[T1-L002] Dana: Short version: we process about 45,000 supplier invoices a month across three plants — Dayton, Monterrey and Stuttgart.
[T1-L003] Marcus: And roughly 22% of them land in exceptions. That's the number that keeps me up at night. #pain/P01
[T1-L004] Marcus: Most exceptions are three-way match failures. The PO, the goods receipt and the invoice don't agree on quantity or price. #pain/P01
[T1-L005] TPM: How long does an exception take to resolve?
[T1-L006] Marcus: Median is 6 days. Some sit for three weeks because nobody knows who owns them. #pain/P02
[T1-L007] Marcus: Exceptions bounce between AP, procurement and the plant receiving dock by email. There's no queue, just inboxes. #pain/P02
[T1-L008] Dana: Which is partly how we paid $1.2M in duplicate invoices last year. Same invoice, submitted twice, with the invoice number formatted differently. #pain/P03
[T1-L009] Dana: We recovered about half of that. The rest is gone.
[T1-L010] Ingrid: Invoices arrive three ways: EDI for our top 200 suppliers, PDF by email for most of the rest, and paper at Monterrey.
[T1-L011] Ingrid: Paper is about 8% of volume but it's by far the worst data quality. #pain/P04
[T1-L012] Marcus: My team is 14 people. Two are retiring next year and I've been told I can't backfill them. #pain/P05
[T1-L013] Dana: Vendors call and email constantly asking where their payment is. Marcus's team loses about a day a week to that. #pain/P06
[T1-L014] Marcus: It's around 1,200 status inquiries a month, mostly email. #pain/P06
[T1-L015] TPM: What does success look like twelve months from now?
[T1-L016] Marcus: Honestly? Touchless processing. If 80% of invoices could post without anyone touching them, my team could focus on the hard ones. #conflict/C01
[T1-L017] Dana: I want to be careful there. Nothing posts to the general ledger without a human approving it. That's a hard line for me after the duplicate payments. #conflict/C01
[T1-L018] Marcus: Dana, if a human approves every single invoice, nothing really changes for my team.
[T1-L019] Dana: Then we need a smarter answer. I won't sign off on an AI posting payments on its own.
[T1-L020] TPM: Understood. We'll capture both positions and come back with options rather than pick one today.
[T1-L021] Marcus: If we got exceptions under 10% and median resolution under 2 days, I'd call the pilot a success.
[T1-L022] Ingrid: From IT's side: we run SAP S/4HANA, single instance, and our Azure tenant is already set up with Entra ID.
[T1-L023] Ingrid: Stuttgart invoice data must stay in an EU region. Our works council and legal were explicit about that. #constraint/K01
[T1-L024] Ingrid: Also, nothing writes to SAP directly. Everything goes through our integration layer on Azure Integration Services. #constraint/K02
[T1-L025] Dana: Budget-wise, I can fund a pilot this fiscal year if we can show results before Q2 close. #conflict/C02
[T1-L026] TPM: Which plant would you pilot at?
[T1-L027] Marcus: Dayton. Highest volume, and most of my team sits there.
[T1-L028] Ingrid: One more thing. Any model or vendor touching financial data has to go through our AI review board, and it meets monthly. #constraint/K03
[T1-L029] TPM: Great. Next step is a technical deep dive with Ingrid's team next week.
