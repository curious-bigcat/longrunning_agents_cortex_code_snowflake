-- FIN_RISK_DB Initialization SQL
-- Phase 1: Database Setup & Core Infrastructure
-- Session: SESSION-001
-- Date: 2025-12-15

USE ROLE accountadmin;

-- Step 1: Create database and schemas
CREATE DATABASE IF NOT EXISTS FIN_RISK_DB;
USE DATABASE FIN_RISK_DB;

CREATE SCHEMA IF NOT EXISTS RAW_DATA;
CREATE SCHEMA IF NOT EXISTS FRAUD_MODEL;
CREATE SCHEMA IF NOT EXISTS AUDIT_LOGS;
CREATE SCHEMA IF NOT EXISTS ML_MODELS;
CREATE SCHEMA IF NOT EXISTS GENAI_TOOLS;

-- Step 2: Create warehouse
CREATE WAREHOUSE IF NOT EXISTS COMPUTE_WH 
  WITH WAREHOUSE_SIZE = 'XSMALL' 
  AUTO_SUSPEND = 60 
  AUTO_RESUME = TRUE;

-- Step 3: Grant Cortex privileges
GRANT DATABASE ROLE SNOWFLAKE.CORTEX_USER TO ROLE accountadmin;

-- Step 4: Initialize completed features
-- This SQL can be run to recreate Phase 1 infrastructure

-- Base Tables
USE SCHEMA FIN_RISK_DB.RAW_DATA;

