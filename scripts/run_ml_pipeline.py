import os
import sys
import pandas as pd
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.train import train_and_compare
from src.explainability.shap_explainer import explain_model, get_top_risk_factors
from src.inference.business_logic import get_retention_recommendation

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    data_path = "data/processed/Telco-Customer-Churn-Engineered.csv"
    if not os.path.exists(data_path):
        logger.error(f"Data not found at {data_path}. Run feature engineering first.")
        return
        
    logger.info("Loading engineered data for ML Training...")
    df = pd.read_csv(data_path)
    
    logger.info("Training models (Logistic Regression, Random Forest, XGBoost)...")
    results_df, best_model_name, best_pipeline, X_test, y_test = train_and_compare(df)
    
    logger.info("--- Model Comparison Results ---")
    logger.info("\n" + results_df.to_string(index=False))
    
    logger.info(f"Selected Best Model: {best_model_name}")
    
    logger.info("Generating SHAP Explanations...")
    explainer, shap_values, feature_names, X_test_transformed = explain_model(best_pipeline, X_test)
    
    # Generate business output for 5 high-risk customers
    logger.info("--- Business Decision Engine Output (Sample of High-Risk Customers) ---")
    
    # Predict probabilities
    y_prob = best_pipeline.predict_proba(X_test)[:, 1]
    
    # Find indices of high risk customers (e.g. > 70% probability)
    high_risk_indices = [i for i, p in enumerate(y_prob) if p > 0.7]
    
    # Pick top 5
    for idx in high_risk_indices[:5]:
        prob = y_prob[idx]
        original_idx = X_test.index[idx]
        persona = df.loc[original_idx, 'Persona']
        customer_id = df.loc[original_idx, 'customerID']
        
        # Get SHAP values for this specific customer
        if isinstance(shap_values, list):
            sv = shap_values[1][idx]
        else:
            sv = shap_values[idx]
            
        top_factors = get_top_risk_factors(sv, feature_names)
        
        recommendation = get_retention_recommendation(prob, persona, top_factors)
        
        print(f"\nCustomer: {customer_id}")
        print(f"Churn Probability: {prob*100:.1f}%")
        print(f"Risk: High")
        print(f"Segment: {persona}")
        print("Key Drivers:")
        for i, factor in enumerate(top_factors):
            print(f"  {i+1}. {factor}")
        print(f"Recommended Action:\n  {recommendation}")
        
    logger.info("ML Pipeline completed successfully.")

if __name__ == "__main__":
    main()
