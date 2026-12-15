# Data Science Portfolio | Tho Doan

Four reproducible case studies for learning applied Data Science, built around forecasting, customer propensity, causal experimentation and commercial/workforce analytics.

**Status:** reproducible synthetic-data implementations; M5 and Olist public-data ingestion is implemented but has not been validated on the downloaded Kaggle datasets. All displayed numbers are simulated, not employer or client results. No proprietary bank or company data is included.

| Project | Business question | Demonstrated methods | Demo evidence |
|---|---|---|---|
| [01 M5 Demand Forecasting](01-m5-demand-forecasting/) | How many units will a SKU sell over the next 7 days? | lag/rolling features, temporal backtest, gradient boosting, seasonal naive, WAPE | WAPE 18.97% vs baseline 25.20% |
| [02 Olist Repeat Purchase](02-olist-repeat-purchase/) | Who is likely to repurchase in 90 days? | RFM snapshots, temporal split, logistic propensity, exact linear SHAP log-odds, API | ROC-AUC 0.726; AP 0.788 |
| [03 A/B Testing & Uplift](03-ab-testing-uplift/) | Does treatment work and whom should we target? | power, SRM, Welch test, CUPED, T-learner, held-out IPW/Qini | SE² reduction 52.2%; positive held-out Qini |
| [04 FMCG KPI Analytics](04-fmcg-kpi-analytics/) | How are sales and workforce metrics performing? | dimensional grain, SQL aggregation, reconciliation, dashboard automation | 36 region-month KPI rows; reconciliation passed |

## Reproduce locally
Python 3.11 recommended. From repository root:
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python run_all.py
python -m unittest discover -s tests -v
```
Each project contains a portable Jupyter/Google Colab notebook, executable script, synthetic demo outputs, README and interview notes. Run notebooks top-to-bottom. Outputs are overwritten by reruns, so use a separate --out path for public data.

## Architecture
```mermaid
flowchart LR
 A[Demo generator or public data] --> B[Data validation]
 B --> C[Features / SQL marts]
 C --> D[Time split or randomised experiment]
 D --> E[Model / KPI calculation]
 E --> F[Evaluation and baseline]
 F --> G[Business interpretation]
 E --> H[Olist FastAPI serving]
```

## Limitations
These are educational implementations, not production systems. M5 uses a small subset and does not implement official hierarchical WRMSSE or the competition's 28-day horizon. Olist predicts observed repeat purchase, not causal campaign response. No official datasets are redistributed. XGBoost/LightGBM are optional M5 engines, not tested here; Docker build was not run in this environment. No deployed service, actual uplift or financial savings are claimed. Read each case's scope before discussing results.

## Learning / publication
See [Hướng dẫn học và đưa lên GitHub](LEARNING_GUIDE_VI.md). Run the code personally and explain trade-offs before adding completion claims to your CV.
