-- ================================================
-- AI-Driven Retail 360 & Predictive Churn Platform
-- Infrastructure Setup SQL
-- ================================================
-- Description: Creates foundational Snowflake objects
--              (databases, schemas, stages, warehouses)
-- ================================================

-- Set context
USE ROLE SYSADMIN;

-- ================================================
-- SECTION 1: CREATE DATABASES
-- ================================================
CREATE DATABASE IF NOT EXISTS RETAIL360_RAW
  COMMENT = 'Raw landing zone for retail data ingestion';

CREATE DATABASE IF NOT EXISTS RETAIL360_SILVER
  COMMENT = 'Cleaned and transformed data layer';

CREATE DATABASE IF NOT EXISTS RETAIL360_GOLD
  COMMENT = 'Analytics-ready aggregated data layer';

CREATE DATABASE IF NOT EXISTS RETAIL360_ML
  COMMENT = 'Machine learning models and features';

-- ================================================
-- SECTION 2: CREATE SCHEMAS
-- ================================================

-- RAW DATABASE SCHEMAS
USE DATABASE RETAIL360_RAW;

CREATE SCHEMA IF NOT EXISTS LANDING
  COMMENT = 'Landing schema for raw data ingestion';

-- SILVER DATABASE SCHEMAS
USE DATABASE RETAIL360_SILVER;

CREATE SCHEMA IF NOT EXISTS CUSTOMER_DATA
  COMMENT = 'Cleaned customer dimension data';

CREATE SCHEMA IF NOT EXISTS ORDER_DATA
  COMMENT = 'Cleaned order fact data';

CREATE SCHEMA IF NOT EXISTS PRODUCT_DATA
  COMMENT = 'Cleaned product dimension data';

CREATE SCHEMA IF NOT EXISTS METADATA
  COMMENT = 'Metadata and logging tables';

-- GOLD DATABASE SCHEMAS
USE DATABASE RETAIL360_GOLD;

CREATE SCHEMA IF NOT EXISTS ANALYTICS
  COMMENT = 'Analytics-ready aggregated views and tables';

CREATE SCHEMA IF NOT EXISTS ML_FEATURES
  COMMENT = 'Feature engineering for ML models';

-- ML DATABASE SCHEMAS
USE DATABASE RETAIL360_ML;

CREATE SCHEMA IF NOT EXISTS MODELS
  COMMENT = 'ML model registry';

CREATE SCHEMA IF NOT EXISTS EXPERIMENTS
  COMMENT = 'ML experimentation and tracking';

-- ================================================
-- SECTION 3: CREATE STAGES
-- ================================================

-- Stages for code and documents
USE DATABASE RETAIL360_RAW;
USE SCHEMA LANDING;

CREATE STAGE IF NOT EXISTS CODE_STAGE
  COMMENT = 'Stage for Python/SQL code artifacts'
  DIRECTORY = (ENABLE = TRUE);

CREATE STAGE IF NOT EXISTS DOCS
  COMMENT = 'Stage for product/policy documents for Cortex Search'
  DIRECTORY = (ENABLE = TRUE);

CREATE STAGE IF NOT EXISTS RAW_DATA_STAGE
  COMMENT = 'Stage for raw CSV/JSON data files'
  DIRECTORY = (ENABLE = TRUE);

-- Stage for semantic models
USE DATABASE RETAIL360_GOLD;
USE SCHEMA ANALYTICS;

CREATE STAGE IF NOT EXISTS SEMANTIC_MODELS
  COMMENT = 'Stage for Cortex Analyst semantic model YAML files'
  DIRECTORY = (ENABLE = TRUE);

-- ================================================
-- SECTION 4: CREATE WAREHOUSES
-- ================================================

-- General compute warehouse
CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH
  WITH
  WAREHOUSE_SIZE = 'SMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE
  COMMENT = 'General purpose compute warehouse';

-- Analytics warehouse
CREATE WAREHOUSE IF NOT EXISTS ANALYTICS_WH
  WITH
  WAREHOUSE_SIZE = 'MEDIUM'
  AUTO_SUSPEND = 120
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE
  COMMENT = 'Warehouse for analytics workloads';

-- ML training warehouse
CREATE WAREHOUSE IF NOT EXISTS ML_WH
  WITH
  WAREHOUSE_SIZE = 'LARGE'
  AUTO_SUSPEND = 300
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE
  COMMENT = 'Warehouse for ML training and inference';

-- ================================================
-- SECTION 5: CREATE TAG FOR PII
-- ================================================
USE DATABASE RETAIL360_RAW;
USE SCHEMA LANDING;

CREATE TAG IF NOT EXISTS PII
  ALLOWED_VALUES 'EMAIL', 'PHONE', 'ADDRESS', 'SSN', 'CREDIT_CARD'
  COMMENT = 'Tag to identify PII columns for compliance';

-- ================================================
-- SECTION 6: GRANT PERMISSIONS (if using custom roles)
-- ================================================
-- Note: Adjust roles as needed for your organization

-- Grant database usage to PUBLIC (adjust as needed)
GRANT USAGE ON DATABASE RETAIL360_RAW TO ROLE PUBLIC;
GRANT USAGE ON DATABASE RETAIL360_SILVER TO ROLE PUBLIC;
GRANT USAGE ON DATABASE RETAIL360_GOLD TO ROLE PUBLIC;
GRANT USAGE ON DATABASE RETAIL360_ML TO ROLE PUBLIC;

-- Grant schema usage
GRANT USAGE ON ALL SCHEMAS IN DATABASE RETAIL360_RAW TO ROLE PUBLIC;
GRANT USAGE ON ALL SCHEMAS IN DATABASE RETAIL360_SILVER TO ROLE PUBLIC;
GRANT USAGE ON ALL SCHEMAS IN DATABASE RETAIL360_GOLD TO ROLE PUBLIC;
GRANT USAGE ON ALL SCHEMAS IN DATABASE RETAIL360_ML TO ROLE PUBLIC;

-- Grant warehouse usage
GRANT USAGE ON WAREHOUSE COMPUTE_WH TO ROLE PUBLIC;
GRANT USAGE ON WAREHOUSE ANALYTICS_WH TO ROLE PUBLIC;
GRANT USAGE ON WAREHOUSE ML_WH TO ROLE PUBLIC;

-- ================================================
-- SECTION 7: VALIDATION QUERIES
-- ================================================

-- Verify databases
SHOW DATABASES LIKE 'RETAIL360%';

-- Verify schemas in RAW
USE DATABASE RETAIL360_RAW;
SHOW SCHEMAS;

-- Verify schemas in SILVER
USE DATABASE RETAIL360_SILVER;
SHOW SCHEMAS;

-- Verify schemas in GOLD
USE DATABASE RETAIL360_GOLD;
SHOW SCHEMAS;

-- Verify schemas in ML
USE DATABASE RETAIL360_ML;
SHOW SCHEMAS;

-- Verify stages
USE DATABASE RETAIL360_RAW;
USE SCHEMA LANDING;
SHOW STAGES;

USE DATABASE RETAIL360_GOLD;
USE SCHEMA ANALYTICS;
SHOW STAGES;

-- Verify warehouses
SHOW WAREHOUSES LIKE '%_WH';

-- Verify tag
USE DATABASE RETAIL360_RAW;
USE SCHEMA LANDING;
SHOW TAGS;

-- ================================================
-- Infrastructure Setup Complete
-- ================================================
SELECT 'Infrastructure setup complete! Ready for Bronze layer implementation.' AS STATUS;
