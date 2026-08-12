import os
import logging

logger = logging.getLogger(__name__)

class GenAIRiskAnalyst:
    def __init__(self):
        # In a real scenario, initialize LLM client here (e.g. google-genai, openai)
        self.api_key = os.getenv("LLM_API_KEY")
        self.use_mock = not bool(self.api_key)
        if self.use_mock:
            logger.info("No LLM_API_KEY found. Using mock GenAI Risk Analyst.")
        else:
            logger.info("LLM_API_KEY found. (Placeholder for real LLM integration)")
            
    def generate_summary(self, customer_id: str, prob: float, persona: str, factors: list, recommendation: str) -> str:
        """
        Generates a human-readable summary of the churn risk for business stakeholders.
        """
        if self.use_mock:
            return self._mock_generate(customer_id, prob, persona, factors, recommendation)
        else:
            # Here we would call the actual LLM API
            # return self._call_llm(...)
            return self._mock_generate(customer_id, prob, persona, factors, recommendation)
            
    def _mock_generate(self, customer_id: str, prob: float, persona: str, factors: list, recommendation: str) -> str:
        factors_str = ", ".join(factors)
        risk_level = "High" if prob > 0.5 else "Low"
        
        prompt = (f"Customer {customer_id} is in the '{persona}' segment and has a {prob*100:.1f}% "
                  f"chance of churning, placing them in a {risk_level} risk category. "
                  f"The primary drivers for this risk are: {factors_str}. "
                  f"Action Plan: {recommendation}")
                  
        return prompt
