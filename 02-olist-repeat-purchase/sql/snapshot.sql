-- One row per known customer at the cutoff; dates stored as YYYY-MM-DD.
-- Purchase events use order creation, regardless of eventual delivery status.
WITH history AS (
 SELECT customer, MAX(purchase_date) AS last_order,
        MIN(purchase_date) AS first_order, COUNT(*) AS frequency,
        SUM(CASE WHEN purchase_date >= date(:cutoff, '-30 days') THEN 1 ELSE 0 END) AS orders_30d,
        SUM(CASE WHEN purchase_date >= date(:cutoff, '-90 days') THEN 1 ELSE 0 END) AS orders_90d
 FROM order_events WHERE purchase_date < :cutoff GROUP BY customer
), future AS (
 SELECT customer, 1 AS repeat_90d
 FROM order_events WHERE purchase_date >= :cutoff AND purchase_date < date(:cutoff, '+90 days')
 GROUP BY customer
)
SELECT h.customer,
 CAST(julianday(:cutoff)-julianday(h.last_order) AS INTEGER) AS recency,
 CAST(julianday(:cutoff)-julianday(h.first_order) AS INTEGER) AS tenure,
 h.frequency, h.orders_30d, h.orders_90d, COALESCE(f.repeat_90d,0) AS repeat_90d
FROM history h LEFT JOIN future f ON h.customer=f.customer ORDER BY h.customer;
