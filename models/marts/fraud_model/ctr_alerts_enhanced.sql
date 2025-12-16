{{ config(
    materialized='table',
    schema='fraud_model'
) }}

-- Currency Transaction Report (CTR) alerts for $10k+ daily transactions
SELECT 
    t.customer_id,
    c.full_name,
    c.country as customer_country,
    c.kyc_status,
    c.risk_level,
    DATE(t.transaction_date) as transaction_date,
    COUNT(t.transaction_id) as transaction_count,
    SUM(t.amount) as total_daily_amount,
    AVG(t.amount) as avg_transaction_amount,
    MAX(t.amount) as max_transaction_amount,
    ARRAY_AGG(OBJECT_CONSTRUCT(
        'transaction_id', t.transaction_id,
        'amount', t.amount,
        'timestamp', t.transaction_date,
        'merchant_id', t.merchant_id,
        'country', t.country
    )) as transaction_details,
    CASE 
        WHEN SUM(t.amount) >= 10000 THEN 'CTR_REQUIRED'
        ELSE 'BELOW_THRESHOLD'
    END as ctr_status,
    CASE
        WHEN c.is_pep = TRUE AND SUM(t.amount) >= 10000 THEN 'HIGH'
        WHEN c.watchlist_match = TRUE AND SUM(t.amount) >= 10000 THEN 'HIGH'
        WHEN SUM(t.amount) >= 25000 THEN 'MEDIUM'
        ELSE 'LOW'
    END as priority_level,
    CURRENT_TIMESTAMP() as alert_generated_at
FROM {{ ref('stg_transactions') }} t
INNER JOIN {{ ref('stg_customers') }} c ON t.customer_id = c.customer_id
WHERE t.transaction_date >= DATEADD(day, -7, CURRENT_TIMESTAMP())
  AND t.status IN ('COMPLETED', 'APPROVED')
GROUP BY 
    t.customer_id, 
    c.full_name,
    c.country,
    c.kyc_status,
    c.risk_level,
    c.is_pep,
    c.watchlist_match,
    DATE(t.transaction_date)
HAVING SUM(t.amount) >= 10000
