import os
from snowflake.snowpark import Session
from snowflake.ml.registry import Registry
from snowflake.ml.model import task
from snowflake.ml.modeling.xgboost import XGBClassifier
from snowflake.ml.modeling.preprocessing import StandardScaler
from snowflake.ml.modeling.pipeline import Pipeline
from snowflake.ml.modeling.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import json

def train_churn_model(session: Session):
    """
    Train a churn prediction model using XGBoost and register it in Snowflake ML Registry
    """
    
    print("Starting churn model training...")
    
    # Load training data
    print("Loading training data...")
    train_df = session.table("RETAIL360_GOLD.ML_FEATURES.TRAIN_SET")
    test_df = session.table("RETAIL360_GOLD.ML_FEATURES.TEST_SET")
    
    # Define feature columns (excluding ID and target)
    feature_cols = [
        "CUSTOMER_AGE", "DAYS_SINCE_REGISTRATION", "CUSTOMER_TENURE_DAYS",
        "DAYS_SINCE_LAST_PURCHASE", "MONTHS_ACTIVE", "CUSTOMER_LIFESPAN_DAYS",
        "TOTAL_ORDERS", "TOTAL_SPENT", "AVERAGE_ORDER_VALUE", 
        "AVG_DAYS_BETWEEN_ORDERS", "RETURN_RATE",
        "RFM_RECENCY", "RFM_FREQUENCY", "RFM_MONETARY",
        "RECENCY_SCORE", "FREQUENCY_SCORE", "MONETARY_SCORE",
        "CUSTOMER_LIFETIME_VALUE", "ENGAGEMENT_SCORE",
        "ORDER_FREQUENCY_BUCKET", "CLV_BUCKET", "ENGAGEMENT_BUCKET"
    ]
    
    target_col = "IS_CHURNED"
    
    print(f"Training with {len(feature_cols)} features")
    
    # Create preprocessing and model pipeline
    print("Building ML pipeline...")
    pipeline = Pipeline(steps=[
        ('scaler', StandardScaler(
            input_cols=feature_cols,
            output_cols=[f"{col}_SCALED" for col in feature_cols]
        )),
        ('classifier', XGBClassifier(
            input_cols=[f"{col}_SCALED" for col in feature_cols],
            label_cols=[target_col],
            output_cols=["PREDICTED_CHURN"],
            random_state=42,
            max_depth=6,
            learning_rate=0.1,
            n_estimators=100
        ))
    ])
    
    # Train the model
    print("Training XGBoost classifier...")
    pipeline.fit(train_df)
    
    # Make predictions on test set
    print("Making predictions on test set...")
    predictions = pipeline.predict(test_df)
    
    # Calculate metrics
    print("Calculating model metrics...")
    
    # Get predictions as pandas for metric calculation
    pred_pd = predictions.select([target_col, "PREDICTED_CHURN"]).to_pandas()
    
    acc = accuracy_score(
        df=predictions,
        y_true_col_names=[target_col],
        y_pred_col_names=["PREDICTED_CHURN"]
    )
    
    precision = precision_score(
        df=predictions,
        y_true_col_names=[target_col],
        y_pred_col_names=["PREDICTED_CHURN"]
    )
    
    recall = recall_score(
        df=predictions,
        y_true_col_names=[target_col],
        y_pred_col_names=["PREDICTED_CHURN"]
    )
    
    f1 = f1_score(
        df=predictions,
        y_true_col_names=[target_col],
        y_pred_col_names=["PREDICTED_CHURN"]
    )
    
    conf_matrix = confusion_matrix(
        df=predictions,
        y_true_col_name=target_col,
        y_pred_col_name="PREDICTED_CHURN"
    )
    
    metrics = {
        "accuracy": float(acc),
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "confusion_matrix": conf_matrix.tolist()
    }
    
    print(f"Model Performance:")
    print(f"  Accuracy:  {metrics['accuracy']:.4f}")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall:    {metrics['recall']:.4f}")
    print(f"  F1 Score:  {metrics['f1_score']:.4f}")
    
    # Register model in Snowflake ML Registry
    print("Registering model in Snowflake ML Registry...")
    
    registry = Registry(
        session=session,
        database_name="RETAIL360_ML",
        schema_name="MODELS"
    )
    
    # Get sample input for schema inference
    sample_input = train_df.select(feature_cols).limit(10)
    
    # Log model to registry
    model_version = registry.log_model(
        model=pipeline,
        model_name="CHURN_MODEL",
        version_name="v1",
        comment="XGBoost churn prediction model trained on customer behavioral features",
        metrics=metrics,
        sample_input_data=sample_input,
        task=task.Task.TABULAR_BINARY_CLASSIFICATION,
        conda_dependencies=["xgboost", "scikit-learn"],
        target_platforms=["WAREHOUSE"]
    )
    
    print(f"Model successfully registered as CHURN_MODEL version v1")
    print(f"Model can be accessed at: RETAIL360_ML.MODELS.CHURN_MODEL")
    
    return {
        "status": "success",
        "model_name": "CHURN_MODEL",
        "version": "v1",
        "metrics": metrics
    }

def main(session: Session):
    """
    Main entry point for stored procedure
    """
    try:
        result = train_churn_model(session)
        return json.dumps(result)
    except Exception as e:
        return json.dumps({
            "status": "error",
            "message": str(e)
        })

# For standalone execution
if __name__ == "__main__":
    import snowflake.snowpark as snowpark
    
    # Create session
    connection_name = os.getenv("SNOWFLAKE_CONNECTION_NAME", "default")
    session = Session.builder.connection_name(connection_name).create()
    
    # Run training
    result = train_churn_model(session)
    print("\nTraining complete!")
    print(json.dumps(result, indent=2))
