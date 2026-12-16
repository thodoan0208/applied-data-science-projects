# Olist-style Repeat Purchase Prediction
**Customer Analytics · Product Retention · Machine Learning · SQL**

Independent educational portfolio project: rank previously observed customers by the probability of placing another order in the next 90 days. The goal is to prioritize retention investigation and product segmentation, not to claim that contacting a customer causes incremental purchases.

> **Data disclosure:** All shown metrics are from a reproducible synthetic simulation. The optional public Olist loader has been tested with small fixtures only; the actual Kaggle dataset has not yet been run. Synthetic orders are intentionally generated with heterogeneous repeat behavior and may be much easier to predict than real orders.

## Executive summary

The demo generates 23,661 order events for 11,000 fictional customers. Five fixed cutoffs form three disjoint training outcome windows, one validation window and one untouched temporal test window. Models are selected by validation average precision, not test results.

![Repeat purchase holdout performance](assets/retention_dashboard.svg)

**Synthetic test window:** 9,415 customers known at the cutoff; 991 place another order (10.53%). Gradient boosting is selected on validation AP.

| Model | ROC-AUC | Average precision | Brier ↓ | Top 20% precision |
|---|---:|---:|---:|---:|
| Training prevalence baseline | 0.5000 | 0.1053 | 0.0973 | 10.04% |
| Logistic regression | 0.9065 | 0.5563 | 0.0641 | 40.36% |
| HistGradientBoosting | 0.9161 | 0.6011 | 0.0590 | 41.21% |

The top fifth captures 78.30% of repeat purchasers in the synthetic holdout; observed precision is 3.92× population prevalence. These are **propensity ranking diagnostics**, not measured marketing lift, profit, ROI or deployed performance. A randomized intervention and treatment-effect analysis are required to justify incremental targeting. High-propensity purchasers may repurchase without contact.

## Architecture

```mermaid
flowchart LR
 A[Orders] --> C[Order event grain]
 B[Order-specific customer IDs] --> C
 C --> D[As-of-cutoff customer features]
 C --> E[Future 90-day label]
 D --> F[SQL and pandas reconciliation]
 E --> F
 F --> G[Temporal train and validation]
 G --> H[Logistic and gradient boosting]
 H --> I[Untouched temporal test]
 I --> J[PR curve, precision, Brier, top-K]
 J --> K[Retention investigation and next experiment]
```

### Method design

- Orders join to customers using order-specific customer_id, then group by stable customer_unique_id.
- Order creation is an observable event; the target is another created order, regardless of eventual status. It is not delivered-order retention or revenue.
- Features include recency, tenure, lifetime frequency, count in last 30 and 90 days. No future fulfillment, reviews, payment amounts or customer ID are model inputs. Payment timestamps are not available in these input tables, so monetary features are deliberately excluded rather than assuming future payment knowledge.
- Split windows are 90 days apart. Only customers observed before each cutoff are eligible. Customers may recur across cutoffs, matching an existing-customer use case; this does not test unseen-customer generalization.
- PR-AUC reporting uses average precision (step-weighted); ROC-AUC, Brier and top-20%-capacity precision/recall/lift provide complementary diagnostics. The baseline is trained on training prevalence, not holdout prevalence. No hyperparameter tuning on test.

## Reproduce synthetic demo

From this project folder:

```bash
python -m pip install -r requirements.txt
python -m src.pipeline
python -m unittest discover -s tests -v
python -m src.visualize
```

The pipeline independently reproduces every snapshot in SQLite and pandas; these rows must reconcile. Aggregate report files are committed; detailed synthetic scores and PR points are regenerated locally and ignored by Git. Output files include:
- [Model metrics](reports/synthetic/model_metrics.csv)
- [Cohort summary](reports/synthetic/cohort_summary.csv)
- [Data source and run summary](reports/synthetic/run_summary.txt)
- [Validation log](reports/validation_2026-12-16.txt)
- [Interview Q&A in Vietnamese](docs/interview_walkthrough_VI.md)
- [SQL](sql/snapshot.sql)
- [Learning notebook](notebooks/01_repeat_purchase_walkthrough.ipynb) (same pipeline; hosted Colab execution not verified)

## Run on the actual Olist dataset (optional)

Source: [Brazilian E-Commerce Public Dataset by Olist on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Download according to the dataset terms and extract the two required files into `data/olist/` (ignored by Git):
- olist_orders_dataset.csv
- olist_customers_dataset.csv

Confirm the date through which the extracted order records are reliably observed. For example, if verified complete through 2018-08-31, use exclusive observation end 2018-09-01. This date is a user-verified assumption, not a claim that completeness has already been checked.

```bash
python -m src.pipeline --olist-dir data/olist --observation-end 2018-09-01 --out reports/public_local
```

Public-mode outputs are aggregate only. Do not upload raw public-data records or customer-level scores to this public repository. Never replace synthetic metrics with unverified Kaggle results. The loader is tested against fixtures for join keys and unmatched customers, but actual data run is pending.

## Limitations and next steps

1. Validate event completeness, duplicate keys, order timestamps and status definitions before interpreting actual data.
2. Synthetic data do not model actual market mix, acquisition costs, campaigns, stock availability or intervention effects; high scores are illustrative.
3. Existing-customer temporal validation is not proof of performance on new customers or a future market regime.
4. Evaluate cohort drift, calibration reliability, contact cost and customer consent before production. Use a controlled experiment to assess intervention effects.
5. Power BI is an optional future dashboard using aggregate metrics; no PBIX or production API is claimed.
