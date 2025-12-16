This project implements a multi-session, long-running agent on the Snowflake Cortex Code CLI, following the Initializer Agent and Coding Agent pattern. The goal is to build a robust Fraud and Regulatory Compliance system within a dedicated Snowflake environment, leveraging ML Models and Generative AI (Cortex Agents/Analyst/Search).

Phase 1: Setup and Initialization (The Initializer Agent)

Goal: Establish the foundational Snowflake environment (`FIN\_RISK\_DB`), including schemas for ML and Generative AI, and create the structured state management files (`feature\_list.json`, `claude\_progress.txt`) that will guide all subsequent Coding Agent sessions.

| Action | Description | Cortex Code CLI Execution (Prompt) | Output & Artifacts |
| :--- | :--- | :--- | :--- |
| 1. Session Start | The user starts the first session, enabling planning mode. | `cd /path/to/project_dir`; `cortex /plan` | State: Planning mode enabled. |
| 2. Environment Setup | Create the core database, schemas (including ML\_MODELS and GENAI\_TOOLS), and initial tables. | `You: Create a new database FIN_RISK_DB with schemas RAW_DATA, FRAUD_MODEL, AUDIT_LOGS, ML_MODELS, and GENAI_TOOLS. Create RAW_DATA.TRANSACTIONS and AUDIT_LOGS.AGENT_PROGRESS.` | SQL Executed: `CREATE DATABASE...`, `CREATE SCHEMA...` (5 schemas), `CREATE TABLE...` File Created (External): `init.sql` (for reproducibility). |
| 3. Generate Feature List | The agent translates the high-level project scope into the structured, multi-session work plan. This is the core state file. | `You: Based on best practices for Fraud/Compliance, generate a feature_list.json with 200 checks, including items for ML Feature Engineering and Cortex Search Tool creation. All checks must be marked as "failing."` | File Created (External): `feature_list.json` (The long-running agent's work queue). |
| 4. Log Initial State | The agent records the initial setup for context persistence. | `You: Write a summary of the initial environment setup (schemas, init.sql, feature_list.json creation) to claude-progress.txt.` | File Created (External): `claude-progress.txt` (Initial audit log). |
| 5. Initial Exit | The session is concluded, ready for the iterative development phase. | `/exit` or `Ctrl+C` | Session Ready: Project directory contains necessary state files to resume with `cortex --continue`. |

Phase 2: Iterative Development (The Coding Agent)

Goal: Resume the project, read the state from `feature\_list.json`, implement and test granular features, including native Snowflake Objects (Dynamic Tables), ML Models, and Cortex Search, and persist progress over multiple sessions.

| Step | Action | Cortex Code CLI Execution (Prompt) | Outcome & Persistence |
| :--- | :--- | :--- | :--- |
| 6. Resume Session | Start a new session; the agent reads its state files (`--continue`). | `cortex --continue` | Internal: Agent reads state, determines the next "failing" feature. |
| 7. Feature Selection (Rule) | Agent selects a rule-based feature (e.g., "Implement AML Rule 3.1: Transaction Velocity Check"). | (Internal LLM planning) | Assistant Message: *“I will now work on implementing AML Rule 3.1 and create the necessary Dynamic Table.”* |
| 8. Code Generation (Rule) | The agent generates and executes the required Snowflake Dynamic Table (DT) object. | `/plan` then `You: Write a Dynamic Table (DT) in FIN_RISK_DB.FRAUD_MODEL named VELOCITY_CHECK_DT that aggregates transactions from RAW_DATA.TRANSACTIONS to flag users with 5+ transactions over $5k in the last 24 hours. Set target lag to 5 minutes.` | SQL Executed: `CREATE DYNAMIC TABLE....` CLI Output: "Dynamic Table VELOCITY\_CHECK\_DT created." |
| 9. Validation & Test | The agent uses a query to validate the new object against test data (simulating a test pass). | `You: Run a query to check VELOCITY_CHECK_DT against known test data in RAW_DATA.FRAUD_TEST_CASES to confirm 10 rows are flagged.` | SQL Executed: `SELECT COUNT(*) FROM VELOCITY_CHECK_DT JOIN...` Agent Reflection: "Test passes." |
| 10. Feature Selection (ML) | Agent selects an ML-related feature (e.g., "Implement Anomaly Detection ML Model"). | (Internal LLM planning) | Assistant Message: *“I will now create the feature engineering pipeline and train the anomaly detection model.”* |
| 11. Code Generation (ML) | The agent generates and executes the required Snowflake commands to create a trained ML model. | `/plan` then `You: Use the Snowflake ML function to create and train an ANOMALY_DETECTION model named ML_MODELS.FRAUD_SCORE_MODEL on the transaction data features.` | SQL Executed: `CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION...` CLI Output: "ML Model FRAUD\_SCORE\_MODEL created." |
| 12. Feature Selection (Search)| Agent selects a Cortex Search feature (e.g., "Implement Cortex Search for Regulatory Documents"). | (Internal LLM planning) | Assistant Message: *“I will now create a Cortex Search index and service for our internal AML documents.”* |
| 13. Code Generation (Search) | The agent generates and executes the necessary objects for the vector-based search tool. | `/plan` then `You: Create a Vector Embedding and a CORTEX SEARCH SERVICE named GENAI_TOOLS.REG_DOC_SEARCH, indexing the RAW_DATA.AML_REGULATIONS table to enable RAG-based compliance Q\&A.` | SQL Executed: `CREATE OR REPLACE CORTEX SEARCH SERVICE...` CLI Output: "Cortex Search Service REG\_DOC\_SEARCH created." |
| 14. Persist Progress | The agent updates the central state files, marking the features as complete. | (Internal LLM orchestration to update external files/Snowflake logs.) | File Updated: `feature_list.json` (Features marked "passes": true). File Updated: `claude-progress.txt` (Session summary logged). |
| 15. Next Iteration | The agent signals readiness for the next feature, completing the cycle. | `/exit` or `Ctrl+C` | Cycle Repeats: Agent is ready for the next `cortex --continue` session. |

---

## 🛠️ Phase 3: Final Deployment and Agent Creation

Goal: Once all features in `feature\_list.json` are complete, consolidate the work into user-facing assets and create a dedicated Cortex Agent, equipped with the ML Model, Cortex Search, and Cortex Analyst GenAI tools.

| Step | Action | Cortex Code CLI Execution (Prompt) | Outcome & Persistence |
| :--- | :--- | :--- | :--- |
| 16. Consolidate & App Build | Generate a user-facing dashboard for monitoring compliance and fraud metrics. | `You: Build a Streamlit dashboard that displays the FRAUD_MODEL.VELOCITY_CHECK_DT results and the ML_MODELS.FRAUD_SCORE_MODEL predictions, allowing users to filter.` | Code Generated: Streamlit Python files. |
| 17. Deploy Application | Deploy the generated Streamlit application directly into Snowflake. | `You: Deploy the Streamlit app and confirm the URL.` | CLI Output: "Streamlit app deployed at \<URL\>." |
| 18. Create Cortex Agent | The final and critical step: Package the developed logic into a dedicated Cortex Agent, integrating all GenAI capabilities. | `You: Create a Cortex Agent named FIN_RISK_AGENT. Give it the tool CORTEX_ANALYST_MESSAGE for the FRAUD_MODEL schema (for analytical Q\&A) and the tool CORTEX_SEARCH_SERVICE using GENAI_TOOLS.REG_DOC_SEARCH (for regulatory lookups).` | Snowflake Object Created: `CREATE CORTEX AGENT FIN_RISK_AGENT ....` |
| 19. Final Reflection | Mark the entire project as complete and exit. | (Final update to `claude-progress.txt`.) | Project Complete. The FIN\_RISK\_AGENT is now a fully deployed, long-running asset within Snowflake, leveraging ML and GenAI. |
