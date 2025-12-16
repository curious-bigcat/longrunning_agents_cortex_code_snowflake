# FIN_RISK_DB - Fraud & Compliance Agent System

A comprehensive fraud detection and regulatory compliance monitoring system built on Snowflake, featuring Cortex AI capabilities for intelligent fraud analysis and compliance automation.

## 🎯 Project Overview

This project implements a 45-feature fraud detection and AML compliance system using Snowflake's advanced capabilities:
- **Dynamic Tables** for real-time fraud monitoring
- **Cortex Search** for regulatory document retrieval
- **Cortex Analyst** for natural language data queries
- **Cortex Agent** for multi-tool orchestration
- **ML Models** for anomaly detection (Phase 2)

## 📊 Current Status: Phase 1 Complete ✅

**Features Implemented:** 6/45  
**Phase:** 1 of 3  
**Date:** December 15, 2025

## 🏗️ Architecture

```
FIN_RISK_DB/
├── RAW_DATA/           # Source data tables
│   ├── TRANSACTIONS    # 1,200 transaction records
│   ├── CUSTOMERS       # 100 customer profiles
│   └── AML_REGULATIONS # 10 compliance documents
├── FRAUD_MODEL/        # Fraud detection objects
│   ├── VELOCITY_CHECK_DT      # Transaction velocity monitoring
│   ├── CTR_ALERTS_DT          # Currency Transaction Reports
│   └── CALCULATE_RISK_SCORE_UDF  # Risk scoring function
├── AUDIT_LOGS/         # State tracking
│   └── AGENT_PROGRESS
├── ML_MODELS/          # ML model objects (Phase 2)
└── GENAI_TOOLS/        # Cortex AI components
    ├── REG_DOC_SEARCH          # Cortex Search service
    ├── SEMANTIC_MODELS/        # Stage with semantic model YAML
    └── FIN_RISK_AGENT          # Multi-tool Cortex Agent
```

## 🚀 Quick Start

### Prerequisites
- Snowflake account with Cortex features enabled
- `accountadmin` role or equivalent privileges
- `COMPUTE_WH` warehouse (or any warehouse)

### Setup

1. **Initialize the database:**
```sql
-- Run the initialization script
@init.sql
```

2. **Load sample data:**
```sql
-- Sample data is automatically generated via GENERATOR() function
-- See init.sql for data generation queries
```

3. **Upload semantic model:**
```bash
PUT file:///path/to/transaction_semantic_model.yaml 
  @FIN_RISK_DB.GENAI_TOOLS.SEMANTIC_MODELS 
  AUTO_COMPRESS=FALSE 
  OVERWRITE=TRUE;
```

4. **Access the agent:**
- Via Snowflake Intelligence UI: Navigate to Agents → FIN_RISK_AGENT
- Via REST API: Use Cortex Agent REST API endpoints

## 📦 Implemented Features

### Fraud Detection (1/10)
| Feature ID | Name | Type | Status |
|------------|------|------|--------|
| FD001 | Transaction Velocity Check | Dynamic Table | ✅ Complete |

**Details:** Monitors users with 5+ transactions over $5,000 in 24 hours

### AML Compliance (1/10)
| Feature ID | Name | Type | Status |
|------------|------|------|--------|
| AML001 | CTR Alerts | Dynamic Table | ✅ Complete |

**Details:** Flags daily transactions exceeding $10,000 requiring Currency Transaction Reports

### KYC Verification (1/10)
| Feature ID | Name | Type | Status |
|------------|------|------|--------|
| KYC006 | Customer Risk Score Calculator | UDF | ✅ Complete |

**Details:** Calculates composite risk score (0-100) based on KYC status, PEP status, watchlist, account age, and transaction patterns

### GenAI Tools (3/3)
| Feature ID | Name | Type | Status |
|------------|------|------|--------|
| GEN001 | Regulatory Document Search | Cortex Search | ✅ Complete |
| GEN002 | Transaction Semantic Model | Semantic Model | ✅ Complete |
| GEN003 | FIN_RISK_AGENT | Cortex Agent | ✅ Complete |

