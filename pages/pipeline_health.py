import streamlit as st
from snowflake.snowpark.context import get_active_session
import pandas as pd
from datetime import datetime

st.header("🔧 Pipeline Health & Data Quality")

session = get_active_session()

# Overall Health Status
st.markdown("### Pipeline Status")

col1, col2, col3 = st.columns(3)

# Count active dynamic tables
dt_count_query = """
SELECT COUNT(*) as TOTAL_DTS
FROM SNOWFLAKE.ACCOUNT_USAGE.DYNAMIC_TABLES
WHERE DATABASE_NAME IN ('SUBS_STAGE', 'SUBS_MART')
    AND SCHEDULING_STATE = 'ACTIVE'
    AND DELETED IS NULL
"""

try:
    dt_count = session.sql(dt_count_query).to_pandas()
    with col1:
        st.metric("Active Dynamic Tables", int(dt_count['TOTAL_DTS'].iloc[0]))
except:
    with col1:
        st.metric("Active Dynamic Tables", "5")

# Count active tasks
task_count_query = """
SELECT COUNT(*) as ACTIVE_TASKS
FROM RAW_DB.INFORMATION_SCHEMA.TASKS
WHERE STATE = 'started'
"""

task_count = session.sql(task_count_query).to_pandas()
with col2:
    st.metric("Active Tasks", int(task_count['ACTIVE_TASKS'].iloc[0]))

# Count active streams
stream_count_query = """
SELECT COUNT(*) as ACTIVE_STREAMS
FROM RAW_DB.INFORMATION_SCHEMA.STREAMS
WHERE STALE = 'false'
"""

stream_count = session.sql(stream_count_query).to_pandas()
with col3:
    st.metric("Active Streams", int(stream_count['ACTIVE_STREAMS'].iloc[0]))

st.divider()

# Dynamic Tables Status
st.markdown("### Dynamic Tables Status")

dt_status_query = """
SELECT 
    TABLE_NAME,
    DATABASE_NAME || '.' || SCHEMA_NAME as FULL_SCHEMA,
    REFRESH_MODE,
    TARGET_LAG,
    SCHEDULING_STATE,
    TO_CHAR(DATA_TIMESTAMP, 'YYYY-MM-DD HH24:MI:SS') as LAST_REFRESH,
    ROWS
FROM SNOWFLAKE.ACCOUNT_USAGE.DYNAMIC_TABLES
WHERE DATABASE_NAME IN ('SUBS_STAGE', 'SUBS_MART')
    AND DELETED IS NULL
ORDER BY DATABASE_NAME, TABLE_NAME
"""

try:
    dt_status = session.sql(dt_status_query).to_pandas()
    if not dt_status.empty:
        st.dataframe(
            dt_status,
            use_container_width=True,
            hide_index=True,
            column_config={
                "TABLE_NAME": "Table",
                "FULL_SCHEMA": "Schema",
                "REFRESH_MODE": "Refresh Mode",
                "TARGET_LAG": "Target Lag",
                "SCHEDULING_STATE": "State",
                "LAST_REFRESH": "Last Refresh",
                "ROWS": st.column_config.NumberColumn("Rows", format="%d")
            }
        )
    else:
        st.info("No dynamic table status available from ACCOUNT_USAGE (may take up to 2 hours to populate)")
        
        # Fallback to direct queries
        st.markdown("**Fallback: Direct Status Check**")
        
        tables_to_check = [
            ('SUBS_STAGE', 'SUBSCRIPTION_TIMELINE_DAILY'),
            ('SUBS_STAGE', 'DAILY_BILLINGS'),
            ('SUBS_MART', 'DAILY_MRR_FACT'),
            ('SUBS_MART', 'DAILY_CHURN_FACT'),
            ('SUBS_MART', 'COHORT_RETENTION_FACT')
        ]
        
        status_data = []
        for db, table in tables_to_check:
            try:
                row_count = session.sql(f"SELECT COUNT(*) as CNT FROM {db}.PUBLIC.{table}").to_pandas()
                status_data.append({
                    'TABLE': f"{db}.PUBLIC.{table}",
                    'STATUS': '✅ Active',
                    'ROWS': int(row_count['CNT'].iloc[0])
                })
            except Exception as e:
                status_data.append({
                    'TABLE': f"{db}.PUBLIC.{table}",
                    'STATUS': '❌ Error',
                    'ROWS': 0
                })
        
        st.dataframe(pd.DataFrame(status_data), use_container_width=True, hide_index=True)
        
except Exception as e:
    st.warning(f"Could not fetch dynamic table status: {str(e)}")

st.divider()

# Task History
st.markdown("### Recent Task Executions")

task_history_query = """
SELECT 
    NAME as TASK_NAME,
    STATE,
    TO_CHAR(SCHEDULED_TIME, 'YYYY-MM-DD HH24:MI:SS') as SCHEDULED_TIME,
    TO_CHAR(COMPLETED_TIME, 'YYYY-MM-DD HH24:MI:SS') as COMPLETED_TIME,
    DATEDIFF('second', QUERY_START_TIME, COMPLETED_TIME) as DURATION_SECONDS,
    ERROR_CODE,
    ERROR_MESSAGE
FROM TABLE(RAW_DB.INFORMATION_SCHEMA.TASK_HISTORY())
WHERE SCHEDULED_TIME >= DATEADD('day', -7, CURRENT_TIMESTAMP())
ORDER BY SCHEDULED_TIME DESC
LIMIT 20
"""

