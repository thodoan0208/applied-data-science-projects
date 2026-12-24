# Banking Credit Risk Scoring & AI Decision Support

**Tracy Doan | Applied Data Science | Independent synthetic research lab**

Reproducible experiment estimating a simulated 90-day delinquency/default event probability. Point-in-time SQL feature set, chronological validation with label-maturity embargo, model comparison and held-out monitoring. Educational research, **not an actual credit decision tool**.

![Synthetic credit risk dashboard](reports/dashboard.svg)

## Local evidence

| Metric | Result |
|---|---:|
| Generated applications | 12,000 |
| Training / validation / test | 4,544 / 1,523 / 2,960 |
| Embargoed applications | 2,973 |
| Selected via validation AUC | Logistic regression |
| Held-out ROC-AUC | 0.670 |
| Gini / KS | 0.340 / 0.258 |
| Average precision | 0.288 |
| Brier score | 0.123 |
| Test observed event rate / mean PD | 15.20% / 11.23% |
| Unit/integration tests | 9 passed |

The gap between observed events and mean predicted probability reveals underprediction under simulated drift. Do not interpret these metrics as real loan outcomes. Synthetic generator determines the hypothetical relationships; empirical generalization is untested.

## Architecture

```mermaid
flowchart LR
 A[Synthetic applications] --> B[SQLite as-of features]
 L[Separate mature outcomes] --> B
 B --> C[Temporal split and 90-day embargo]
 C --> D[Train logistic and gradient boosting]
 D --> E[Validation-only selection]
 E --> F[Untouched later test]
 F --> G[ROC, calibration, PSI, cohort monitoring]
 G --> H[Human review research report]
```

## Reproduce

Python 3.11+, from this folder:

```bash
python -m venv .venv
# Windows: .venv/Scripts/activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python model.py
python -m unittest discover -s tests -v
python dashboard.py
```

The generator produces synthetic applications and labels in memory with a fixed seed; SQLite executes the feature query. Only aggregate evidence is published (no individual predictions).

- [SQL features](sql/features.sql), [model](model.py), [tests](tests/test_model.py)
- [Metrics](reports/metrics.json), [validation comparison](reports/validation_models.csv), [PSI](reports/drift.csv), [test log](reports/test_log.txt)
- [Model card](docs/MODEL_CARD.md), [Power BI specification](docs/POWER_BI.md), [Vietnamese learning guide](docs/HUONG_DAN_VI.md)

## Boundaries

Candidate models are logistic regression and histogram gradient boosting, not XGBoost/LightGBM. No real borrowers, automated lending decisions, protected attributes, production MLOps, model service or fairness certification. Threshold scenarios evaluate synthetic score flags, not a credit policy. Genuine deployment would require independent validation, lawful real data, fairness testing, regulatory compliance, approval and human oversight.
