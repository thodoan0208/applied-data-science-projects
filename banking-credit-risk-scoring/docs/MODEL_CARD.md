# Model card

## Intended use and target
Independent training on synthetic observations. default_90d is a generated binary 90-day event, not an official default or NPL definition. Every application has a separate observation date 90 days later; only mature records at 2026-04-01 are eligible. No actual borrowers or public dataset.

## Data dictionary
- application_id, application_date: identifier and decision date; excluded from features.
- requested_vnd, monthly_income_vnd, existing_monthly_debt_vnd: hypothetical amounts.
- loan_income_ratio, debt_income_ratio: SQL ratios from application-time amounts.
- history_months, prior_late_count, utilization: hypothetical pre-application history.
- default_90d, observed_date: outcome table; neither used as input.

## Evaluation
Train before 2024-10-01; validate 2025-01-01 to 2025-03-31; test from 2025-07-01 to end 2025. Embargo intermediate months so labels are observed before the next split. Fit scaling only on training. Select on validation AUC; freeze before held-out test metrics, no test tuning. All synthetic inputs complete; invalid monetary data and duplicate IDs raise errors.

AUC measures discrimination; Gini = 2*AUC-1, KS = max(TPR-FPR), average precision complements AUC for imbalance, Brier measures squared probability error. Calibration uses quantile bins; monthly comparison shows simulated shift. PSI bins learned on train and reused for test; zero cells smoothed. PSI descriptive, not a universal cutoff. Fixed thresholds compare event capture, flag share and non-event flag share; no credit decisions.

## Limitations
Synthetic generator specifies relationships and drift. Real population selection, macroeconomic effects, censoring, fairness, security and governance unverified. Underprediction visible; no recalibration fitted on test. For genuine use: obtain lawful data, independent validation, subgroup fairness, prospective shadow monitoring, approvals and human oversight. Never use for credit eligibility.
