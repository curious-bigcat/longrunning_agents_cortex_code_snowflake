# AI-Driven Retail 360 & Predictive Churn Platform

A complete end-to-end retail analytics platform built on Snowflake, featuring automated data pipelines, machine learning-powered churn prediction, and conversational AI interfaces.

## 🏗️ Project Overview

This project demonstrates a production-ready retail analytics solution using Snowflake's native capabilities:

- **Data Pipeline**: Bronze → Silver → Gold medallion architecture
- **ML Intelligence**: Snowpark ML for customer churn prediction
- **AI Interface**: Cortex Agent with natural language querying via Cortex Analyst and Cortex Search
- **Automation**: Snowflake Tasks & Streams for incremental processing

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       RETAIL360 PLATFORM                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │   BRONZE     │───▶│   SILVER     │───▶│    GOLD      │      │
│  │  (Raw Data)  │    │ (Cleansed)   │    │ (Analytics)  │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│         │                    │                    │              │
│         │                    │                    │              │
│    [Streams]           [Tasks]             [Views & Tables]     │
│         │                    │                    │              │
│         └────────────────────┴────────────────────┘              │
│                              │                                   │
│                    ┌─────────▼─────────┐                        │
│                    │   ML PIPELINE     │                        │
│                    │  (Snowpark ML)    │                        │
│                    │  Churn Prediction │                        │
│                    └─────────┬─────────┘                        │
│                              │                                   │
│                    ┌─────────▼─────────┐                        │
│                    │  CORTEX AGENT     │                        │
│                    │  (Conversational  │                        │
│                    │   AI Interface)   │                        │
│                    └───────────────────┘                        │
│                     │         │        │                         │
│              ┌──────┘         │        └──────┐                 │
│              │                │               │                 │
│      [Cortex Analyst]  [Cortex Search]  [Execute SQL]          │
│              │                │               │                 │
│         (Semantic         (Product       (Ad-hoc              │
│          Model)           Documents)      Queries)             │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Getting Started

### Prerequisites

- Snowflake Account (Standard Edition or higher)
- Snowflake CLI installed (`snow --version`)
- Active Snowflake connection configured
- Role with privileges: CREATE DATABASE, CREATE SCHEMA, CREATE WAREHOUSE, CREATE CORTEX SEARCH SERVICE, CREATE AGENT

### Quick Start

```bash
# 1. Clone the repository
git clone <repository-url>
cd claude-quickstarts

# 2. Set up Snowflake connection
snow connection add

# 3. Deploy infrastructure
snow sql -f setup.sql

# 4. Verify deployment
snow sql -q "SHOW DATABASES LIKE 'RETAIL360%'"
```

## 📁 Project Structure

```
.
├── README.md                      # This file
├── setup.sql                      # Infrastructure DDL
├── init.sh                        # Deployment automation script
├── feature_list.json              # 206 atomic test cases
├── claude-progress.txt            # Session-to-session progress log
│
├── src/
│   ├── transformations/           # SQL transformation logic
│   │   ├── bronze/               # Raw data ingestion
│   │   ├── silver/               # Data cleansing
│   │   └── gold/                 # Analytics aggregations
│   │
│   ├── ml_pipelines/             # Machine learning pipelines
│   │   └── train_churn_model.py  # Snowpark ML training script
│   │
│   ├── semantic_models/           # Cortex Analyst YAML files
│   │   └── customer_360_semantic_model.yaml
│   │
│   └── agent_spec.json           # Cortex Agent configuration
│
└── docs/                          # Additional documentation
```

## 🗂️ Data Architecture

### Databases & Schemas

| Database | Schema | Purpose |
|----------|--------|---------|
| `RETAIL360_RAW` | `LANDING` | Bronze layer - raw data ingestion |
| `RETAIL360_SILVER` | `CUSTOMER_DATA` | Silver - cleansed customer data |
| `RETAIL360_SILVER` | `ORDER_DATA` | Silver - cleansed order data |
| `RETAIL360_SILVER` | `PRODUCT_DATA` | Silver - cleansed product data |
| `RETAIL360_GOLD` | `ANALYTICS` | Gold - analytics views & aggregations |
| `RETAIL360_GOLD` | `ML_FEATURES` | Gold - ML feature engineering |
| `RETAIL360_ML` | `MODELS` | ML model registry |
| `RETAIL360_ML` | `AGENTS` | Cortex Agent definitions |

