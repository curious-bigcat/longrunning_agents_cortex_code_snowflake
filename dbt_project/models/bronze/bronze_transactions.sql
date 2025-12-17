{{
  config(
    materialized='view',
    tags=['bronze', 'retail_churn', 'transactions']
  )
}}

SELECT
  transaction_id,
  customer_id,
  product_id,
  transaction_date,
  quantity,
  unit_price,
  total_amount,
  payment_method,
  _load_timestamp
FROM {{ source('raw_data', 'raw_transactions') }}
