import snowflake.snowpark.functions as F
from snowflake.snowpark import DataFrame
from snowflake.ml.modeling.ensemble import RandomForestClassifier
from snowflake.ml.registry import Registry
import pandas as pd

def model(dbt, session):
    dbt.config(
        materialized='table',
        tags=['gold', 'retail_churn', 'ml'],
        packages=['snowflake-ml-python', 'scikit-learn', 'pandas']
    )
    
    # Load churn features
    features_df = dbt.ref('fct_churn_features')
    
    # Feature columns for ML
    feature_cols = [
        'age',
        'customer_tenure_days',
        'feedback_sentiment_score',
        'recency_days',
        'frequency',
        'monetary_value',
        'avg_order_value',
        'customer_lifetime_days'
    ]
    
    # Prepare training data
    train_df = features_df.select(
        'customer_id',
        *feature_cols,
        F.col('is_churn').cast('int').alias('target')
    )
    
    # Convert to pandas for training
    train_pd = train_df.to_pandas()
    
    # Separate features and target
    X = train_pd[feature_cols]
    y = train_pd['target']
    
    # Train Random Forest model
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=5,
        random_state=42
    )
    model.fit(X, y)
    
    # Generate predictions
    train_pd['churn_probability'] = model.predict_proba(X)[:, 1]
    train_pd['is_churn'] = (train_pd['churn_probability'] > 0.5).astype(bool)
    
    # Log model to Snowflake Model Registry
    try:
        registry = Registry(session=session)
        
        # Create sample input for schema inference
        sample_input = X.head(1)
        
        registry.log_model(
            model=model,
            model_name='retail_churn_predictor',
            version_name='v1',
            comment='Random Forest model for customer churn prediction',
            metrics={
                'training_samples': len(train_pd),
                'feature_count': len(feature_cols)
            },
            sample_input_data=sample_input
        )
    except Exception as e:
        # Continue if registry fails (may already exist)
        print(f"Model registry warning: {e}")
    
    # Return predictions as Snowpark DataFrame
    result_df = session.create_dataframe(
        train_pd[['customer_id', 'is_churn', 'churn_probability']]
    )
    
    return result_df