### Key Tables & Views

#### Bronze Layer
- `RAW_CUSTOMERS`: Raw customer demographics
- `RAW_ORDERS`: Raw order transactions
- `RAW_PRODUCTS`: Raw product catalog
- `RAW_TRANSACTIONS`: Raw transaction details

#### Silver Layer
- `DIM_CUSTOMERS_TBL`: Cleansed customer dimension
- `FACT_ORDERS_TBL`: Cleansed order facts
- `DIM_PRODUCTS`: Product dimension with categories

#### Gold Layer
- `CUSTOMER_360`: Complete customer view with RFM analysis, CLV, churn risk
- `SALES_SUMMARY`: Sales metrics by time period
- `PRODUCT_PERFORMANCE`: Product-level analytics
- `PREDICT_CHURN`: ML-powered churn predictions (probability + binary)

## 🤖 Machine Learning Pipeline

### Churn Prediction Model

The platform includes a production-ready churn prediction system:

**Features Used:**
- Recency (days since last purchase)
- Frequency (total orders)
- Monetary (lifetime value)
- Average order value
- Customer tenure
- Return rate
- Engagement score

**Model Details:**
- Algorithm: XGBoost Classifier (Snowpark ML)
- Target: Binary classification (churned vs active)
- Output: Churn probability (0-1) + binary prediction
- Training Data: 80/20 train/test split
- Registry: Versioned in Snowflake ML Registry
- Inference: SQL-based predictions via model UDFs

**Accessing Predictions:**
```sql
SELECT 
    CUSTOMER_ID,
    CUSTOMER_NAME,
    CHURN_PROBABILITY,
    IS_CHURN,
    CASE 
        WHEN CHURN_PROBABILITY > 0.7 THEN 'HIGH RISK'
        WHEN CHURN_PROBABILITY > 0.4 THEN 'MEDIUM RISK'
        ELSE 'LOW RISK'
    END AS RISK_LEVEL
FROM RETAIL360_GOLD.ANALYTICS.PREDICT_CHURN
WHERE IS_CHURN = 1
ORDER BY CHURN_PROBABILITY DESC;
```

## 🧠 Cortex AI Features

### 1. Cortex Analyst (Text-to-SQL)

Natural language queries over structured data via semantic model:

```sql
-- Example queries the agent can answer:
-- "What are the top 10 customers by lifetime value?"
-- "Show me monthly revenue trends for 2024"
-- "Which customers have high churn risk?"
-- "What's the average order value by customer segment?"
```

**Semantic Model Location:**
```
@RETAIL360_GOLD.ANALYTICS.SEMANTIC_MODELS/semantic_models/customer_360_semantic_model.yaml
```

### 2. Cortex Search (RAG)

Vector search over unstructured product documentation:

```sql
-- Search service details
SHOW CORTEX SEARCH SERVICES IN RETAIL360_RAW.LANDING;

-- Example queries:
-- "Find product return policies"
-- "What are the best practices for customer retention?"
```

### 3. Cortex Agent

Conversational interface orchestrating multiple tools:

**Agent Name:** `RETAIL360_ML.AGENTS.RETAIL360_AGENT`

**Capabilities:**
- Query structured data (via Cortex Analyst)
- Search documentation (via Cortex Search)
- Execute ad-hoc SQL (via System Execute SQL)
- Multi-turn conversations with context
- Intelligent tool selection

**Using the Agent:**

