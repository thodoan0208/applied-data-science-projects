# 02 | Repeat Purchase Prediction (Olist)
**Decision:** rank existing customers for retention investigation based on expected 90-day repurchase probability, not treatment uplift.

## Data
Synthetic customer purchase histories are included through a seeded generator. For real data, download [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and extract olist_orders_dataset.csv, olist_customers_dataset.csv and olist_order_payments_dataset.csv into data/olist. Join via customer_unique_id, not order-specific customer_id. Aggregate payments per order before joining. This implementation measures later observed orders with payments, not necessarily delivered orders; payment availability as of cutoff is an assumption to verify.

## Method
- For each cutoff, construct recency (days), frequency (orders), monetary (payment sum) and average order value with history only.
- Label: at least one observed purchase in the next 90 days. Train cutoffs end before the final test window begins. Existing customers can recur across cutoffs because production predicts existing customers; the test is temporal, not a new-customer generalisation test.
- Train standardised logistic regression. Evaluate ROC-AUC, average precision, Brier score and top-decile precision. Compare with prevalence.
- Exact interventional SHAP-style linear attribution on the log-odds scale: coefficient × (standardised feature − background mean). Additive identity is asserted. Correlated RFM features limit causal interpretation; no claim that SHAP library/TreeSHAP was run.
- FastAPI validates inputs and returns a probability. No real campaign intervention is measured.

```bash
python main.py
python main.py --data data/olist --out results_public
uvicorn api:app --port 8000
# in another terminal
curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"recency":20,"frequency":3,"monetary":240,"avg_order_value":80}'
# optional Docker (demo trained inside image)
docker build -t olist-propensity .
docker run --rm -p 8000:8000 olist-propensity
```
Demo: AUC 0.726, average precision 0.788, top-decile precision 0.924, prevalence 0.569. Docker was not built here; local API tested separately.
![Synthetic precision recall](results/precision_recall.png)

**Limitations:** Olist has limited repeat frequency, incomplete observation near dataset end, historical payment availability assumptions and no campaign assignment. Check class counts and sufficient follow-up before interpreting results. Calibration and threshold selection require separate validation. Avoid equating propensity with treatment benefit.
