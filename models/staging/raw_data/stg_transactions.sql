{{ config(
    materialized='view',
    schema='raw_data'
) }}

WITH source AS (
    SELECT 
        transaction_id,
        user_id,
        transaction_date,
        amount,
        currency,
        merchant_id,
        merchant_category,
        country_code,
        device_id,
        ip_address,
        is_cross_border,
        payment_method,
        transaction_status,
        created_at
    FROM {{ source('raw_data', 'transactions') }}
)

SELECT
    transaction_id,
    user_id AS customer_id,
    transaction_date,
    amount,
    UPPER(currency) AS currency,
    merchant_id,
    merchant_category,
    UPPER(country_code) AS country,
    device_id,
    ip_address,
    COALESCE(is_cross_border, FALSE) AS is_cross_border,
    payment_method AS channel,
    transaction_status AS status,
    created_at,
    CURRENT_TIMESTAMP() AS loaded_at
FROM source
WHERE transaction_id IS NOT NULL
  AND user_id IS NOT NULL
  AND amount IS NOT NULL
