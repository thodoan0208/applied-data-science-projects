# 04 | FMCG Commercial & Workforce KPI Analytics
**Decision:** compare region-month commercial performance and workforce utilisation without double-counting transactions or people.

Synthetic sales transactions (1,440 rows), workforce employee-month records (900 rows); three regions, 12 months. Two separate fact grains are aggregated in SQLite before joining.
- Sales: transaction_id grain; revenue and cost.
- Workforce: employee_id-month grain; scheduled hours and absent hours.
- Shared dimensions: month and region; join aggregated facts only.
- KPI tests: uniqueness, nonnegative/bounded inputs, absence within hours, revenue and employee-month count reconciliation.
- Automated chart and dashboard export for commercial and HR stakeholders.

```bash
python main.py
```
Output: results/kpi_monthly.csv, sales_demo.csv, workforce_demo.csv, dashboard.png; all synthetic. For Power BI, import kpi_monthly.csv and use [DAX measures and layout](POWER_BI.md). The PNG is generated with Python, not a Power BI PBIX file.

![Synthetic KPI dashboard](results/dashboard.png)
**Limitations:** headcount is a monthly snapshot; summing across periods yields employee-months rather than unique employees. Revenue per employee is a descriptive ratio, not evidence of employee productivity or causality. No real FMCG company data.
