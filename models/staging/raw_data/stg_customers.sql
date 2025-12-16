{{ config(
    materialized='view',
    schema='raw_data'
) }}

WITH source AS (
    SELECT 
        customer_id,
        full_name,
        email,
        phone,
        country,
        date_of_birth,
        onboarding_date,
        kyc_status,
        risk_level,
        account_balance,
        credit_limit,
        is_pep,
        watchlist_match,
        created_at
    FROM {{ source('raw_data', 'customers') }}
)

SELECT
    customer_id,
    TRIM(full_name) AS full_name,
    LOWER(TRIM(email)) AS email,
    phone,
    UPPER(country) AS country,
    date_of_birth,
    onboarding_date,
    LOWER(kyc_status) AS kyc_status,
    LOWER(risk_level) AS risk_level,
    account_balance,
    credit_limit,
    COALESCE(is_pep, FALSE) AS is_pep,
    COALESCE(watchlist_match, FALSE) AS watchlist_match,
    created_at,
    CURRENT_TIMESTAMP() AS loaded_at
FROM source
WHERE customer_id IS NOT NULL
