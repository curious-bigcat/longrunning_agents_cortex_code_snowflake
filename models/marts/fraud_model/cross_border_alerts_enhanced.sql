{{ config(
    materialized='table',
    schema='fraud_model'
) }}

-- Cross-border transaction monitoring for AML compliance
SELECT 
    t.customer_id,
    c.full_name,
    c.country as home_country,
    t.country as transaction_country,
    c.kyc_status,
    c.risk_level,
    COUNT(*) as cross_border_txn_count,
    SUM(t.amount) as total_cross_border_amount,
    AVG(t.amount) as avg_transaction_amount,
    MAX(t.amount) as max_transaction_amount,
    ARRAY_AGG(OBJECT_CONSTRUCT(
        'transaction_id', t.transaction_id,
        'amount', t.amount,
        'country', t.country,
        'timestamp', t.transaction_date,
        'merchant_category', t.merchant_category,
        'channel', t.channel
    )) as transaction_details,
    MAX(t.transaction_date) as last_transaction_time,
    CASE
        WHEN c.is_pep = TRUE THEN 'HIGH'
        WHEN c.watchlist_match = TRUE THEN 'HIGH'
        WHEN SUM(t.amount) > 50000 THEN 'HIGH'
        WHEN COUNT(*) >= 5 THEN 'MEDIUM'
        ELSE 'LOW'
    END as risk_level_assigned,
    CURRENT_TIMESTAMP() as alert_generated_at
FROM {{ ref('stg_transactions') }} t
INNER JOIN {{ ref('stg_customers') }} c ON t.customer_id = c.customer_id
WHERE t.is_cross_border = TRUE
  AND t.amount > 5000
  AND t.transaction_date >= DATEADD(day, -30, CURRENT_TIMESTAMP())
  AND t.status IN ('COMPLETED', 'APPROVED')
GROUP BY 
    t.customer_id,
    c.full_name,
    c.country,
    t.country,
    c.kyc_status,
    c.risk_level,
    c.is_pep,
    c.watchlist_match
HAVING COUNT(*) >= 2
