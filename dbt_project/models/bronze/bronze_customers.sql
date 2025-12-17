{{
  config(
    materialized='view',
    tags=['bronze', 'retail_churn', 'customers']
  )
}}

SELECT
  customer_id,
  email,
  first_name,
  last_name,
  age,
  gender,
  city,
  state,
  country,
  signup_date,
  customer_feedback,
  _load_timestamp
FROM {{ source('raw_data', 'raw_customers') }}
