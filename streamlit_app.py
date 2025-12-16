import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

st.set_page_config(
    page_title="FinOps Fraud & Compliance Monitor",
    page_icon="🛡️",
    layout="wide"
)

# Get Snowflake session
session = get_active_session()

st.title("🛡️ FinOps Fraud & Compliance Monitoring Dashboard")
st.markdown("Real-time fraud detection and AML compliance monitoring powered by Snowflake Cortex")

# Metrics Row
col1, col2, col3, col4 = st.columns(4)

# Velocity Alerts
velocity_count = session.sql(
    "SELECT COUNT(*) as cnt FROM FIN_RISK_DB.FRAUD_MODEL.VELOCITY_CHECK_ENHANCED"
).collect()[0]['CNT']

# CTR Alerts
ctr_count = session.sql(
    "SELECT COUNT(*) as cnt FROM FIN_RISK_DB.FRAUD_MODEL.CTR_ALERTS_ENHANCED"
).collect()[0]['CNT']

# Cross-Border Alerts
cross_border_count = session.sql(
    "SELECT COUNT(*) as cnt FROM FIN_RISK_DB.FRAUD_MODEL.CROSS_BORDER_ALERTS_ENHANCED"
).collect()[0]['CNT']

# Account Takeover Alerts
takeover_count = session.sql(
    "SELECT COUNT(*) as cnt FROM FIN_RISK_DB.FRAUD_MODEL.ACCOUNT_TAKEOVER_ALERTS_ENHANCED"
).collect()[0]['CNT']

col1.metric("🚀 Velocity Alerts", velocity_count, help="High-frequency transaction alerts")
col2.metric("💵 CTR Alerts", ctr_count, help="$10k+ daily transaction reports")
col3.metric("🌍 Cross-Border Alerts", cross_border_count, help="International transaction monitoring")
col4.metric("🔒 Account Takeover Alerts", takeover_count, help="Behavior-based anomaly detection")

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["📊 Active Alerts", "🤖 ML Fraud Scores", "📚 Regulatory Search"])

with tab1:
    st.subheader("Active Fraud Alerts")
    
    alert_type = st.selectbox(
        "Select Alert Type",
        ["Velocity Check", "CTR Alerts", "Cross-Border", "Account Takeover"]
    )
    
    if alert_type == "Velocity Check":
        df = session.sql("""
            SELECT 
                customer_id,
                full_name,
                kyc_status,
                customer_risk_level,
                txn_count_24h,
                total_amount_24h,
                velocity_risk_level,
                last_transaction_time
            FROM FIN_RISK_DB.FRAUD_MODEL.VELOCITY_CHECK_ENHANCED
            ORDER BY txn_count_24h DESC
            LIMIT 100
        """).to_pandas()
        
    elif alert_type == "CTR Alerts":
        df = session.sql("""
            SELECT 
                customer_id,
                full_name,
                customer_country,
                transaction_date,
                transaction_count,
                total_daily_amount,
                priority_level,
                ctr_status
            FROM FIN_RISK_DB.FRAUD_MODEL.CTR_ALERTS_ENHANCED
            ORDER BY total_daily_amount DESC
            LIMIT 100
        """).to_pandas()
        
    elif alert_type == "Cross-Border":
        df = session.sql("""
            SELECT 
                customer_id,
                full_name,
                home_country,
                transaction_country,
                cross_border_txn_count,
                total_cross_border_amount,
                risk_level_assigned,
                last_transaction_time
            FROM FIN_RISK_DB.FRAUD_MODEL.CROSS_BORDER_ALERTS_ENHANCED
            ORDER BY total_cross_border_amount DESC
            LIMIT 100
        """).to_pandas()
        
    else:  # Account Takeover
        df = session.sql("""
            SELECT 
                transaction_id,
                customer_id,
                full_name,
                transaction_date,
                amount,
                country,
                device_id,
                location_risk,
                device_risk,
                time_risk,
                amount_risk,
                takeover_risk_score
            FROM FIN_RISK_DB.FRAUD_MODEL.ACCOUNT_TAKEOVER_ALERTS_ENHANCED
            ORDER BY takeover_risk_score DESC
            LIMIT 100
        """).to_pandas()
    
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.info(f"No {alert_type} alerts found.")

with tab2:
    st.subheader("ML-Powered Fraud Scores")
    
    risk_filter = st.selectbox(
        "Filter by Risk Category",
        ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"]
    )
    
    query = """
        SELECT 
            transaction_id,
            customer_id,
            amount,
            transaction_date,
            customer_risk_level,
            fraud_anomaly_score,
            risk_category
        FROM FIN_RISK_DB.ML_MODELS.FRAUD_SCORE_MODEL
    """
    
    if risk_filter != "ALL":
        query += f" WHERE risk_category = '{risk_filter}'"
    
    query += " ORDER BY fraud_anomaly_score DESC LIMIT 100"
    
    ml_df = session.sql(query).to_pandas()
    
    if not ml_df.empty:
        # Score distribution chart
        st.bar_chart(ml_df.groupby('RISK_CATEGORY').size())
        st.dataframe(ml_df, use_container_width=True)
    else:
        st.info("No fraud scores available.")

with tab3:
    st.subheader("Regulatory Document Search (Cortex Search)")
    
    search_query = st.text_input(
        "Search AML/KYC regulations",
        placeholder="e.g., Currency Transaction Report requirements"
    )
    
    if search_query:
        try:
            # Use Cortex Search Service
            search_sql = f"""
                SELECT 
                    regulation_id,
                    document_title,
                    document_content,
                    regulation_category,
                    jurisdiction
                FROM TABLE(
                    FIN_RISK_DB.GENAI_TOOLS.REG_DOC_SEARCH!SEARCH(
                        QUERY => '{search_query}',
                        LIMIT => 5
                    )
                )
            """
            results = session.sql(search_sql).to_pandas()
            
            if not results.empty:
                for _, row in results.iterrows():
                    with st.expander(f"📄 {row['DOCUMENT_TITLE']} ({row['JURISDICTION']})"):
                        st.markdown(f"**Category:** {row['REGULATION_CATEGORY']}")
                        st.markdown(f"**Content:** {row['DOCUMENT_CONTENT']}")
            else:
                st.warning("No matching regulations found.")
        except Exception as e:
            st.error(f"Search error: {str(e)}")
    else:
        st.info("Enter a search query to find relevant AML/KYC regulations.")

# Footer
st.divider()
st.markdown("""
**FinOps Fraud & Compliance System** | Powered by Snowflake Cortex  
Data Models: Rule-based + ML Anomaly Detection | RAG: Cortex Search
""")