Via REST API:
```bash
# 1. Create a conversation thread
curl -X POST "$SNOWFLAKE_HOST/api/v2/cortex/threads" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"origin_application": "retail_analytics"}'

# 2. Send a message
curl -X POST "$SNOWFLAKE_HOST/api/v2/databases/RETAIL360_ML/schemas/AGENTS/agents/RETAIL360_AGENT:run" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "thread_id": "<thread_id>",
    "parent_message_id": "0",
    "messages": [{
      "role": "user",
      "content": [{"type": "text", "text": "Who are my top 5 at-risk customers?"}]
    }]
  }'
```

## ⚙️ Automated Orchestration

### Task Hierarchy

```
RETAIL360_MASTER_DAG (Root Task - Runs hourly)
    ↓
TASK_TRANSFORM_SILVER (Silver transformations)
    ↓
TASK_REFRESH_GOLD (Gold aggregations)
    ↓
TASK_SCORE_CHURN (ML scoring)
```

### Managing Tasks

```sql
-- View all tasks
SHOW TASKS IN SCHEMA RETAIL360_RAW.LANDING;

-- Check task execution history
SELECT *
FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY())
WHERE NAME LIKE '%RETAIL360%'
ORDER BY SCHEDULED_TIME DESC
LIMIT 10;

-- Pause/Resume tasks
ALTER TASK RETAIL360_RAW.LANDING.RETAIL360_MASTER_DAG SUSPEND;
ALTER TASK RETAIL360_RAW.LANDING.RETAIL360_MASTER_DAG RESUME;

-- Execute task manually
EXECUTE TASK RETAIL360_RAW.LANDING.RETAIL360_MASTER_DAG;
```

## 📈 Business Use Cases

### 1. Customer 360 Analytics
View comprehensive customer profiles including purchase behavior, loyalty metrics, and predictive insights.

### 2. Churn Prevention
Identify at-risk customers proactively and take action before they churn.

### 3. Sales Performance Tracking
Monitor revenue trends, product performance, and seasonal patterns.

### 4. Natural Language BI
Enable business users to query data using conversational questions without SQL knowledge.

### 5. Product Knowledge Retrieval
Search documentation and best practices using semantic search.

## 🔧 Configuration

### Warehouses

| Warehouse | Size | Purpose |
|-----------|------|---------|
| `COMPUTE_WH` | Small | General compute, task orchestration |
| `ANALYTICS_WH` | Medium | Analytics queries, agent operations |
| `ML_WH` | Large | ML model training |

### Stages

| Stage | Purpose |
|-------|---------|
| `@RETAIL360_RAW.LANDING.CODE_STAGE` | Python code artifacts |
| `@RETAIL360_RAW.LANDING.DOCS` | Product documentation |
| `@RETAIL360_GOLD.ANALYTICS.SEMANTIC_MODELS` | Semantic model YAML files |

## 🧪 Testing & Validation

### Feature Testing

All 206 features are tracked in `feature_list.json`:

```bash
# Check completion status
jq '.features[] | select(.passes == false) | {id, description}' feature_list.json

# Total progress
jq '[.features[] | select(.passes == true)] | length' feature_list.json
```

### Validation Queries

```sql
-- Validate pipeline data flow
SELECT COUNT(*) AS bronze_customers FROM RETAIL360_RAW.LANDING.RAW_CUSTOMERS;
SELECT COUNT(*) AS silver_customers FROM RETAIL360_SILVER.CUSTOMER_DATA.DIM_CUSTOMERS_TBL;
SELECT COUNT(*) AS gold_customer_360 FROM RETAIL360_GOLD.ANALYTICS.CUSTOMER_360;

-- Check churn predictions
SELECT 
    COUNT(*) AS total_customers,
    SUM(CASE WHEN IS_CHURN = 1 THEN 1 ELSE 0 END) AS predicted_churners,
    AVG(CHURN_PROBABILITY) AS avg_churn_prob
FROM RETAIL360_GOLD.ANALYTICS.PREDICT_CHURN;

-- Verify task orchestration
SELECT 
    NAME,
    STATE,
    LAST_COMMITTED_ON,
    PREDECESSORS
FROM TABLE(INFORMATION_SCHEMA.TASKS)
WHERE DATABASE_NAME = 'RETAIL360_RAW'
ORDER BY NAME;
```

