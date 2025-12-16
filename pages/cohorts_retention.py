import streamlit as st
from snowflake.snowpark.context import get_active_session
import pandas as pd

st.header("👥 Cohorts & Retention")

session = get_active_session()

# Segment filter
segments = session.sql("SELECT DISTINCT SEGMENT FROM RAW_DB.PUBLIC.CUSTOMERS ORDER BY SEGMENT").to_pandas()
selected_segment = st.selectbox(
    "Select Segment",
    options=segments['SEGMENT'].tolist(),
    key="cohort_segment"
)

# Get cohort data
cohort_query = f"""
SELECT 
    TO_CHAR(COHORT_MONTH, 'YYYY-MM') as COHORT,
    PERIOD_NUMBER,
    STARTING_CUSTOMERS,
    RETAINED_CUSTOMERS,
    ROUND(RETENTION_RATE, 2) as RETENTION_RATE,
    ROUND(COHORT_MRR_START, 2) as COHORT_MRR_START,
    ROUND(COHORT_MRR_RETAINED, 2) as COHORT_MRR_RETAINED
FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
WHERE SEGMENT = '{selected_segment}'
    AND PERIOD_NUMBER <= 12
ORDER BY COHORT_MONTH DESC, PERIOD_NUMBER
"""

cohort_data = session.sql(cohort_query).to_pandas()

if cohort_data.empty:
    st.warning(f"No cohort data available for {selected_segment} segment")
    st.stop()

# Summary metrics
st.markdown("### Cohort Summary")

summary_query = f"""
SELECT 
    COUNT(DISTINCT COHORT_MONTH) as TOTAL_COHORTS,
    SUM(STARTING_CUSTOMERS) as TOTAL_CUSTOMERS,
    ROUND(AVG(RETENTION_RATE), 2) as AVG_RETENTION_RATE,
    ROUND(SUM(COHORT_MRR_START), 2) as TOTAL_COHORT_MRR
FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
WHERE SEGMENT = '{selected_segment}'
    AND PERIOD_NUMBER = 0
"""

summary = session.sql(summary_query).to_pandas()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Cohorts", f"{int(summary['TOTAL_COHORTS'].iloc[0])}")
with col2:
    st.metric("Total Customers", f"{int(summary['TOTAL_CUSTOMERS'].iloc[0])}")
with col3:
    st.metric("Avg Retention Rate", f"{summary['AVG_RETENTION_RATE'].iloc[0]:.1f}%")
with col4:
    st.metric("Total Cohort MRR", f"${summary['TOTAL_COHORT_MRR'].iloc[0]:,.2f}")

st.divider()

# Retention Heatmap (using bar chart as approximation)
st.markdown("### Retention Rate by Cohort and Period")

# Pivot data for heatmap
pivot_data = cohort_data.pivot(index='COHORT', columns='PERIOD_NUMBER', values='RETENTION_RATE')

if not pivot_data.empty:
    st.dataframe(
        pivot_data.style.format("{:.1f}%").background_gradient(cmap='RdYlGn', vmin=0, vmax=100),
        use_container_width=True
    )
else:
    st.info("No retention data to display")

st.divider()

# Retention Curves
st.markdown("### Retention Curves by Cohort")

# Get top 5 most recent cohorts
recent_cohorts = cohort_data['COHORT'].unique()[:5]
retention_curves = cohort_data[cohort_data['COHORT'].isin(recent_cohorts)]

if not retention_curves.empty:
    pivot_curves = retention_curves.pivot(index='PERIOD_NUMBER', columns='COHORT', values='RETENTION_RATE')
    st.line_chart(pivot_curves)
    
    st.caption("📊 Showing retention curves for 5 most recent cohorts")
else:
    st.info("Not enough data for retention curves")

st.divider()

# Top/Bottom Cohorts
st.markdown("### Top & Bottom Performing Cohorts")

col1, col2 = st.columns(2)

