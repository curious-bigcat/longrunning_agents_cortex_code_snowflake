{{ config(
    materialized='table',
    schema='fraud_model'
) }}

-- Account takeover detection based on behavior anomalies
WITH customer_baseline AS (
    SELECT 
        customer_id,
        AVG(amount) as avg_amount,
        STDDEV(amount) as stddev_amount,
        COUNT(*) as total_transactions,
        ARRAY_AGG(DISTINCT country) WITHIN GROUP (ORDER BY country) as typical_countries,
        ARRAY_AGG(DISTINCT device_id) WITHIN GROUP (ORDER BY device_id) as typical_devices,
        MIN(HOUR(transaction_date)) as earliest_hour,
        MAX(HOUR(transaction_date)) as latest_hour
    FROM {{ ref('stg_transactions') }}
    WHERE transaction_date >= DATEADD(day, -30, CURRENT_TIMESTAMP())
    GROUP BY customer_id
),
recent_transactions AS (
    SELECT 
        t.*,
        LAG(t.country) OVER (PARTITION BY t.customer_id ORDER BY t.transaction_date) as prev_country,
        LAG(t.transaction_date) OVER (PARTITION BY t.customer_id ORDER BY t.transaction_date) as prev_timestamp,
        LAG(t.device_id) OVER (PARTITION BY t.customer_id ORDER BY t.transaction_date) as prev_device
    FROM {{ ref('stg_transactions') }} t
    WHERE t.transaction_date >= DATEADD(hour, -24, CURRENT_TIMESTAMP())
)

SELECT 
    rt.transaction_id,
    rt.customer_id,
    c.full_name,
    c.kyc_status,
    rt.transaction_date,
    rt.amount,
    rt.country,
    rt.device_id,
    rt.channel,
    rt.ip_address,
    CASE 
        WHEN rt.country != rt.prev_country 
             AND TIMESTAMPDIFF(hour, rt.prev_timestamp, rt.transaction_date) < 3
        THEN 'LOCATION_IMPOSSIBLE'
        ELSE NULL
    END as location_risk,
    CASE 
        WHEN rt.device_id != rt.prev_device 
             AND rt.amount > cb.avg_amount + (2 * COALESCE(cb.stddev_amount, 0))
        THEN 'DEVICE_CHANGE_HIGH_VALUE'
        ELSE NULL
    END as device_risk,
    CASE 
        WHEN HOUR(rt.transaction_date) < cb.earliest_hour - 3
             OR HOUR(rt.transaction_date) > cb.latest_hour + 3
        THEN 'UNUSUAL_TIME'
        ELSE NULL
    END as time_risk,
    CASE 
        WHEN rt.amount > cb.avg_amount + (3 * COALESCE(cb.stddev_amount, 0))
        THEN 'AMOUNT_ANOMALY'
        ELSE NULL
    END as amount_risk,
    (CASE WHEN rt.country != rt.prev_country AND rt.prev_country IS NOT NULL THEN 3 ELSE 0 END +
     CASE WHEN rt.device_id != rt.prev_device AND rt.prev_device IS NOT NULL THEN 2 ELSE 0 END +
     CASE WHEN HOUR(rt.transaction_date) NOT BETWEEN cb.earliest_hour AND cb.latest_hour THEN 2 ELSE 0 END +
     CASE WHEN rt.amount > cb.avg_amount + (2 * COALESCE(cb.stddev_amount, 0)) THEN 3 ELSE 0 END
    ) as takeover_risk_score,
    cb.avg_amount as user_avg_amount,
    cb.typical_countries as user_typical_countries,
    cb.typical_devices as user_typical_devices,
    CURRENT_TIMESTAMP() as alert_generated_at
FROM recent_transactions rt
JOIN customer_baseline cb ON rt.customer_id = cb.customer_id
JOIN {{ ref('stg_customers') }} c ON rt.customer_id = c.customer_id
WHERE 
    (rt.country != rt.prev_country AND rt.prev_country IS NOT NULL AND TIMESTAMPDIFF(hour, rt.prev_timestamp, rt.transaction_date) < 3)
    OR (rt.device_id != rt.prev_device AND rt.prev_device IS NOT NULL AND rt.amount > cb.avg_amount * 1.5)
    OR HOUR(rt.transaction_date) NOT BETWEEN cb.earliest_hour AND cb.latest_hour
    OR rt.amount > cb.avg_amount + (2 * COALESCE(cb.stddev_amount, 0))
