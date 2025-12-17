{{
  config(
    materialized='table',
    tags=['silver', 'retail_churn', 'transactions']
  )
}}

WITH customer_aggregates AS (
  SELECT
    customer_id,
    MAX(transaction_date) AS last_transaction_date,
    COUNT(*) AS transaction_count,
    SUM(total_amount) AS total_spent,
    AVG(total_amount) AS avg_order_value,
    MIN(transaction_date) AS first_transaction_date
  FROM {{ ref('bronze_transactions') }}
  GROUP BY customer_id
),
rfm_scores AS (
  SELECT
    customer_id,
    last_transaction_date,
    DATEDIFF(day, last_transaction_date, CURRENT_DATE()) AS recency_days,
    transaction_count AS frequency,
    total_spent AS monetary_value,
    avg_order_value,
    first_transaction_date,
    DATEDIFF(day, first_transaction_date, last_transaction_date) AS customer_lifetime_days
  FROM customer_aggregates
)
SELECT
  t.transaction_id,
  t.customer_id,
  t.product_id,
  t.transaction_date,
  t.quantity,
  t.unit_price,
  t.total_amount,
  t.payment_method,
  r.recency_days,
  r.frequency,
  r.monetary_value,
  r.avg_order_value,
  r.customer_lifetime_days,
  t._load_timestamp
FROM {{ ref('bronze_transactions') }} t
LEFT JOIN rfm_scores r ON t.customer_id = r.customer_id
