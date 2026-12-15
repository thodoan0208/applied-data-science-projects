-- Two fact tables at different grains; aggregate independently before joining.
CREATE VIEW commercial_monthly AS
SELECT month, region, SUM(revenue) AS revenue, SUM(cost) AS cost,
       SUM(revenue-cost) AS gross_profit,
       1.0*SUM(revenue-cost)/NULLIF(SUM(revenue),0) AS gross_margin
FROM sales GROUP BY month, region;
CREATE VIEW workforce_monthly AS
SELECT month, region, COUNT(*) AS headcount, SUM(hours) AS hours,
       SUM(absent_hours) AS absent_hours,
       1.0*SUM(absent_hours)/NULLIF(SUM(hours),0) AS absence_rate
FROM workforce GROUP BY month, region;
CREATE VIEW kpi_monthly AS
SELECT c.*,w.headcount,w.hours,w.absent_hours,w.absence_rate,
       c.revenue/NULLIF(w.headcount,0) AS revenue_per_employee
FROM commercial_monthly c JOIN workforce_monthly w
ON c.month=w.month AND c.region=w.region;
