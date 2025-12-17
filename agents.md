AI-Driven Retail 360 & Predictive Churn Platform
1. Project Context
Domain: Retail Analytics & Customer Experience.

Goal: Build an end-to-end pipeline from raw data to a conversational Cortex Agent.

Stakeholders: Business Executives (Consumption), Data Engineers (Pipeline).

2. Tech Stack & Requirements
Data Platform: Snowflake (Standard Edition or higher).

Transformation: dbt Projects on Snowflake (Native Objects).

Machine Learning: Snowpark ML (Modeling & Registry).

AI Services: Cortex Analyst, Cortex Search, and Cortex Agents.

Orchestration: Cortex Code CLI + Snowflake CLI (snow dbt deploy).

3. Long-Running Agent Pattern
This project follows a discrete session strategy to bridge context gaps across hours or days.

A. Initializer Agent (Session 1)
The first session builds the "harness" for the lifecycle.

Requirement: Create feature_list.json with 200+ atomic test cases (e.g., "dbt Project Object created", "Snowpark ML versioned in Registry").

Artifacts: init.sh (env setup), claude-progress.txt (handoff log), and Initial Git Commit.

B. Coding Agent (Sessions 2+)
Session Start: Read claude-progress.txt, feature_list.json, and git log.

One-Feature Rule: Implement exactly one feature, verify it, update JSON to passes: true, and commit.

4. dbt Project Object Deployment Strategy
Unlike traditional dbt Core, we will deploy dbt as a Native Snowflake Object.

Project Requirements:
profiles.yml: Must define the database, role, schema, and type.

Schema Pre-requisite: The target schema defined in profiles.yml must exist before the project object is created.

Deployment Commands:
Agents should prioritize the Snowflake CLI for deployment:

Initial Deploy: snow dbt deploy retail_churn_project --source ./dbt_project.

Update/New Version: snow dbt deploy retail_churn_project --force (Creates an incremental VERSION$n object).

Scheduling: Use SQL to create a task to run the dbt project object on a schedule.

5. Project Structure & Conventions
Plaintext

/
├── dbt_project/              # Core dbt project
│   ├── dbt_project.yml       # Specifies connection profile
│   ├── profiles.yml          # Connection definitions for Snowflake
│   ├── models/ {bronze, silver, gold}
│   └── semantic_models/      # YAML for Cortex Analyst
├── feature_list.json         # Master test checklist
├── claude-progress.txt       # Session-to-session progress log
└── init.sh                   # Creates DB/Schemas and Git stages
6. Phase-Specific Requirements
Phase I: Ingestion & dbt Scaffolding
Requirement: Identify PII and ensure all raw tables have _LOAD_TIMESTAMP.

Deployment: Create the DBT PROJECT object in the BRONZE schema using snow dbt deploy.

Phase II: Intelligence (Snowpark ML)
Requirement: Train model to output is_churn and churn_probability.

Constraint: All ML logic must be encapsulated in a dbt Python model within the dbt project object.

Phase III: Conversational Interface (Cortex AI)
Cortex Search: Create service on @raw_landing/docs/ focusing on CONTENT.

Cortex Analyst: Map the dbt project's Gold layer into a Semantic YAML with a VQR.

7. Definition of Done (DoD)
[ ] dbt Object: SHOW DBT PROJECTS confirms the object exists and is versioned.

[ ] Lineage: Complete flow from S3 to PREDICT_CHURN is visible in Snowsight.

[ ] Automation: All feature_list.json items are marked passes: true.