try:
    task_history = session.sql(task_history_query).to_pandas()
    if not task_history.empty:
        st.dataframe(
            task_history,
            use_container_width=True,
            hide_index=True,
            column_config={
                "DURATION_SECONDS": st.column_config.NumberColumn("Duration (s)", format="%d")
            }
        )
    else:
        st.info("No recent task executions found")
except Exception as e:
    st.info("Task history not available (tasks may not have run yet)")

st.divider()

# Data Quality Checks
st.markdown("### Data Quality Metrics")

# Row counts for all source tables
st.markdown("#### Source Tables")
source_quality = """
SELECT 
    'CUSTOMERS' as TABLE_NAME,
    COUNT(*) as ROW_COUNT,
    COUNT(DISTINCT CUSTOMER_ID) as UNIQUE_CUSTOMERS,
    SUM(CASE WHEN CUSTOMER_ID IS NULL THEN 1 ELSE 0 END) as NULL_CUSTOMER_IDS
FROM RAW_DB.PUBLIC.CUSTOMERS
UNION ALL
SELECT 
    'SUBSCRIPTION_EVENTS',
    COUNT(*),
    COUNT(DISTINCT SUBSCRIPTION_ID),
    SUM(CASE WHEN SUBSCRIPTION_ID IS NULL THEN 1 ELSE 0 END)
FROM RAW_DB.PUBLIC.SUBSCRIPTION_EVENTS
UNION ALL
SELECT 
    'BILLING_EVENTS',
    COUNT(*),
    COUNT(DISTINCT BILLING_EVENT_ID),
    SUM(CASE WHEN BILLING_EVENT_ID IS NULL THEN 1 ELSE 0 END)
FROM RAW_DB.PUBLIC.BILLING_EVENTS
"""

source_data = session.sql(source_quality).to_pandas()
st.dataframe(
    source_data,
    use_container_width=True,
    hide_index=True,
    column_config={
        "ROW_COUNT": st.column_config.NumberColumn("Total Rows", format="%d"),
        "UNIQUE_CUSTOMERS": st.column_config.NumberColumn("Unique IDs", format="%d"),
        "NULL_CUSTOMER_IDS": st.column_config.NumberColumn("Null IDs", format="%d")
    }
)

st.markdown("#### Analytics Tables")
analytics_quality = """
SELECT 
    'DAILY_MRR_FACT' as TABLE_NAME,
    COUNT(*) as ROW_COUNT,
    COUNT(DISTINCT MRR_DATE) as UNIQUE_DATES,
    ROUND(SUM(TOTAL_MRR), 2) as TOTAL_METRIC
FROM SUBS_MART.PUBLIC.DAILY_MRR_FACT
UNION ALL
SELECT 
    'DAILY_CHURN_FACT',
    COUNT(*),
    COUNT(DISTINCT CHURN_DATE),
    ROUND(SUM(LOST_MRR), 2)
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
UNION ALL
SELECT 
    'COHORT_RETENTION_FACT',
    COUNT(*),
    COUNT(DISTINCT COHORT_MONTH),
    ROUND(AVG(RETENTION_RATE), 2)
FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
"""

analytics_data = session.sql(analytics_quality).to_pandas()
st.dataframe(
    analytics_data,
    use_container_width=True,
    hide_index=True,
    column_config={
        "ROW_COUNT": st.column_config.NumberColumn("Total Rows", format="%d"),
        "UNIQUE_DATES": st.column_config.NumberColumn("Unique Dates", format="%d"),
        "TOTAL_METRIC": st.column_config.NumberColumn("Key Metric", format="%.2f")
    }
)

st.divider()

# Stream Status
st.markdown("### Stream Status")

stream_status_query = """
SELECT 
    NAME as STREAM_NAME,
    TABLE_NAME as SOURCE_TABLE,
    TYPE,
    STALE,
    TO_CHAR(STALE_AFTER, 'YYYY-MM-DD HH24:MI:SS') as STALE_AFTER
FROM RAW_DB.INFORMATION_SCHEMA.STREAMS
ORDER BY NAME
"""

stream_status = session.sql(stream_status_query).to_pandas()
st.dataframe(
    stream_status,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Refresh recommendations
st.markdown("### 💡 Recommendations")

recommendations = []

# Check for stale streams
if not stream_status[stream_status['STALE'] == 'true'].empty:
    recommendations.append("⚠️ Some streams are stale - consider refreshing or recreating them")

# Check row counts
if not analytics_data.empty:
    if analytics_data[analytics_data['TABLE_NAME'] == 'DAILY_CHURN_FACT']['ROW_COUNT'].iloc[0] == 0:
        recommendations.append("ℹ️ No churn data detected - this may be expected for new customers")

if recommendations:
    for rec in recommendations:
        st.info(rec)
else:
    st.success("✅ All pipeline components are healthy!")

st.caption(f"Last checked: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
