AI-Driven Retail 360 & Predictive Churn Platform
1. Project Context
Domain: Retail Analytics & Customer Experience.

Goal: Build an end-to-end pipeline from raw data to a conversational Cortex Agent.

Stakeholders: Business Executives (Consumption), Data Engineers (Pipeline).

2. Tech Stack & Requirements
Data Platform: Snowflake (Standard Edition or higher).

Transformation: Snowflake SQL & Snowpark (Stored Procedures/Tasks).

Machine Learning: Snowpark ML (Modeling & Registry).

AI Services: Cortex Analyst, Cortex Search, and Cortex Agents.

Orchestration: Snowflake CLI & Snowflake Tasks.

3. Long-Running Agent Pattern
This project follows a discrete session strategy to bridge context gaps across hours or days.

A. Initializer Agent (Session 1)
Builds the "harness" for the lifecycle.

Requirement: Create feature_list.json with 200+ atomic test cases (e.g., "Snowpark ML versioned in Registry", "Cortex Search Service active").

Artifacts: init.sh (env setup), claude-progress.txt (handoff log), and Initial Git Commit.

B. Coding Agent (Sessions 2+)
Session Start: Read claude-progress.txt, feature_list.json, and git log.

One-Feature Rule: Implement exactly one feature (e.g., one stored procedure or view), verify it, update JSON to passes: true, and commit.

4. Snowflake Native Deployment Strategy
Instead of external transformation tools, we will leverage Snowflake Native Objects (Tasks, Streams, and Procedures) managed via the Snowflake CLI.

Logic Encapsulation: All transformations are stored as SQL Views or Snowpark Stored Procedures.

Deployment Commands:

Infrastructure: snow sql -f setup.sql (Creates DBs, Schemas, and Stages).

Code Upload: snow stage copy ./src @code_stage (Syncs Python logic to Snowflake).

Scheduling: Use Snowflake Tasks to orchestrate the pipeline from Bronze to Gold.

5. Project Structure & Conventions
Plaintext

/
├── src/
│   ├── transformations/      # SQL/Python files for Bronze, Silver, Gold
│   ├── ml_pipelines/        # Snowpark ML training & scoring scripts
│   └── semantic_models/      # YAML for Cortex Analyst
├── feature_list.json         # Master test checklist
├── claude-progress.txt       # Session-to-session progress log
├── init.sh                   # Creates 1/Schemas and Git stages
└── setup.sql                 # Core DDL for Snowflake environment
6. Phase-Specific Requirements
Phase I: Ingestion & Pipeline Scaffolding
Requirement: Identify PII and ensure all raw tables have _LOAD_TIMESTAMP.

Deployment: Create Snowflake Streams on raw tables to capture CDC (Change Data Capture) and trigger Tasks for transformation.

Phase II: Intelligence (Snowpark ML)
Requirement: Train model to output is_churn and churn_probability.

Constraint: Use Snowpark ML Registry to version the model. Scoring must be implemented as a Snowflake User-Defined Function (UDF) or within a Task.

Phase III: Conversational Interface (Cortex AI)
Cortex Search: Create service on @raw_landing/docs/ focusing on content retrieval for RAG.

Cortex Analyst: Map the Snowflake Gold layer (Aggregated Customer 360 views) into a Semantic YAML file to enable natural language querying.

7. Definition of Done (DoD)
[ ] Pipeline: SHOW TASKS confirms the orchestration is active and succeeding.

[ ] ML Registry: SHOW MODELS confirms the churn model is registere1d and callable.

[ ] Lineage: Complete flow from S3 to PREDICT_CHURN table is visible in Snowsight.

[ ] Automation: All feature_list.json items are marked passes: true.

Finally write a readme.md file how this entire project is to be used and put in actio