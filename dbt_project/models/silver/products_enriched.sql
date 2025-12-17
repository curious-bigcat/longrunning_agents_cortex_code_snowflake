{{
  config(
    materialized='table',
    tags=['silver', 'retail_churn', 'products']
  )
}}

WITH product_performance AS (
  SELECT
    p.product_id,
    COUNT(t.transaction_id) AS times_purchased,
    SUM(t.quantity) AS total_quantity_sold,
    SUM(t.total_amount) AS total_revenue,
    AVG(t.unit_price) AS avg_selling_price,
    MAX(t.transaction_date) AS last_sold_date,
    MIN(t.transaction_date) AS first_sold_date
  FROM {{ ref('bronze_products') }} p
  LEFT JOIN {{ ref('bronze_transactions') }} t 
    ON p.product_id = t.product_id
  GROUP BY p.product_id
)
SELECT
  p.product_id,
  p.product_name,
  p.category,
  p.subcategory,
  p.brand,
  p.cost,
  p.price,
  p.description,
  p.category || ' > ' || p.subcategory || ' > ' || p.brand AS product_hierarchy,
  ROUND((p.price - p.cost) / NULLIF(p.price, 0) * 100, 2) AS profit_margin_pct,
  COALESCE(pp.times_purchased, 0) AS times_purchased,
  COALESCE(pp.total_quantity_sold, 0) AS total_quantity_sold,
  COALESCE(pp.total_revenue, 0) AS total_revenue,
  pp.avg_selling_price,
  pp.last_sold_date,
  pp.first_sold_date,
  p._load_timestamp
FROM {{ ref('bronze_products') }} p
LEFT JOIN product_performance pp ON p.product_id = pp.product_id