with col1:
    st.markdown("#### 🏆 Top 5 Cohorts (Period 3)")
    top_cohorts_query = f"""
    SELECT 
        TO_CHAR(COHORT_MONTH, 'YYYY-MM') as COHORT,
        STARTING_CUSTOMERS,
        RETAINED_CUSTOMERS,
        ROUND(RETENTION_RATE, 2) as RETENTION_RATE
    FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
    WHERE SEGMENT = '{selected_segment}'
        AND PERIOD_NUMBER = 3
    ORDER BY RETENTION_RATE DESC
    LIMIT 5
    """
    
    top_cohorts = session.sql(top_cohorts_query).to_pandas()
    
    if not top_cohorts.empty:
        st.dataframe(
            top_cohorts,
            use_container_width=True,
            hide_index=True,
            column_config={
                "STARTING_CUSTOMERS": st.column_config.NumberColumn("Starting", format="%d"),
                "RETAINED_CUSTOMERS": st.column_config.NumberColumn("Retained", format="%d"),
                "RETENTION_RATE": st.column_config.NumberColumn("Retention %", format="%.1f%%")
            }
        )
    else:
        st.info("No data available")

with col2:
    st.markdown("#### 📉 Bottom 5 Cohorts (Period 3)")
    bottom_cohorts_query = f"""
    SELECT 
        TO_CHAR(COHORT_MONTH, 'YYYY-MM') as COHORT,
        STARTING_CUSTOMERS,
        RETAINED_CUSTOMERS,
        ROUND(RETENTION_RATE, 2) as RETENTION_RATE
    FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
    WHERE SEGMENT = '{selected_segment}'
        AND PERIOD_NUMBER = 3
    ORDER BY RETENTION_RATE ASC
    LIMIT 5
    """
    
    bottom_cohorts = session.sql(bottom_cohorts_query).to_pandas()
    
    if not bottom_cohorts.empty:
        st.dataframe(
            bottom_cohorts,
            use_container_width=True,
            hide_index=True,
            column_config={
                "STARTING_CUSTOMERS": st.column_config.NumberColumn("Starting", format="%d"),
                "RETAINED_CUSTOMERS": st.column_config.NumberColumn("Retained", format="%d"),
                "RETENTION_RATE": st.column_config.NumberColumn("Retention %", format="%.1f%%")
            }
        )
    else:
        st.info("No data available")

st.divider()

# MRR Retention Analysis
st.markdown("### MRR Retention by Period")

mrr_retention_query = f"""
SELECT 
    PERIOD_NUMBER,
    ROUND(AVG(COHORT_MRR_START), 2) as AVG_STARTING_MRR,
    ROUND(AVG(COHORT_MRR_RETAINED), 2) as AVG_RETAINED_MRR,
    ROUND(AVG(COHORT_MRR_RETAINED * 100.0 / NULLIF(COHORT_MRR_START, 0)), 2) as MRR_RETENTION_RATE
FROM SUBS_MART.PUBLIC.COHORT_RETENTION_FACT
WHERE SEGMENT = '{selected_segment}'
    AND PERIOD_NUMBER <= 6
GROUP BY PERIOD_NUMBER
ORDER BY PERIOD_NUMBER
"""

mrr_retention = session.sql(mrr_retention_query).to_pandas()

if not mrr_retention.empty:
    st.line_chart(mrr_retention.set_index('PERIOD_NUMBER')[['MRR_RETENTION_RATE']])
    
    st.dataframe(
        mrr_retention,
        use_container_width=True,
        hide_index=True,
        column_config={
            "PERIOD_NUMBER": st.column_config.NumberColumn("Period", format="%d"),
            "AVG_STARTING_MRR": st.column_config.NumberColumn("Avg Starting MRR", format="$%.2f"),
            "AVG_RETAINED_MRR": st.column_config.NumberColumn("Avg Retained MRR", format="$%.2f"),
            "MRR_RETENTION_RATE": st.column_config.NumberColumn("MRR Retention %", format="%.1f%%")
        }
    )
