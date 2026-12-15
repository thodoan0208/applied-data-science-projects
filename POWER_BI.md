# Power BI dashboard specification
Import results/kpi_monthly.csv as KPI. Set month as Date (first of each month), region as category. Use month and region slicers.
```DAX
Revenue = SUM(KPI[revenue])
Gross Profit = SUM(KPI[gross_profit])
Gross Margin = DIVIDE([Gross Profit], [Revenue])
Hours = SUM(KPI[hours])
Absent Hours = SUM(KPI[absent_hours])
Absence Rate = DIVIDE([Absent Hours], [Hours])
Employee Months = SUM(KPI[headcount])
Revenue per Employee Month = DIVIDE([Revenue], [Employee Months])
```
Cards: Revenue, Gross Margin, Absence Rate, Revenue per Employee Month. Trend charts: month by revenue and gross margin; month by absence rate. Region matrix: all KPIs. Format percentage as percent, money in simulated currency units. For distinct headcount across an interval, use workforce employee-level data separately and define snapshot logic. Validate regional totals against SQL. This is a dashboard specification, not a tested Power BI deployment.
