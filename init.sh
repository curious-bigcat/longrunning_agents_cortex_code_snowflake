#!/bin/bash

echo "=================================================="
echo "AI-Driven Retail 360 & Predictive Churn Platform"
echo "Initialization Script"
echo "=================================================="
echo ""

echo "Checking Snowflake CLI installation..."
if ! command -v snow &> /dev/null; then
    echo "ERROR: Snowflake CLI not found. Please install: pip install snowflake-cli-labs"
    exit 1
fi
echo "✓ Snowflake CLI found"
echo ""

echo "Checking Snowflake connection..."
if ! snow connection test 2>/dev/null; then
    echo "WARNING: No active Snowflake connection found"
    echo "Please run: snow connection add"
    echo "Or set active connection: snow connection set-default <connection_name>"
else
    echo "✓ Snowflake connection active"
fi
echo ""

echo "Creating project directory structure..."
mkdir -p src/transformations/bronze
mkdir -p src/transformations/silver
mkdir -p src/transformations/gold
mkdir -p src/ml_pipelines
mkdir -p src/semantic_models
mkdir -p docs
echo "✓ Directory structure created"
echo ""

echo "Deploying infrastructure (databases, schemas, stages, warehouses)..."
if [ -f "setup.sql" ]; then
    echo "Executing setup.sql..."
    snow sql -f setup.sql
    echo "✓ Infrastructure deployed"
else
    echo "WARNING: setup.sql not found. Run this script after creating setup.sql"
fi
echo ""

echo "Uploading code to Snowflake stages..."
if snow stage list @RETAIL360_RAW.LANDING.CODE_STAGE 2>/dev/null; then
    snow stage copy ./src @RETAIL360_RAW.LANDING.CODE_STAGE --overwrite
    echo "✓ Code uploaded to CODE_STAGE"
else
    echo "WARNING: CODE_STAGE not found. Will upload after setup.sql runs"
fi
echo ""

echo "=================================================="
echo "Initialization Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "1. Review feature_list.json for implementation checklist"
echo "2. Update claude-progress.txt as you complete features"
echo "3. Follow one-feature-at-a-time implementation pattern"
echo "4. Commit changes after each verified feature"
echo ""
echo "To deploy infrastructure: ./init.sh"
echo "To check status: snow sql -q 'SHOW DATABASES'"
echo ""
