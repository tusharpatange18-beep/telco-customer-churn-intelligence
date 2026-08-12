"""
Export enriched data for Power BI dashboard consumption.
Creates a denormalized, analysis-ready CSV with predictions, SHAP drivers,
personas, and business recommendations for every customer.
"""
import os
import sys
import pandas as pd
import joblib
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.preprocessing.etl import clean_data
from src.features.build_features import engineer_features
from src.explainability.shap_explainer import get_top_risk_factors
from src.inference.business_logic import get_retention_recommendation

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    # --- Load Models ---
    logger.info("Loading serialized models...")
    churn_pipeline = joblib.load('models/best_churn_model.joblib')
    kmeans = joblib.load('models/kmeans_segmentation.joblib')
    cluster_scaler = joblib.load('models/cluster_scaler.joblib')
    persona_mapping = joblib.load('models/persona_mapping.joblib')
    feature_names = joblib.load('models/feature_names.joblib')
    shap_explainer = joblib.load('models/shap_explainer.joblib')

    # --- Load Full Dataset ---
    raw_path = "data/raw/Telco-Customer-Churn.csv"
    if not os.path.exists(raw_path):
        logger.error(f"Raw data not found at {raw_path}.")
        return

    logger.info("Loading and processing full dataset...")
    df_raw = pd.read_csv(raw_path)
    df = clean_data(df_raw)
    df = engineer_features(df)

    # --- Assign Personas ---
    cluster_features = ['tenure', 'MonthlyCharges', 'TotalCharges', 'TotalServices']
    scaled = cluster_scaler.transform(df[cluster_features])
    df['Cluster'] = kmeans.predict(scaled)
    df['Persona'] = df['Cluster'].map(persona_mapping)

    # --- Predict Churn ---
    X = df.drop(columns=['customerID', 'Churn', 'Cluster'])
    y_prob = churn_pipeline.predict_proba(X)[:, 1]
    df['ChurnProbability'] = y_prob
    df['RiskLevel'] = df['ChurnProbability'].apply(lambda p: 'High' if p > 0.5 else 'Low')
    df['ChurnActual'] = df['Churn']

    # --- SHAP Explanations ---
    logger.info("Computing SHAP explanations for all customers (this may take a moment)...")
    preprocessor = churn_pipeline.named_steps['preprocessor']
    X_transformed = preprocessor.transform(X)
    if hasattr(X_transformed, 'toarray'):
        X_transformed = X_transformed.toarray()
    shap_values = shap_explainer.shap_values(X_transformed)
    if isinstance(shap_values, list):
        shap_values = shap_values[1]

    top_factors_list = []
    recommendations_list = []
    for i in range(len(df)):
        factors = get_top_risk_factors(shap_values[i], feature_names, top_n=3)
        top_factors_list.append(" | ".join(factors) if factors else "N/A")
        recommendation = get_retention_recommendation(
            y_prob[i], df.iloc[i]['Persona'], factors
        )
        recommendations_list.append(recommendation)

    df['TopRiskFactors'] = top_factors_list
    df['RecommendedAction'] = recommendations_list

    # --- Select Final Columns ---
    output_cols = [
        'customerID', 'gender', 'SeniorCitizen', 'Partner', 'Dependents',
        'tenure', 'TenureGroup', 'PhoneService', 'MultipleLines',
        'InternetService', 'OnlineSecurity', 'OnlineBackup', 'DeviceProtection',
        'TechSupport', 'StreamingTV', 'StreamingMovies', 'Contract',
        'PaperlessBilling', 'PaymentMethod', 'MonthlyCharges', 'TotalCharges',
        'TotalServices', 'MonthlyTotalRatio',
        'Persona', 'ChurnActual', 'ChurnProbability', 'RiskLevel',
        'TopRiskFactors', 'RecommendedAction'
    ]
    df_export = df[output_cols]

    # --- Export ---
    output_path = "data/processed/PowerBI_ChurnDashboard_Export.csv"
    df_export.to_csv(output_path, index=False)
    logger.info(f"Exported {len(df_export)} rows to {output_path}")

    # Quick stats
    logger.info(f"  High-Risk Customers: {(df_export['RiskLevel'] == 'High').sum()}")
    logger.info(f"  Low-Risk Customers:  {(df_export['RiskLevel'] == 'Low').sum()}")
    logger.info(f"  Personas: {df_export['Persona'].value_counts().to_dict()}")

if __name__ == "__main__":
    main()
