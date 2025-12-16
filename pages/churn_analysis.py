import streamlit as st
from snowflake.snowpark.context import get_active_session
import pandas as pd
from datetime import datetime, timedelta

st.header("📉 Churn Analysis")

session = get_active_session()

# Date range selector
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input(
        "Start Date",
        value=datetime.now() - timedelta(days=90),
        max_value=datetime.now(),
        key="churn_start"
    )
with col2:
    end_date = st.date_input(
        "End Date",
        value=datetime.now(),
        max_value=datetime.now(),
        key="churn_end"
    )

# Segment filter
segments = session.sql("SELECT DISTINCT SEGMENT FROM RAW_DB.PUBLIC.CUSTOMERS ORDER BY SEGMENT").to_pandas()
selected_segments = st.multiselect(
    "Segment",
    options=segments['SEGMENT'].tolist(),
    default=segments['SEGMENT'].tolist(),
    key="churn_segment"
)

segment_filter = "', '".join(selected_segments)

# Churn Summary Metrics
st.markdown("### Churn Summary")

churn_summary_query = f"""
SELECT 
    COUNT(DISTINCT CUSTOMER_ID) as CHURNED_CUSTOMERS,
    ROUND(SUM(LOST_MRR), 2) as TOTAL_LOST_MRR,
    ROUND(AVG(LOST_MRR), 2) as AVG_LOST_MRR_PER_CUSTOMER,
    ROUND(AVG(TENURE_DAYS), 1) as AVG_TENURE_DAYS
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
WHERE CHURN_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
"""

churn_summary = session.sql(churn_summary_query).to_pandas()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Churned Customers", f"{int(churn_summary['CHURNED_CUSTOMERS'].iloc[0])}")
with col2:
    st.metric("Total Lost MRR", f"${churn_summary['TOTAL_LOST_MRR'].iloc[0]:,.2f}")
with col3:
    st.metric("Avg Lost MRR/Customer", f"${churn_summary['AVG_LOST_MRR_PER_CUSTOMER'].iloc[0]:,.2f}")
with col4:
    st.metric("Avg Tenure", f"{churn_summary['AVG_TENURE_DAYS'].iloc[0]:.0f} days")

st.divider()

# Recent Churned Customers
st.markdown("### Recent Churned Customers")

churned_customers_query = f"""
SELECT 
    TO_CHAR(CHURN_DATE, 'YYYY-MM-DD') as CHURN_DATE,
    CUSTOMER_ID,
    SUBSCRIPTION_ID,
    SEGMENT,
    COUNTRY,
    ROUND(LOST_MRR, 2) as LOST_MRR,
    CHURN_TYPE,
    TENURE_DAYS,
    CHURNED_PLAN
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
WHERE CHURN_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
ORDER BY CHURN_DATE DESC
LIMIT 50
"""

churned_customers = session.sql(churned_customers_query).to_pandas()

if not churned_customers.empty:
    st.dataframe(
        churned_customers,
        use_container_width=True,
        hide_index=True,
        column_config={
            "LOST_MRR": st.column_config.NumberColumn("Lost MRR", format="$%.2f"),
            "TENURE_DAYS": st.column_config.NumberColumn("Tenure (Days)", format="%d"),
            "CHURN_DATE": "Churn Date",
            "CUSTOMER_ID": st.column_config.NumberColumn("Customer ID", format="%d"),
            "SUBSCRIPTION_ID": st.column_config.NumberColumn("Subscription ID", format="%d")
        }
    )
else:
    st.info("No churned customers in selected period")

st.divider()

# Lost MRR by Churn Type
st.markdown("### Lost MRR by Churn Type")

churn_type_query = f"""
SELECT 
    CHURN_TYPE,
    COUNT(*) as CHURN_COUNT,
    ROUND(SUM(LOST_MRR), 2) as TOTAL_LOST_MRR
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
WHERE CHURN_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
GROUP BY CHURN_TYPE
ORDER BY TOTAL_LOST_MRR DESC
"""

churn_type_data = session.sql(churn_type_query).to_pandas()

col1, col2 = st.columns(2)

with col1:
    if not churn_type_data.empty:
        st.dataframe(
            churn_type_data,
            use_container_width=True,
            hide_index=True,
            column_config={
                "CHURN_TYPE": "Churn Type",
                "CHURN_COUNT": st.column_config.NumberColumn("Count", format="%d"),
                "TOTAL_LOST_MRR": st.column_config.NumberColumn("Lost MRR", format="$%.2f")
            }
        )

with col2:
    if not churn_type_data.empty:
        st.bar_chart(churn_type_data.set_index('CHURN_TYPE')['TOTAL_LOST_MRR'])

st.divider()

# Tenure Distribution
st.markdown("### Tenure Distribution (Days)")

tenure_query = f"""
SELECT 
    TENURE_DAYS,
    COUNT(*) as CUSTOMER_COUNT
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
WHERE CHURN_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
GROUP BY TENURE_DAYS
ORDER BY TENURE_DAYS
"""

tenure_data = session.sql(tenure_query).to_pandas()

if not tenure_data.empty:
    st.bar_chart(tenure_data.set_index('TENURE_DAYS')['CUSTOMER_COUNT'])
    
    # Additional stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Min Tenure", f"{int(tenure_data['TENURE_DAYS'].min())} days")
    with col2:
        st.metric("Median Tenure", f"{int(tenure_data['TENURE_DAYS'].median())} days")
    with col3:
        st.metric("Max Tenure", f"{int(tenure_data['TENURE_DAYS'].max())} days")
else:
    st.info("No tenure data available")

st.divider()

# Churn by Segment
st.markdown("### Churn Breakdown by Segment")

segment_churn_query = f"""
SELECT 
    SEGMENT,
    COUNT(DISTINCT CUSTOMER_ID) as CHURNED_CUSTOMERS,
    ROUND(SUM(LOST_MRR), 2) as TOTAL_LOST_MRR,
    ROUND(AVG(TENURE_DAYS), 1) as AVG_TENURE
FROM SUBS_MART.PUBLIC.DAILY_CHURN_FACT
WHERE CHURN_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
GROUP BY SEGMENT
ORDER BY TOTAL_LOST_MRR DESC
"""

segment_churn = session.sql(segment_churn_query).to_pandas()

if not segment_churn.empty:
    st.dataframe(
        segment_churn,
        use_container_width=True,
        hide_index=True,
        column_config={
            "CHURNED_CUSTOMERS": st.column_config.NumberColumn("Churned Customers", format="%d"),
            "TOTAL_LOST_MRR": st.column_config.NumberColumn("Total Lost MRR", format="$%.2f"),
            "AVG_TENURE": st.column_config.NumberColumn("Avg Tenure (Days)", format="%.1f")
        }
    )
