from pydantic import BaseModel
from typing import Optional

class SentimentRequest(BaseModel):
    text: str

class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float

class FraudPredictionRequest(BaseModel):
    transaction_amount: float
    location: str
    device: str
    transaction_type: str
    frequency: int
    customer_history: float

class FraudPredictionResponse(BaseModel):
    is_fraud: bool
    confidence: float

class ChurnPredictionRequest(BaseModel):
    complaint_frequency: int
    negative_sentiment: int
    account_age: int
    support_interactions: int
    transaction_drop: float

class ChurnPredictionResponse(BaseModel):
    risk_level: str # Low Risk, Medium Risk, High Risk
    probability: float
