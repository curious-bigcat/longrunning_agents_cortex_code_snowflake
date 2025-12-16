Long-Running Fraud & Compliance Agent (Snowflake Cortex AI)

## 1. 🎯 Project Overview

This project demonstrates a production-ready approach for building complex, multi-session applications on Snowflake using the **Anthropic Long-Running Agent Pattern**.

The core objective is to create a robust Financial Risk Management system (Fraud, AML, KYC) that seamlessly integrates:
* **Native Snowflake Objects:** Dynamic Tables (DTs), Stored Procedures (SPs).
* **Machine Learning:** Snowflake ML for Anomaly Detection.
* **Generative AI:** Cortex Search for RAG (Retrieval-Augmented Generation) and Cortex Analyst for natural language queries.
* **Operationalization:** A final **Cortex Agent** deployment.

### 1.1. Core Pattern: Two-Agent System
The persistence and progress of the project are managed by two specialized agents:
| Agent | Role | Execution Command | Key Artifacts |
| :--- | :--- | :--- | :--- |
| **Initializer Agent** | **Setup and Planning:** Creates the initial environment, schemas, and the complete work queue. | `cortex /plan` (Initial Run) | `feature_list.json`, `claude_progress.txt`, `init.sql` |
| **Coding Agent** | **Iterative Development:** Reads state, implements one feature (Code/Test/Persist), and updates state. | `cortex --continue` (Subsequent Runs) | Snowflake Objects (DTs, UDFs, SPs, ML Models, Search Services) |

## 2. ⚙️ Prerequisites

Developers must have access to the following:

* **Snowflake Account:** With a role that has sufficient privileges to create databases, schemas, tables, ML Models, and Cortex Agents/Services.
* **Snowflake Cortex Code CLI:** Installed and configured locally.
* **Project Directory:** A local directory containing the initial state files (`feature_list.json`, `claude_progress.txt`, `init.sql`).
* **Cortex Access:** Required access and permissions for **Cortex Analyst**, **Cortex Search**, and **Snowflake ML Functions**.

## 3. 💾 Project Architecture and Schema

The agent sets up a dedicated database (`FIN_RISK_DB`) with five layered schemas to separate concerns:

| Schema Name | Purpose | Key Objects Deployed |
| :--- | :--- | :--- |
| **`RAW_DATA`** | Ingestion and Source Data | `TRANSACTIONS`, `AML_REGULATIONS` (for RAG source) |
| **`FRAUD_MODEL`** | Rule-Based Logic & Features | Dynamic Tables (`VELOCITY_CHECK_DT`), Stored Procedures, UDFs |
| **`ML_MODELS`** | Machine Learning Artifacts | `FRAUD_SCORE_MODEL` (Anomaly Detection Model) |
| **`GENAI_TOOLS`** | Generative AI Services | `REG_DOC_SEARCH` (Cortex Search Service) |
| **`AUDIT_LOGS`** | Agent State & Observability | `AGENT_PROGRESS`, Agent Status Logs |

## 4. 🚀 Execution Plan (Developer Workflow)

### Phase 1: Initial Setup (Run Once)

The purpose of this phase is to establish the persistent environment and the work queue.

| Action | Command / Goal | Notes |
| :--- | :--- | :--- |
| **1. Start Session** | `cd /path/to/project_dir`; `cortex /plan` | Starts the session in planning mode for the Initializer Agent. |
| **2. Environment Creation** | Execute the `CREATE DATABASE...` commands for all 5 schemas. | SQL commands are typically contained in the auto-generated `init.sql` file. |
| **3. Feature List Generation** | Agent generates `feature_list.json` (200 items, all initially marked `"failing": false`). | **CRITICAL:** This file is the agent's memory/work queue. |
| **4. Initial Exit** | `/exit` or `Ctrl+C` | Saves the environment state and prepared files. |

### Phase 2: Iterative Development (Run N Times)

This is the continuous development loop. Each session focuses on implementing a single feature and persisting the result.

| Step | Focus Area | Example Implementation | Persistence / State Change |
| :--- | :--- | :--- | :--- |
| **A. Resume & Plan** | `cortex --continue` | Agent reads `claude_progress.txt` and selects next failing feature (e.g., Velocity Check). | Agent internally updates its plan. |
| **B. Rule Implementation**| **Dynamic Table** | Create `VELOCITY_CHECK_DT` in `FRAUD_MODEL` to flag high-risk transactions. | DT object created in Snowflake. |
| **C. ML Implementation** | **Snowflake ML** | Create/Train `ML_MODELS.FRAUD_SCORE_MODEL` (Anomaly Detection). | ML Model registered in Snowflake. |
| **D. GenAI Implementation**| **Cortex Search** | Create `GENAI_TOOLS.REG_DOC_SEARCH` service over regulatory documents. | Cortex Search Service object created. |
| **E. Validation & Persist**| `You: Run a query to check...` | Execute validation queries against new objects. | `feature_list.json` entry for that task is updated to `"passes": true`. |

### Phase 3: Final Deployment and Operationalization (Run Once)

Once `feature_list.json` is empty (all features `"passes": true`), the agent finalizes the project.

| Step | Action | Outcome |
| :--- | :--- | :--- |
| **1. Dashboard Build** | `You: Build a Streamlit dashboard...` | Generates Streamlit Python files combining DT results and ML scores. |
| **2. App Deployment** | `You: Deploy the Streamlit app...` | Streamlit app deployed as a secure front-end in Snowflake. |
| **3. Final Agent Creation** | `You: Create a Cortex Agent named **FIN_RISK_AGENT**...` | **Final Production Asset:** Creates the agent, giving it the **Cortex Analyst Tool** (`FRAUD_MODEL` schema access) and the **Cortex Search Tool** (`REG_DOC_SEARCH` access). |

## 5. ⚠️ State Management and Troubleshooting

* **State File:** The single source of truth is **`feature_list.json`**. If the agent fails, developers should review the last state of this file and `claude_progress.txt` to identify the incomplete task.
* **Debugging:** Use the `claude_progress.txt` file to audit the agent's previous actions and generated SQL/code.
* **Failure Recovery:** If a session fails, the subsequent `cortex --continue` session will read the failed state and attempt to re-plan the incomplete task. Manual intervention (fixing the `feature_list.json` or running corrective SQL) should only be done if the agent enters an unrecoverable loop.
* **Tool Access:** Ensure the role running the Cortex Code CLI has `USAGE` grants on the schemas and the ability to create the necessary ML/GenAI objects.

Would you like a brief explanation of how the Cortex Analyst and Cortex Search tools function within the final agent?