## 🔐 Security & Compliance

### PII Tagging

All PII columns are tagged for governance:

```sql
-- View PII tags
SELECT 
    TABLE_SCHEMA,
    TABLE_NAME,
    COLUMN_NAME,
    TAG_NAME,
    TAG_VALUE
FROM SNOWFLAKE.ACCOUNT_USAGE.TAG_REFERENCES
WHERE TAG_NAME = 'PII'
    AND OBJECT_DATABASE = 'RETAIL360_RAW';
```

### Access Control

```sql
-- Grant read access to analysts
GRANT USAGE ON DATABASE RETAIL360_GOLD TO ROLE ANALYST_ROLE;
GRANT USAGE ON SCHEMA RETAIL360_GOLD.ANALYTICS TO ROLE ANALYST_ROLE;
GRANT SELECT ON ALL VIEWS IN SCHEMA RETAIL360_GOLD.ANALYTICS TO ROLE ANALYST_ROLE;

-- Grant agent usage
GRANT USAGE ON AGENT RETAIL360_ML.AGENTS.RETAIL360_AGENT TO ROLE ANALYST_ROLE;
```

## 📊 Performance Optimization

### Clustering Keys

```sql
-- Customer 360 clustered on customer segment
ALTER TABLE RETAIL360_GOLD.ANALYTICS.CUSTOMER_360 
CLUSTER BY (CUSTOMER_SEGMENT);

-- Orders clustered on date
ALTER TABLE RETAIL360_SILVER.ORDER_DATA.FACT_ORDERS_TBL 
CLUSTER BY (ORDER_DATE);
```

### Query Optimization

- Use `CUSTOMER_360` view for comprehensive analytics (pre-aggregated)
- Leverage `PREDICT_CHURN` table for churn analysis (pre-scored)
- Utilize Cortex Agent for natural language queries (optimized SQL generation)

## 🐛 Troubleshooting

### Common Issues

**Issue:** Tasks not executing
```sql
-- Check task state
SHOW TASKS;

-- View error history
SELECT * FROM TABLE(INFORMATION_SCHEMA.TASK_HISTORY())
WHERE STATE = 'FAILED'
ORDER BY SCHEDULED_TIME DESC;
```

**Issue:** Agent not responding
```sql
-- Verify agent exists
SHOW AGENTS IN SCHEMA RETAIL360_ML.AGENTS;

-- Check permissions
SHOW GRANTS ON AGENT RETAIL360_ML.AGENTS.RETAIL360_AGENT;
```

**Issue:** ML predictions unavailable
```sql
-- Verify model exists
SHOW MODELS IN RETAIL360_ML.MODELS;

-- Test scoring procedure
CALL RETAIL360_GOLD.ANALYTICS.SCORE_CHURN_PREDICTIONS();
```

## 📚 Additional Resources

- [Snowflake Cortex Agents Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Cortex Analyst Guide](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst)
- [Snowpark ML Documentation](https://docs.snowflake.com/en/developer-guide/snowpark-ml/index)
- [Cortex Search Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search)

## 🤝 Contributing

This project follows the **Long-Running Agent Pattern** for incremental development:

1. Read `claude-progress.txt` for context
2. Implement one feature from `feature_list.json`
3. Verify with validation query
4. Update `feature_list.json` (set `passes: true`)
5. Commit with `feat: [FEATURE-ID] description`

## 📝 License

This project is provided as a reference implementation for Snowflake customers.

## 🎯 Definition of Done

✅ **Pipeline**: SHOW TASKS confirms orchestration is active  
✅ **ML Registry**: Model registered and callable via SQL  
✅ **Lineage**: Complete data flow from source to predictions  
✅ **Automation**: All 206 feature tests passing  
✅ **AI Interface**: Cortex Agent operational with multi-tool orchestration

---

**Built with ❄️ Snowflake Native Architecture**

For questions or support, refer to the project's `claude-progress.txt` for detailed implementation history.
