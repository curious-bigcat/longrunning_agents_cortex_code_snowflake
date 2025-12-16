import streamlit as st
from snowflake.snowpark.context import get_active_session
import pandas as pd
from datetime import datetime, timedelta

st.header("📈 Executive Dashboard")

session = get_active_session()

# Date range selector
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input(
        "Start Date",
        value=datetime.now() - timedelta(days=90),
        max_value=datetime.now()
    )
with col2:
    end_date = st.date_input(
        "End Date",
        value=datetime.now(),
        max_value=datetime.now()
    )

# Filters
col3, col4 = st.columns(2)
with col3:
    segments = session.sql("SELECT DISTINCT SEGMENT FROM RAW_DB.PUBLIC.CUSTOMERS ORDER BY SEGMENT").to_pandas()
    selected_segments = st.multiselect(
        "Segment",
        options=segments['SEGMENT'].tolist(),
        default=segments['SEGMENT'].tolist()
    )
with col4:
    countries = session.sql("SELECT DISTINCT COUNTRY FROM RAW_DB.PUBLIC.CUSTOMERS ORDER BY COUNTRY").to_pandas()
    selected_countries = st.multiselect(
        "Country",
        options=countries['COUNTRY'].tolist(),
        default=countries['COUNTRY'].tolist()
    )

# Build filter conditions
segment_filter = "', '".join(selected_segments)
country_filter = "', '".join(selected_countries)

# KPIs Query
kpi_query = f"""
SELECT 
    ROUND(SUM(TOTAL_MRR), 2) as CURRENT_MRR,
    ROUND(SUM(NET_NEW_MRR), 2) as NET_NEW_MRR,
    ROUND(SUM(CHURNED_MRR), 2) as CHURNED_MRR,
    SUM(ACTIVE_CUSTOMERS) as ACTIVE_CUSTOMERS,
    SUM(NEW_CUSTOMERS) as NEW_CUSTOMERS
FROM SUBS_MART.PUBLIC.DAILY_MRR_FACT
WHERE MRR_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
    AND COUNTRY IN ('{country_filter}')
"""

kpis = session.sql(kpi_query).to_pandas()

# Display KPIs
st.markdown("### Key Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total MRR",
        f"${kpis['CURRENT_MRR'].iloc[0]:,.2f}",
        delta=None
    )
with col2:
    st.metric(
        "Net New MRR",
        f"${kpis['NET_NEW_MRR'].iloc[0]:,.2f}",
        delta=None
    )
with col3:
    st.metric(
        "Churned MRR",
        f"${kpis['CHURNED_MRR'].iloc[0]:,.2f}",
        delta=None
    )
with col4:
    st.metric(
        "Active Customers",
        f"{int(kpis['ACTIVE_CUSTOMERS'].iloc[0]):,}",
        delta=f"+{int(kpis['NEW_CUSTOMERS'].iloc[0])}"
    )

st.divider()

# Daily MRR Trend
st.markdown("### Daily MRR Trend")
mrr_trend_query = f"""
SELECT 
    MRR_DATE,
    ROUND(SUM(TOTAL_MRR), 2) as TOTAL_MRR
FROM SUBS_MART.PUBLIC.DAILY_MRR_FACT
WHERE MRR_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
    AND COUNTRY IN ('{country_filter}')
GROUP BY MRR_DATE
ORDER BY MRR_DATE
"""

mrr_trend = session.sql(mrr_trend_query).to_pandas()

if not mrr_trend.empty:
    st.line_chart(mrr_trend.set_index('MRR_DATE')['TOTAL_MRR'])
else:
    st.info("No data available for selected filters")

st.divider()

# MRR Components Breakdown
st.markdown("### MRR Components")
components_query = f"""
SELECT 
    MRR_DATE,
    ROUND(SUM(NEW_MRR), 2) as NEW_MRR,
    ROUND(SUM(EXPANSION_MRR), 2) as EXPANSION_MRR,
    ROUND(SUM(CONTRACTION_MRR), 2) as CONTRACTION_MRR,
    ROUND(SUM(CHURNED_MRR), 2) as CHURNED_MRR
FROM SUBS_MART.PUBLIC.DAILY_MRR_FACT
WHERE MRR_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
    AND COUNTRY IN ('{country_filter}')
GROUP BY MRR_DATE
ORDER BY MRR_DATE
"""

components = session.sql(components_query).to_pandas()

if not components.empty:
    st.bar_chart(components.set_index('MRR_DATE')[['NEW_MRR', 'EXPANSION_MRR', 'CONTRACTION_MRR', 'CHURNED_MRR']])
else:
    st.info("No component data available for selected filters")

st.divider()

# MRR by Segment
st.markdown("### MRR by Segment")
segment_query = f"""
SELECT 
    SEGMENT,
    ROUND(SUM(TOTAL_MRR), 2) as TOTAL_MRR,
    SUM(ACTIVE_CUSTOMERS) as ACTIVE_CUSTOMERS
FROM SUBS_MART.PUBLIC.DAILY_MRR_FACT
WHERE MRR_DATE BETWEEN '{start_date}' AND '{end_date}'
    AND SEGMENT IN ('{segment_filter}')
    AND COUNTRY IN ('{country_filter}')
GROUP BY SEGMENT
ORDER BY TOTAL_MRR DESC
"""

segment_data = session.sql(segment_query).to_pandas()

col1, col2 = st.columns(2)
with col1:
    if not segment_data.empty:
        st.dataframe(
            segment_data,
            use_container_width=True,
            hide_index=True,
            column_config={
                "TOTAL_MRR": st.column_config.NumberColumn("Total MRR", format="$%.2f"),
                "ACTIVE_CUSTOMERS": st.column_config.NumberColumn("Active Customers", format="%d")
            }
        )

with col2:
    if not segment_data.empty:
        st.bar_chart(segment_data.set_index('SEGMENT')['TOTAL_MRR'])
