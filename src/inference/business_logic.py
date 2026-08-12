def get_retention_recommendation(churn_prob: float, persona: str, top_risk_factors: list) -> str:
    """
    Translates ML predictions and SHAP drivers into a concrete business recommendation.
    """
    if churn_prob < 0.4:
        return "Customer is stable. Maintain standard engagement."
        
    if persona == "High-Value Loyal":
        # They shouldn't have high churn risk, but if they do:
        return "CRITICAL: Reach out via VIP support. High-value loyal customer at risk. Offer a personalized care package."
        
    elif persona == "High-Value At-Risk":
        if any("Contract_Month-to-month" in factor for factor in top_risk_factors):
            return "Offer a discount (e.g., 20% off) for upgrading to a 1-year contract."
        elif any("MonthlyCharges" in factor for factor in top_risk_factors):
            return "Perform a price-sensitivity review. Consider offering a downgraded tier or promotional credit."
        else:
            return "Prioritize for immediate retention outreach to understand dissatisfaction."
            
    elif persona == "Low-Value Loyal":
        return "Customer is budget-conscious. Avoid aggressive upsells; offer a small loyalty perk (e.g., free movie rental)."
        
    elif persona == "Low-Value At-Risk":
        return "Send automated engagement emails. Do not deploy high-cost human interventions (negative ROI)."
        
    return "Standard retention campaign recommended."
