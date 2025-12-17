{{
  config(
    materialized='table',
    tags=['gold', 'retail_churn', 'dimension']
  )
}}

SELECT
  c.customer_id,
  c.email,
  c.first_name,
  c.last_name,
  c.age,
  c.gender,
  c.city,
  c.state,
  c.country,
  c.signup_date,
  c.feedback_sentiment_score,
  CASE 
    WHEN c.feedback_sentiment_score >= 0.5 THEN 'Positive'
    WHEN c.feedback_sentiment_score <= -0.5 THEN 'Negative'
    WHEN c.feedback_sentiment_score IS NULL THEN 'No Feedback'
    ELSE 'Neutral'
  END AS sentiment_category,
  DATEDIFF(day, c.signup_date, CURRENT_DATE()) AS customer_tenure_days,
  c._load_timestamp AS effective_date,
  NULL::TIMESTAMP_NTZ AS end_date,
  TRUE AS is_current
FROM {{ ref('customers_enriched') }} c
