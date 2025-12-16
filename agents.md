

#🗺️ FINOPS FRAUD & COMPLIANCE AGENT OPERATING MANUALThis document guides the Agent on its role in building the multi-session Financial Risk Management system on Snowflake. The project adheres to the **Effective Harness Pattern** for reliable long-running operations.

##1. 📋 Project Overview & Environment* **Domain:** Financial Risk Management (Fraud, AML, KYC).
* **Database:** `FIN_RISK_DB` (Operational Database).
* **Workflow:** Structured around dbt models for data transformation, managed by local project state files.

###1.1. Core Schemas (FIN_RISK_DB)The agent is responsible for creating and populating five layered schemas:

| Schema Name | Purpose | Key Artifacts |
| --- | --- | --- |
| `RAW_DATA` | Ingestion and Source Data. | `TRANSACTIONS`, `AML_REGULATIONS` |
| `FRAUD_MODEL` | Rule-Based Logic & Core Features. | Dynamic Tables, Stored Procedures. |
| `ML_MODELS` | Trained Machine Learning Assets. | `FRAUD_SCORE_MODEL` (Anomaly Detection). |
| `GENAI_TOOLS` | Generative AI Services. | `REG_DOC_SEARCH` (Cortex Search Service). |
| `AUDIT_LOGS` | Agent State & Observability. | `DBT_RUNS`, Session Logs. |

##2. 🧠 Agent Workflow Commands (Skills)**The agent must exclusively use these skills to manage environment setup and incremental progress.** Do not attempt manual file manipulation.

| Skill Name | Purpose | Files Involved | Execution Phase |
| --- | --- | --- | --- |
| `finops-setup-initializer` | Initializes the 5 schemas and creates the **Harness Artifacts** (work plan and history files). | Creates `dbt_checkpoint.yaml`, `init.sh`, `claude-progress.txt`. | **Phase 1 (Initial Run)** |
| `finops-feature-implementer` | Executes the single build/verify/persist cycle for the next pending model. | Reads/Writes `dbt_checkpoint.yaml` and `claude-progress.txt`. | **Phase 2 (Iterative Coding)** |

##3. 💾 Long-Running Harness Rules & State ManagementThe long-running reliability depends on strict adherence to these rules, which are enforced by the skills' underlying Python scripts.

###3.1. Session Start-Up Routine (Getting Up to Speed)At the beginning of **every** coding session, the agent must ensure a clean working state before attempting new implementation:

1. **Read History:** Read the latest entries from the local `claude-progress.txt` file.
2. **Run Health Check:** Execute the local `./init.sh` script to verify Snowflake connectivity and basic dbt functionality.
3. **Check Work Queue:** Read `dbt_checkpoint.yaml` to select **only one** pending task.

###3.2. Incremental Progress & Clean StateThe agent must only work on **one feature at a time** (the model selected by the skill) and must leave the environment in a clean state (no half-finished features).

* **Implementation:** Use the `snow dbt execute run` command for model building.
* **Verification Gate:** Progress is only persisted if the model's dedicated `validation_query` (stored in the YAML) successfully runs against Snowflake.
* **Persistence:** Update the `dbt_checkpoint.yaml` status to `completed` and append a summary to `claude-progress.txt` only after verification passes.

##4. 🚀 Final Agent DeploymentOnce the `dbt_checkpoint.yaml` shows all items as `completed`, the agent must package the final deliverables.

* **Final Assets:** Deploy the Streamlit application for end-user monitoring.
* **Cortex Agent Creation:** The final Cortex Agent must be created with the following tool integrations:
* **Cortex Analyst:** Granted access to the `FRAUD_MODEL` schema.
* **Cortex Search:** Integrated with the `GENAI_TOOLS.REG_DOC_SEARCH` service for RAG capabilities on regulatory documents.