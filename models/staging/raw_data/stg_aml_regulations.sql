{{ config(
    materialized='view',
    schema='raw_data'
) }}

WITH source AS (
    SELECT 
        regulation_id,
        document_title,
        document_content,
        regulation_category,
        jurisdiction,
        effective_date,
        last_updated
    FROM {{ source('raw_data', 'aml_regulations') }}
)

SELECT
    regulation_id,
    TRIM(document_title) AS document_title,
    document_content,
    regulation_category,
    UPPER(jurisdiction) AS jurisdiction,
    effective_date,
    last_updated,
    CURRENT_TIMESTAMP() AS loaded_at
FROM source
WHERE regulation_id IS NOT NULL
