# Problem statement: Northwind AP exception automation

Northwind processes about 45,000 supplier invoices a month across three plants [T1-L002], and about 22% of them fall into exceptions, mostly three-way match failures [T1-L003] [T1-L004]. Exceptions have no owner or queue [T1-L006] [T1-L007]. Weak duplicate detection cost $1.2M last year [T1-L008] [T2-L005]. The AP team is shrinking [T1-L012] and spends a day a week on vendor status questions [T1-L013].

## Success metrics

### MET-001: Exception rate
- Baseline: 22% of invoices [T1-L003]
- Pilot target: under 10% [T1-L021]

### MET-002: Median exception resolution time
- Baseline: 6 days [T1-L006]
- Pilot target: under 2 days [T1-L021]

### MET-003: Honest accuracy reporting for the April 30 board review
- Report agreement AND disagreement between the AI and AP's actual decisions in shadow mode [E1-L007] [E1-L009]
- Numbers must be ready for the board deck [E1-L005]
