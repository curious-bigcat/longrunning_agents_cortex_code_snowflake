{{
  config(
    materialized='view',
    tags=['bronze', 'retail_churn', 'products']
  )
}}

SELECT
  product_id,
  product_name,
  category,
  subcategory,
  brand,
  cost,
  price,
  description,
  _load_timestamp
FROM {{ source('raw_data', 'raw_products') }}
