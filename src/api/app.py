import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
import joblib
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.api.schemas import CustomerData, PredictionResponse
from src.api.genai_service import GenAIRiskAnalyst
from src.preprocessing.etl import clean_data
from src.features.build_features import engineer_features
from src.inference.business_logic import get_retention_recommendation
from src.explainability.shap_explainer import get_top_risk_factors

ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load ML Models and Transformers on startup
    try:
        # Paths are relative to the project root
        ml_models['churn_pipeline'] = joblib.load('models/best_churn_model.joblib')
        ml_models['kmeans'] = joblib.load('models/kmeans_segmentation.joblib')
        ml_models['cluster_scaler'] = joblib.load('models/cluster_scaler.joblib')
        ml_models['persona_mapping'] = joblib.load('models/persona_mapping.joblib')
        ml_models['shap_explainer'] = joblib.load('models/shap_explainer.joblib')
        ml_models['feature_names'] = joblib.load('models/feature_names.joblib')
        
        ml_models['genai_analyst'] = GenAIRiskAnalyst()
    except Exception as e:
        print(f"Error loading models: {e}")
    yield
    # Clean up on shutdown
    ml_models.clear()

app = FastAPI(
    title="Customer Churn & Retention Intelligence API", 
    version="1.0.0", 
    lifespan=lifespan,
    description="End-to-end ML platform for predicting churn and recommending retention actions."
)

@app.get("/health")
def health_check():
    return {"status": "ok", "models_loaded": 'churn_pipeline' in ml_models}

@app.post("/predict", response_model=PredictionResponse)
def predict_churn(customer: CustomerData):
    if 'churn_pipeline' not in ml_models:
        raise HTTPException(status_code=503, detail="Models not loaded")
        
    # Convert input to DataFrame
    customer_dict = customer.model_dump() if hasattr(customer, 'model_dump') else customer.dict()
    df = pd.DataFrame([customer_dict])
    customer_id = df['customerID'].iloc[0]
    
    # 1. Clean Data
    df = clean_data(df)
    
    # 2. Feature Engineering
    df = engineer_features(df)
    
    # 3. Predict Persona
    cluster_features = ['tenure', 'MonthlyCharges', 'TotalCharges', 'TotalServices']
    scaled_cluster_features = ml_models['cluster_scaler'].transform(
        df[cluster_features]
    )

    scaled_cluster_df = pd.DataFrame(
        scaled_cluster_features,    
        columns=cluster_features,
        index=df.index
    )

    cluster_id = ml_models['kmeans'].predict(
        scaled_cluster_df
    )[0]
    persona = ml_models['persona_mapping'].get(cluster_id, "Unknown Segment")
    df['Persona'] = persona
    
    # 4. Predict Churn Probability
    # Drop customerID for prediction
    X_infer = df.drop(columns=['customerID'])
    prob = ml_models['churn_pipeline'].predict_proba(X_infer)[0, 1]
    
    # 5. Explain Prediction (SHAP)
    preprocessor = ml_models['churn_pipeline'].named_steps['preprocessor']
    X_transformed = preprocessor.transform(X_infer)
    if hasattr(X_transformed, 'toarray'):
        X_transformed = X_transformed.toarray()
        
    shap_values = ml_models['shap_explainer'].shap_values(X_transformed)
    if isinstance(shap_values, list):
        shap_values = shap_values[1] # Positive class for some models
    shap_values_row = shap_values[0] # First and only row
    
    top_factors = get_top_risk_factors(
        shap_values_row,
        ml_models['feature_names'],
        feature_values=X_transformed[0],
        top_n=3
    )
    
    # 6. Business Recommendation
    recommendation = get_retention_recommendation(prob, persona, top_factors)
    
    # 7. GenAI Summary
    ai_summary = ml_models['genai_analyst'].generate_summary(
        customer_id=customer_id,
        prob=prob,
        persona=persona,
        factors=top_factors,
        recommendation=recommendation
    )
    
    risk_level = "High" if prob > 0.5 else "Low"
    
    return PredictionResponse(
        customer_id=customer_id,
        churn_probability=float(prob),
        risk_level=risk_level,
        persona=persona,
        top_risk_factors=top_factors,
        recommended_action=recommendation,
        ai_analyst_summary=ai_summary
    )
