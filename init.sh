#!/bin/bash

set -e

echo "========================================="
echo "Retail 360 & Churn Platform - Init Script"
echo "========================================="

echo ""
echo "Step 1: Creating Snowflake databases and schemas..."

snow sql -q "CREATE DATABASE IF NOT EXISTS RETAIL_ANALYTICS;"

snow sql -q "CREATE SCHEMA IF NOT EXISTS RETAIL_ANALYTICS.bronze COMMENT='Raw data layer with minimal transformations';"
snow sql -q "CREATE SCHEMA IF NOT EXISTS RETAIL_ANALYTICS.silver COMMENT='Enriched data layer with Cortex AI sentiment';"
snow sql -q "CREATE SCHEMA IF NOT EXISTS RETAIL_ANALYTICS.gold COMMENT='Final consumption layer with ML predictions';"
snow sql -q "CREATE SCHEMA IF NOT EXISTS RETAIL_ANALYTICS.semantic_models COMMENT='Cortex Analyst semantic model definitions';"

echo ""
echo "Step 2: Creating stages for data ingestion..."

snow sql -q "USE DATABASE RETAIL_ANALYTICS;"
snow sql -q "CREATE STAGE IF NOT EXISTS RETAIL_ANALYTICS.bronze.raw_landing COMMENT='Landing zone for raw files and product manuals';"

echo ""
echo "Step 3: Creating warehouse for compute..."

snow sql -q "CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH 
  WAREHOUSE_SIZE = XSMALL 
  AUTO_SUSPEND = 60 
  AUTO_RESUME = TRUE 
  COMMENT = 'Warehouse for dbt transformations and ML workloads';"

snow sql -q "USE WAREHOUSE COMPUTE_WH;"

echo ""
echo "Step 4: Granting privileges..."

snow sql -q "GRANT USAGE ON DATABASE RETAIL_ANALYTICS TO ROLE ACCOUNTADMIN;"
snow sql -q "GRANT USAGE ON ALL SCHEMAS IN DATABASE RETAIL_ANALYTICS TO ROLE ACCOUNTADMIN;"
snow sql -q "GRANT CREATE TABLE ON ALL SCHEMAS IN DATABASE RETAIL_ANALYTICS TO ROLE ACCOUNTADMIN;"
snow sql -q "GRANT CREATE VIEW ON ALL SCHEMAS IN DATABASE RETAIL_ANALYTICS TO ROLE ACCOUNTADMIN;"
snow sql -q "GRANT CREATE MODEL ON SCHEMA RETAIL_ANALYTICS.gold TO ROLE ACCOUNTADMIN;"

echo ""
echo "Step 5: Setting up Python virtual environment..."

if [ ! -d "venv" ]; then
  python3 -m venv venv
  echo "Virtual environment created"
fi

source venv/bin/activate

echo "Installing Python dependencies..."
pip install --upgrade pip
pip install dbt-snowflake snowflake-snowpark-python snowflake-ml-python pandas scikit-learn xgboost

echo ""
echo "Step 6: Installing dbt dependencies..."

cd dbt_project
dbt deps || echo "No packages to install"
cd ..

echo ""
echo "========================================="
echo "✅ Initialization complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Review feature_list.json for development roadmap"
echo "3. Start implementing bronze layer models"
echo ""
echo "Usage:"
echo "  dbt run --select tag:bronze"
echo "  dbt test --select tag:bronze"
echo ""
