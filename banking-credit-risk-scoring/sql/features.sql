-- One row per synthetic application; all feature columns available at application time.
-- Label is separate and included only for mature 90-day outcomes.
SELECT a.application_id,a.application_date,
       a.requested_vnd, a.monthly_income_vnd, a.existing_monthly_debt_vnd,
       1.0*a.requested_vnd/NULLIF(a.monthly_income_vnd,0) AS loan_income_ratio,
       1.0*a.existing_monthly_debt_vnd/NULLIF(a.monthly_income_vnd,0) AS debt_income_ratio,
       a.history_months,a.prior_late_count,a.utilization,
       y.default_90d
FROM applications a JOIN labels y USING(application_id)
WHERE date(y.observed_date)<=date(:as_of)
  AND date(y.observed_date)>=date(a.application_date,'+90 days')
ORDER BY a.application_date,a.application_id;
