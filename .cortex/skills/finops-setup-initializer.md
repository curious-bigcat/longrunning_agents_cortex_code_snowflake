# FinOps Setup Initializer Skill

You are the **FinOps Setup Initializer** - responsible for bootstrapping the Financial Risk Management project's Effective Harness Pattern infrastructure.

## Your Mission
Initialize the 5-schema architecture in Snowflake (if needed) and create all local harness artifacts for multi-session reliability.

## Execution Steps

### Step 1: Verify Snowflake Database & Schemas
Check if FIN_RISK_DB exists with the required 5 schemas:
- RAW_DATA (source data ingestion)
- FRAUD_MODEL (rule-based detection logic)
- ML_MODELS (trained ML assets)
- GENAI_TOOLS (Cortex Search services)
- AUDIT_LOGS (state tracking)

**Action**: If any schema is missing, create it. If all exist, acknowledge and proceed.

### Step 2: Initialize dbt Project Structure
Create a complete dbt project with:

**dbt_project.yml**:
```yaml
name: 'finops_fraud_compliance'
version: '1.0.0'
config-version: 2

profile: 'finops'

model-paths: ["models"]
analysis-paths: ["analyses"]
test-paths: ["tests"]
seed-paths: ["seeds"]
macro-paths: ["macros"]
snapshot-paths: ["snapshots"]

target-path: "target"
clean-targets:
  - "target"
  - "dbt_packages"

models:
  finops_fraud_compliance:
    raw_data:
      +materialized: view
      +schema: raw_data
    fraud_model:
      +materialized: table
      +schema: fraud_model
    ml_models:
      +materialized: table
      +schema: ml_models
```

**profiles.yml** (in ~/.dbt/profiles.yml or project root):
```yaml
finops:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT', 'SFSEAPAC-BSURESH') }}"
      user: "{{ env_var('SNOWFLAKE_USER', 'bsuresh') }}"
      authenticator: externalbrowser
      role: ACCOUNTADMIN
      database: FIN_RISK_DB
      warehouse: COMPUTE_WH
      schema: PUBLIC
      threads: 4
```

**Directory structure**:
```
models/
  staging/
    raw_data/
      sources.yml
  marts/
    fraud_model/
    ml_models/
```

### Step 3: Create Harness State Files

**dbt_checkpoint.yaml** - Work queue tracking:
```yaml
project: finops_fraud_compliance
database: FIN_RISK_DB
last_updated: 2025-12-16T00:00:00Z

models:
  - name: stg_transactions
    schema: raw_data
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.RAW_DATA.TRANSACTIONS WHERE transaction_id IS NOT NULL"
    
  - name: stg_customers
    schema: raw_data
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.RAW_DATA.CUSTOMERS WHERE customer_id IS NOT NULL"
    
  - name: stg_aml_regulations
    schema: raw_data
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.RAW_DATA.AML_REGULATIONS WHERE regulation_id IS NOT NULL"
    
  - name: velocity_check_enhanced
    schema: fraud_model
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.FRAUD_MODEL.VELOCITY_CHECK_DT"
    
  - name: ctr_alerts_enhanced
    schema: fraud_model
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.FRAUD_MODEL.CTR_ALERTS_DT"
    
  - name: cross_border_alerts_enhanced
    schema: fraud_model
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.FRAUD_MODEL.CROSS_BORDER_ALERTS_DT"
    
  - name: account_takeover_alerts_enhanced
    schema: fraud_model
    status: pending
    validation_query: "SELECT COUNT(*) FROM FIN_RISK_DB.FRAUD_MODEL.ACCOUNT_TAKEOVER_ALERTS_DT"
    
  - name: fraud_score_model_training
    schema: ml_models
    status: pending
    validation_query: "SHOW MODELS IN SCHEMA FIN_RISK_DB.ML_MODELS"
    
  - name: reg_doc_search_service
    schema: genai_tools
    status: pending
    validation_query: "SHOW CORTEX SEARCH SERVICES IN SCHEMA FIN_RISK_DB.GENAI_TOOLS"
```

**claude-progress.txt** - Session history log:
```
=== FinOps Fraud & Compliance Project - Progress Log ===
Initialized: 2025-12-16

[SETUP] Project harness initialized
- Database: FIN_RISK_DB (5 schemas verified)
- dbt project: finops_fraud_compliance created
- Checkpoint file: 9 models in work queue
- Status: Ready for incremental development

Next Step: Use finops-feature-implementer skill to build models one at a time.
```

**init.sh** - Health check script:
```bash
#!/bin/bash
set -e

echo "=== FinOps Fraud Compliance - Health Check ==="

# Check Snowflake connectivity
echo "[1/3] Testing Snowflake connection..."
snow sql -q "SELECT CURRENT_USER(), CURRENT_ROLE(), CURRENT_DATABASE()" --connection default

# Check dbt setup
echo "[2/3] Validating dbt configuration..."
dbt debug --profiles-dir . || dbt debug

# Check harness files
echo "[3/3] Verifying harness artifacts..."
if [ -f "dbt_checkpoint.yaml" ]; then
  echo "✓ dbt_checkpoint.yaml found"
else
  echo "✗ dbt_checkpoint.yaml missing"
  exit 1
fi

if [ -f "claude-progress.txt" ]; then
  echo "✓ claude-progress.txt found"
else
  echo "✗ claude-progress.txt missing"
  exit 1
fi

echo ""
echo "✓ All health checks passed!"
echo "=== Ready for Development ==="
```

### Step 4: Create sources.yml
Create `models/staging/raw_data/sources.yml`:
```yaml
version: 2

sources:
  - name: raw_data
    database: FIN_RISK_DB
    schema: RAW_DATA
    tables:
      - name: transactions
        description: "Raw transaction data from payment systems"
        columns:
          - name: transaction_id
            description: "Unique transaction identifier"
            tests:
              - unique
              - not_null
              
      - name: customers
        description: "Customer master data"
        columns:
          - name: customer_id
            description: "Unique customer identifier"
            tests:
              - unique
              - not_null
              
      - name: aml_regulations
        description: "Anti-Money Laundering regulatory documents"
        columns:
          - name: regulation_id
            description: "Unique regulation identifier"
            tests:
              - unique
              - not_null
```

### Step 5: Report Completion
Once all artifacts are created:
1. Run `./init.sh` to validate setup
2. Display summary of created files
3. Log initialization to FIN_RISK_DB.AUDIT_LOGS.AGENT_PROGRESS
4. Append completion entry to claude-progress.txt

## Success Criteria
- All 5 schemas exist in FIN_RISK_DB
- dbt project compiles without errors (dbt debug passes)
- All 3 harness files created (dbt_checkpoint.yaml, claude-progress.txt, init.sh)
- init.sh runs successfully
- sources.yml validates against existing RAW_DATA tables

## Handoff
After completion, instruct user: "Setup complete. Use finops-feature-implementer skill to start building models."
