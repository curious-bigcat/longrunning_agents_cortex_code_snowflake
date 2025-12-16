{{ config(
    materialized='table',
    schema='fraud_model'
) }}

-- Velocity-based fraud detection with customer context
WITH customer_baseline AS (
    SELECT 
        customer_id,
        AVG(amount) as avg_amount,
        STDDEV(amount) as stddev_amount,
        COUNT(*) as total_transactions,
        ARRAY_AGG(DISTINCT country) WITHIN GROUP (ORDER BY country) as typical_countries
    FROM {{ ref('stg_transactions') }}
    WHERE transaction_date >= DATEADD(day, -30, CURRENT_TIMESTAMP())
    GROUP BY customer_id
),
recent_high_value AS (
    SELECT 
        t.customer_id,
        t.transaction_date,
        t.amount,
        t.country,
        t.channel,
        t.status,
        COUNT(*) OVER (
            PARTITION BY t.customer_id 
            ORDER BY t.transaction_date 
            RANGE BETWEEN INTERVAL '24 HOURS' PRECEDING AND CURRENT ROW
        ) as txn_count_24h,
        SUM(t.amount) OVER (
            PARTITION BY t.customer_id 
            ORDER BY t.transaction_date 
            RANGE BETWEEN INTERVAL '24 HOURS' PRECEDING AND CURRENT ROW
        ) as total_amount_24h
    FROM {{ ref('stg_transactions') }} t
    WHERE t.amount > 5000
      AND t.transaction_date >= DATEADD(day, -7, CURRENT_TIMESTAMP())
      AND t.status IN ('COMPLETED', 'APPROVED')
)

SELECT 
    rv.customer_id,
    c.full_name,
    c.kyc_status,
    c.risk_level as customer_risk_level,
    rv.txn_count_24h,
    rv.total_amount_24h,
    ARRAY_AGG(DISTINCT rv.country) WITHIN GROUP (ORDER BY rv.country) as transaction_countries,
    MAX(rv.transaction_date) as last_transaction_time,
    cb.avg_amount as customer_avg_amount,
    cb.typical_countries as customer_typical_countries,
    CASE 
        WHEN rv.txn_count_24h >= 5 THEN 'HIGH'
        WHEN rv.txn_count_24h >= 3 THEN 'MEDIUM'
        ELSE 'LOW'
    END as velocity_risk_level,
    CURRENT_TIMESTAMP() as alert_generated_at
FROM recent_high_value rv
LEFT JOIN customer_baseline cb ON rv.customer_id = cb.customer_id
LEFT JOIN {{ ref('stg_customers') }} c ON rv.customer_id = c.customer_id
WHERE rv.txn_count_24h >= 3
GROUP BY 
    rv.customer_id,
    c.full_name,
    c.kyc_status,
    c.risk_level,
    rv.txn_count_24h,
    rv.total_amount_24h,
    cb.avg_amount,
    cb.typical_countries