-- TRANSACTIONS table
CREATE OR REPLACE TABLE TRANSACTIONS (
    transaction_id VARCHAR(50) PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    timestamp TIMESTAMP_NTZ NOT NULL,
    amount DECIMAL(18,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    merchant_id VARCHAR(50),
    merchant_category VARCHAR(50),
    country VARCHAR(50),
    payment_method VARCHAR(20),
    status VARCHAR(20) DEFAULT 'completed',
    ip_address VARCHAR(50),
    device_id VARCHAR(50),
    is_international BOOLEAN,
    risk_score DECIMAL(5,2),
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    updated_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- CUSTOMERS table
CREATE OR REPLACE TABLE CUSTOMERS (
    customer_id VARCHAR(50) PRIMARY KEY,
    full_name VARCHAR(100),
    email VARCHAR(100),
    phone VARCHAR(20),
    country VARCHAR(50),
    date_of_birth DATE,
    onboarding_date DATE,
    kyc_status VARCHAR(20),
    risk_level VARCHAR(20),
    account_balance DECIMAL(18,2),
    credit_limit DECIMAL(18,2),
    is_pep BOOLEAN DEFAULT FALSE,
    watchlist_match BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- AML_REGULATIONS table
CREATE OR REPLACE TABLE AML_REGULATIONS (
    regulation_id VARCHAR(50) PRIMARY KEY,
    regulation_text TEXT,
    category VARCHAR(50),
    jurisdiction VARCHAR(50),
    effective_date DATE,
    title VARCHAR(200)
);

-- Audit tracking
USE SCHEMA FIN_RISK_DB.AUDIT_LOGS;

CREATE OR REPLACE TABLE AGENT_PROGRESS (
    session_id VARCHAR(50),
    session_date TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
    feature_id VARCHAR(20),
    feature_name VARCHAR(200),
    status VARCHAR(20),
    execution_time_seconds NUMBER,
    notes TEXT,
    created_by VARCHAR(100) DEFAULT CURRENT_USER()
);

-- Fraud Model Objects
USE SCHEMA FIN_RISK_DB.FRAUD_MODEL;

-- FD001: Transaction Velocity Check
CREATE OR REPLACE DYNAMIC TABLE VELOCITY_CHECK_DT
  TARGET_LAG = '5 minutes'
  WAREHOUSE = COMPUTE_WH
  AS 
    SELECT 
      user_id,
      COUNT(*) as high_value_txn_count,
      SUM(amount) as total_amount,
      MAX(timestamp) as last_transaction_time,
      ARRAY_AGG(DISTINCT country) as countries,
      ARRAY_AGG(DISTINCT payment_method) as payment_methods,
      CURRENT_TIMESTAMP() as alert_generated_at
    FROM FIN_RISK_DB.RAW_DATA.TRANSACTIONS
    WHERE timestamp >= DATEADD(hour, -24, CURRENT_TIMESTAMP())
      AND amount > 5000
      AND status = 'completed'
    GROUP BY user_id
    HAVING COUNT(*) >= 5;

-- KYC006: Customer Risk Score Calculator
CREATE OR REPLACE FUNCTION CALCULATE_RISK_SCORE_UDF(
    kyc_status VARCHAR,
    is_pep BOOLEAN,
    watchlist_match BOOLEAN,
    account_age_days NUMBER,
    transaction_count NUMBER,
    avg_transaction_amount NUMBER
)
RETURNS NUMBER(5,2)
LANGUAGE SQL
AS
$$
    CASE 
        WHEN watchlist_match = TRUE THEN 95.00
        WHEN is_pep = TRUE AND kyc_status != 'verified' THEN 90.00
        WHEN kyc_status = 'pending' AND transaction_count > 10 THEN 75.00
        WHEN is_pep = TRUE AND avg_transaction_amount > 10000 THEN 70.00
        WHEN kyc_status = 'incomplete' THEN 65.00
        WHEN kyc_status = 'pending' THEN 50.00
        WHEN account_age_days < 30 AND avg_transaction_amount > 5000 THEN 45.00
        WHEN account_age_days < 30 THEN 35.00
        WHEN kyc_status = 'verified' AND account_age_days > 365 THEN 10.00
        WHEN kyc_status = 'verified' THEN 15.00
        ELSE 25.00
    END
$$;

-- AML001: CTR Alerts
CREATE OR REPLACE DYNAMIC TABLE CTR_ALERTS_DT
  TARGET_LAG = '5 minutes'
  WAREHOUSE = COMPUTE_WH
  AS
    SELECT 
      t.user_id,
      c.full_name,
      c.country as customer_country,
      DATE(t.timestamp) as transaction_date,
      COUNT(t.transaction_id) as transaction_count,
      SUM(t.amount) as total_daily_amount,
      ARRAY_AGG(OBJECT_CONSTRUCT(
        'transaction_id', t.transaction_id,
        'amount', t.amount,
        'timestamp', t.timestamp,
        'merchant', t.merchant_id
      )) as transaction_details,
      CASE 
        WHEN SUM(t.amount) >= 10000 THEN 'CTR_REQUIRED'
        ELSE 'BELOW_THRESHOLD'
      END as ctr_status,
      CURRENT_TIMESTAMP() as alert_generated_at
    FROM FIN_RISK_DB.RAW_DATA.TRANSACTIONS t
    INNER JOIN FIN_RISK_DB.RAW_DATA.CUSTOMERS c ON t.user_id = c.customer_id
    WHERE t.timestamp >= DATEADD(day, -7, CURRENT_TIMESTAMP())
      AND t.status = 'completed'
    GROUP BY 
      t.user_id, 
      c.full_name,
      c.country,
      DATE(t.timestamp)
    HAVING SUM(t.amount) >= 10000;

-- GenAI Tools
USE SCHEMA FIN_RISK_DB.GENAI_TOOLS;

-- Create stage for semantic models
CREATE OR REPLACE STAGE SEMANTIC_MODELS;

-- GEN001: Cortex Search Service
-- Note: Must upload transaction_semantic_model.yaml first, then create search service
-- CREATE CORTEX SEARCH SERVICE REG_DOC_SEARCH ...

-- GEN003: FIN_RISK_AGENT
-- Note: Create via SQL after semantic model is uploaded
-- CREATE AGENT FIN_RISK_AGENT FROM SPECIFICATION ...

SELECT 'Initialization SQL ready - Run steps 1-4, then load data and create GenAI components' AS status;
