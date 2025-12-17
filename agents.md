` - AI-Driven Retail 360 & Predictive Churn Platform

## 1. Project Context

* **Domain:** Retail Analytics & Customer Experience.
* **Goal:** Build an end-to-end pipeline from raw data to a conversational **Cortex Agent**.
* **Stakeholders:** Business Executives (Consumption), Data Engineers (Pipeline).

## 2. Tech Stack & Requirements

* **Data Platform:** Snowflake (Standard Edition or higher).
* **Transformation:** **dbt Core/Cloud** for SQL; **Snowpark Python** for ML.
* **Machine Learning:** **Snowpark ML** (Modeling & Registry).
* **AI Services:** * **Cortex Analyst:** Structured Text-to-SQL (via Semantic YAML).
* **Cortex Search:** Unstructured RAG for product manuals.
* **Cortex Agents:** Orchestration layer for multi-tool queries.


* **Orchestration:** **Cortex Code CLI** for development and deployment.

---

## 3. Long-Running Agent Pattern

To ensure consistent progress across multiple context windows, this project follows a two-agent harness.

### **A. Initializer Agent (Session 1)**

The first session sets up the durable environment for all future work.

* **Requirement:** Create a `feature_list.json` with detailed, atomic test cases (e.g., "Silver layer handles null emails", "Snowpark ML registers in Registry").
* **Artifacts:** * `init.sh`: Script to set up the Snowflake/dbt environment.
* `claude-progress.txt`: Persistent log of session-to-session progress.
* **Initial Git Commit:** Baseline for all subsequent transformations.



### **B. Coding Agent (Sessions 2+)**

Subsequent sessions make incremental progress and leave clear handoff artifacts.

* **Session Start:** Read `claude-progress.txt`, `feature_list.json`, and the last 20 `git log` entries to get up to speed.
* **Focus:** Work on exactly **one feature** at a time to prevent context overflow.
* **Session End:** Verify the feature with a test, update `feature_list.json` status to `passes: true`, and write a detailed git commit.

---

## 4. Project Structure & Conventions

```text
/
├── dbt_project/              # Core dbt project
│   ├── models/
│   │   ├── bronze/           # Raw source references
│   │   ├── silver/           # Enriched SQL (using CORTEX functions)
│   │   └── gold/             # Final consumption tables & Python ML models
│   └── semantic_models/      # dbt Semantic Layer definitions
├── .cortex/
│   └── skills/               # Custom CLI agent skills
├── feature_list.json         # REQUIRED: Long-running task list
├── claude-progress.txt       # REQUIRED: Session handoff log
└── init.sh                   # REQUIRED: Environment setup script

```

### **Coding Rules for AI Agents:**

* **SQL:** Use `SNOWFLAKE.CORTEX.AI_SENTIMENT` for text enrichment in Silver models.
* **Python:** Always use `snowflake.snowpark.functions` (aliased as `F`).
* **ML:** Log all models to the **Snowflake Model Registry** using `snowflake.ml.modeling`.
* **Naming:** Measures in Semantic YAML must use `camelCase`.

---

## 5. Phase-Specific Requirements

### **Phase I: Ingestion (dbt + Sentinel)**

* **Requirement:** Use Snowflake Data Classification to tag PII.
* **Constraint:** All raw tables must include a `_LOAD_TIMESTAMP`.

### **Phase II: Intelligence (Snowpark ML)**

* **Requirement:** Model must output `is_churn` (Bool) and `churn_probability` (Float).
* **Constraint:** Must be a dbt Python model materialized as a table.

### **Phase III: Conversational Interface (Cortex AI)**

* **Cortex Search:** Create a service on `@raw_landing/docs/` for manuals.
* **Cortex Analyst:** Semantic YAML must include a **Verified Query Repository (VQR)**.

---

## 6. Deployment & Monitoring

* **Initialize Pipeline:** `python autonomous_agent_demo.py --project-dir ./retail_churn`.
* **Continue Session:** `cortex --continue` (Agent picks up from the last entry in `claude-progress.txt`).
* **Validate:** `dbt build --select tag:retail_churn`.

---

## 7. Definition of Done (DoD)

1. [ ] **Lineage:** Complete lineage from S3 to `PREDICT_CHURN` is visible in Snowsight.
2. [ ] **Automation:** All features in `feature_list.json` are marked as `passes: true`.
3. [ ] **Accuracy:** Cortex Analyst answers complex churn queries with >90% accuracy.