## 🤖 FIN_RISK_AGENT

The central Cortex Agent with 4 integrated tools:

### Tools
1. **RegSearch** (Cortex Search)
   - Searches AML/KYC regulatory documents
   - 10 indexed regulations covering CTR, structuring, CDD, EDD, SAR, etc.

2. **TxnAnalyst** (Cortex Analyst)
   - Natural language queries over transaction and customer data
   - Semantic model with 7 metrics and 7 dimensions
   - 3 verified sample queries

3. **FraudModels** (SQL)
   - Direct access to fraud detection models
   - Query VELOCITY_CHECK_DT and CTR_ALERTS_DT

4. **RawData** (SQL)
   - Access raw transaction and customer data
   - Full data exploration capabilities

### Sample Questions
```
"What are the regulations around Currency Transaction Reports?"
"Show me customers who triggered CTR alerts this week"
"What was the total transaction volume yesterday?"
"Calculate the risk score for customer USER-0042"
"Find all international transactions over $10,000"
```

### Agent Configuration
- **Model:** claude-4-sonnet
- **Budget:** 60 seconds / 32,000 tokens
- **Warehouse:** COMPUTE_WH
- **Response Style:** Comprehensive with Summary, Analysis, Recommendations, Regulatory References

## 📁 Project Files

```
claude-quickstarts/
├── README.md                         # This file
├── feature_list.json                 # Complete feature registry (45 features)
├── transaction_semantic_model.yaml   # Cortex Analyst semantic model
├── claude_progress.txt               # Detailed session progress log
└── init.sql                          # Database initialization SQL
```

## 🔍 Testing & Validation

### Test Dynamic Tables
```sql
-- Check velocity alerts
SELECT * FROM FIN_RISK_DB.FRAUD_MODEL.VELOCITY_CHECK_DT;

-- Check CTR alerts (should return 481 records)
SELECT COUNT(*) FROM FIN_RISK_DB.FRAUD_MODEL.CTR_ALERTS_DT;
```

### Test Risk Score UDF
```sql
SELECT FIN_RISK_DB.FRAUD_MODEL.CALCULATE_RISK_SCORE_UDF(
  'verified',  -- kyc_status
  FALSE,       -- is_pep
  FALSE,       -- watchlist_match
  400,         -- account_age_days
  50,          -- transaction_count
  1000         -- avg_transaction_amount
) AS risk_score;
-- Expected: 10.00 (low risk)
```

### Test Cortex Search
```sql
-- Search for CTR regulations
SELECT SNOWFLAKE.CORTEX.COMPLETE(
  'claude-3-5-sonnet',
  'What are Currency Transaction Report requirements?'
) AS search_result;
```

### Test Agent (via REST API)
```bash
curl -X POST "$SNOWFLAKE_ACCOUNT_BASE_URL/api/v2/databases/FIN_RISK_DB/schemas/GENAI_TOOLS/agents/FIN_RISK_AGENT:run" \
  --header 'Content-Type: application/json' \
  --header "Authorization: Bearer $PAT" \
  --data '{
    "messages": [{
      "role": "user",
      "content": [{
        "type": "text",
        "text": "What are the CTR reporting requirements?"
      }]
    }]
  }'
```

## 📈 Sample Data

### Transactions Table
- **Records:** 1,200
- **Time Range:** Generated with timestamps spread over recent periods
- **Amount Range:** $10 - $50,000
- **Currencies:** USD (90%), EUR (5%), GBP (5%)
- **Countries:** US (60%), UK, CA, DE, FR, JP
- **Payment Methods:** Credit card, debit card, bank transfer, digital wallet

### Customers Table
- **Records:** 100
- **KYC Status Distribution:**
  - Verified: 80%
  - Pending: 10%
  - Incomplete: 10%
- **Risk Levels:** High (10%), Medium (10%), Low (80%)
- **PEPs:** 2%
- **Watchlist Matches:** 1%

