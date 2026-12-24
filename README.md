
## InsightOps AI — Agentic Analytics (in development)

[Build guide and V0.1 starter](https://github.com/thodoan0208/applied-data-science-projects/blob/main/05-ai-analytics-assistant/docs/insightops_build_guide.md) — deterministic KPI period comparison using approved read-only SQL, maturity checks, evidence and abstention. 7 new local tests passed (17 total including baseline). Typed LLM tool calling and hosted deployment are planned, not implemented. Synthetic data only.

> **New:** [05 — AI Analytics Assistant](05-ai-analytics-assistant/) — local NLP KPI assistant with read-only SQL, metric definitions, audit and verification.

> **New:** [02 — Olist-style Repeat Purchase Prediction](02-olist-repeat-purchase/) — reproducible synthetic customer retention modeling, temporal validation, SQL reconciliation and optional public Olist loader.

# 01 | Retail Demand Forecasting (M5)
**Decision:** replenish inventory using a 7-day SKU/store demand forecast. The prediction target is units sold, not revenue or unconstrained demand. Stockouts can censor observed demand.

## Data and methods
Demo: 24 synthetic series × 420 days. Public mode: obtain the competition data from [M5 Forecasting Accuracy on Kaggle](https://www.kaggle.com/competitions/m5-forecasting-accuracy/data); place sales_train_validation.csv and calendar.csv together in an ignored local folder. The loader uses the first 40 item-store series to keep exploration manageable.
1. Reshape wide daily columns to series-date grain; reject duplicates and gaps.
2. Build 7/14/28-day lags and 28-day rolling mean shifted by 7 days. All seven horizon predictions rely only on observations available at the origin.
3. Use four seven-day rolling origins, retraining each time. Seasonal naive = sales 7 days earlier. HistGradientBoostingRegressor is the default model.
4. WAPE = 100 × sum(abs(y - yhat))/sum(y); MAPE is computed only on nonzero actuals; MAE in units.
5. Review errors by SKU and demand volume; consider stockout and promotion effects before inventory decisions.

```bash
python main.py
python main.py --data data/m5 --out results_public
# optional: pip install xgboost lightgbm
python main.py --engine xgboost --out results_xgb
python main.py --engine lightgbm --out results_lgbm
```
The optional engines have not been executed here. Use a separate public output folder. Demo WAPE: 18.97% vs seasonal naive 25.20%; this is not a real M5 benchmark.

![Synthetic demand forecast](results/forecast.png)

**Limitations:** no price/promotion features, stock availability or hierarchical reconciliation; official competition metric WRMSSE not reproduced. No tuning on held-out folds, no real-world impact claim. MAPE excludes zeros and can overemphasise low-volume SKUs.

## Banking portfolio lab

- [Banking Credit Risk Scoring & AI Decision Support](banking-credit-risk-scoring/README.md) — reproducible Python/SQL project using entirely synthetic banking data, with tests and dashboard preview.
