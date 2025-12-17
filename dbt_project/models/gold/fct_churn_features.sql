{{
  config(
    materialized='table',
    tags=['gold', 'retail_churn', 'fact']
  )
}}

WITH customer_metrics AS (
  SELECT
    t.customer_id,
    MAX(t.recency_days) AS recency_days,
    MAX(t.frequency) AS frequency,
    MAX(t.monetary_value) AS monetary_value,
    MAX(t.avg_order_value) AS avg_order_value,
    MAX(t.customer_lifetime_days) AS customer_lifetime_days
  FROM {{ ref('transactions_enriched') }} t
  GROUP BY t.customer_id
)
SELECT
  c.customer_id,
  c.age,
  c.customer_tenure_days,
  COALESCE(c.feedback_sentiment_score, 0) AS feedback_sentiment_score,
  COALESCE(m.recency_days, 9999) AS recency_days,
  COALESCE(m.frequency, 0) AS frequency,
  COALESCE(m.monetary_value, 0) AS monetary_value,
  COALESCE(m.avg_order_value, 0) AS avg_order_value,
  COALESCE(m.customer_lifetime_days, 0) AS customer_lifetime_days,
  CASE 
    WHEN COALESCE(m.recency_days, 9999) > 365 THEN TRUE
    WHEN COALESCE(m.frequency, 0) = 0 THEN TRUE
    ELSE FALSE
  END AS is_churn,
  CASE
    WHEN COALESCE(m.recency_days, 9999) > 730 THEN 0.9
    WHEN COALESCE(m.recency_days, 9999) > 365 THEN 0.7
    WHEN COALESCE(m.recency_days, 9999) > 180 THEN 0.5
    WHEN COALESCE(m.frequency, 0) = 1 THEN 0.4
    ELSE 0.2
  END AS churn_probability
FROM {{ ref('dim_customers') }} c
LEFT JOIN customer_metrics m ON c.customer_id = m.customer_id