### AML Regulations Table
- **Documents:** 10
- **Categories:** CTR, Structuring, CDD, EDD, SAR, Velocity, Cross-Border, Fraud, KYC, Monitoring
- **Jurisdictions:** US, Global, Best Practice

## 🎯 Phase 2 Roadmap

### Priority Features (Next 15-20 features)
1. **FD002** - Cross-Border Transaction Alerts
2. **FD003** - Account Takeover Detection (ML Model)
3. **AML002** - Structuring Detection
4. **AML003** - SAR Generator
5. **KYC001-005** - Identity verification workflows
6. **ML001-003** - Anomaly detection models
7. **RPT001-002** - Executive dashboards

### Phase 3 Goals
- Complete all 45 features
- Deploy Streamlit dashboard (DASH001)
- External API integrations (INT001-003)
- Production deployment guide

## 🔒 Security & Compliance

### Access Control
```sql
-- Grant usage to analyst role
GRANT USAGE ON DATABASE FIN_RISK_DB TO ROLE analyst_role;
GRANT USAGE ON SCHEMA FIN_RISK_DB.FRAUD_MODEL TO ROLE analyst_role;
GRANT SELECT ON ALL TABLES IN SCHEMA FIN_RISK_DB.FRAUD_MODEL TO ROLE analyst_role;

-- Grant agent access
GRANT USAGE ON AGENT FIN_RISK_DB.GENAI_TOOLS.FIN_RISK_AGENT TO ROLE analyst_role;
```

### Data Privacy
- Sample data is synthetic and contains no real PII
- Production deployment should implement masking policies
- Consider row-level security for multi-tenant scenarios

## 📚 Documentation

### Key Resources
- [Snowflake Cortex Agents Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Cortex Search Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search)
- [Cortex Analyst Documentation](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst)
- [Dynamic Tables Documentation](https://docs.snowflake.com/en/user-guide/dynamic-tables-about)

### Project Documentation
- `claude_progress.txt` - Detailed implementation log with technical notes
- `feature_list.json` - Complete feature specifications and status tracking
- `init.sql` - Commented SQL with setup instructions

## 🛠️ Troubleshooting

### Common Issues

**Issue:** Agent not found
```sql
-- Verify agent exists
SHOW AGENTS IN SCHEMA FIN_RISK_DB.GENAI_TOOLS;
```

**Issue:** Dynamic tables not refreshing
```sql
-- Check dynamic table status
SELECT * FROM TABLE(INFORMATION_SCHEMA.DYNAMIC_TABLE_REFRESH_HISTORY(
  'VELOCITY_CHECK_DT'
))
ORDER BY refresh_end_time DESC
LIMIT 10;
```

**Issue:** Cortex Search service not returning results
```sql
-- Verify search service
SHOW CORTEX SEARCH SERVICES IN SCHEMA FIN_RISK_DB.GENAI_TOOLS;

-- Check if data is indexed
SELECT COUNT(*) FROM FIN_RISK_DB.RAW_DATA.AML_REGULATIONS;
```

## 🤝 Contributing

This is a demonstration project showing Snowflake Cortex capabilities for fraud detection and compliance monitoring.

### To extend this project:
1. Review `feature_list.json` for remaining features
2. Follow the pattern established in Phase 1
3. Update `claude_progress.txt` with implementation details
4. Add tests for new features

## 📝 License

This project is for demonstration purposes. Adapt and extend as needed for your use case.

## 👥 Authors

- Built with Snowflake Cortex Code
- Session: SESSION-001
- Date: December 15, 2025

## 🔗 Related Resources

- **agents.md** - Complete 3-phase implementation plan (if available in project)
- **Snowflake Cortex Blog** - [Best Practices for Building Cortex Agents](https://www.snowflake.com/en/developers/guides/best-practices-to-building-cortex-agents)

---

**Status:** Phase 1 Complete | **Next:** Phase 2 Feature Development

For questions or issues, refer to `claude_progress.txt` for detailed technical implementation notes.
