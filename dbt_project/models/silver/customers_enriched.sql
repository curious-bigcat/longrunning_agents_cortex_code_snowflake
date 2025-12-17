{{
  config(
    materialized='table',
    tags=['silver', 'retail_churn', 'customers']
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
  c.customer_feedback,
  CASE 
    WHEN c.customer_feedback IS NOT NULL 
    THEN SNOWFLAKE.CORTEX.SENTIMENT(c.customer_feedback)
    ELSE NULL 
  END AS feedback_sentiment_score,
  c._load_timestamp
FROM {{ ref('bronze_customers') }} c
