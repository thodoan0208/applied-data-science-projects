# Power BI (specification, not a PBIX)

Import monthly_monitoring.csv, calibration.csv, drift.csv, threshold_scenarios.csv and validation_models.csv. Weight monthly rates by applications.

```dax
Applications = SUM(monthly_monitoring[applications])
Observed Event Rate =
DIVIDE(SUMX(monthly_monitoring, monthly_monitoring[applications] * monthly_monitoring[observed_rate]), [Applications])
Mean Predicted PD =
DIVIDE(SUMX(monthly_monitoring, monthly_monitoring[applications] * monthly_monitoring[mean_pd]), [Applications])
Calibration Gap = [Observed Event Rate] - [Mean Predicted PD]
```

Page 1: cohort score vs observed time series, counts, validation model table and calibration chart. Page 2: feature PSI and threshold sensitivity. Do not sum PSI, AUC or ratios. Use one scenario row at a time. Label visuals “Synthetic data — research only”. DAX not run in Power BI; Python SVG is included.
