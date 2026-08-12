from pydantic import BaseModel, Field
from typing import Optional, List

class CustomerData(BaseModel):
    customerID: str = Field(..., description="Unique customer ID")
    gender: str = Field(..., description="Gender: Male or Female")
    SeniorCitizen: int = Field(..., description="1 if senior citizen, 0 otherwise")
    Partner: str = Field(..., description="Yes or No")
    Dependents: str = Field(..., description="Yes or No")
    tenure: int = Field(..., description="Number of months customer has stayed with company")
    PhoneService: str = Field(..., description="Yes or No")
    MultipleLines: str = Field(..., description="Yes, No, or No phone service")
    InternetService: str = Field(..., description="DSL, Fiber optic, or No")
    OnlineSecurity: str = Field(..., description="Yes, No, or No internet service")
    OnlineBackup: str = Field(..., description="Yes, No, or No internet service")
    DeviceProtection: str = Field(..., description="Yes, No, or No internet service")
    TechSupport: str = Field(..., description="Yes, No, or No internet service")
    StreamingTV: str = Field(..., description="Yes, No, or No internet service")
    StreamingMovies: str = Field(..., description="Yes, No, or No internet service")
    Contract: str = Field(..., description="Month-to-month, One year, Two year")
    PaperlessBilling: str = Field(..., description="Yes or No")
    PaymentMethod: str = Field(..., description="Electronic check, Mailed check, Bank transfer (automatic), Credit card (automatic)")
    MonthlyCharges: float = Field(..., description="Amount charged to customer monthly")
    TotalCharges: str = Field(..., description="Total amount charged to customer")

class PredictionResponse(BaseModel):
    customer_id: str
    churn_probability: float
    risk_level: str
    persona: str
    top_risk_factors: List[str]
    recommended_action: str
    ai_analyst_summary: Optional[str] = None
