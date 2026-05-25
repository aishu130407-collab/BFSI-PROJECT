from fastapi import APIRouter
from pydantic import BaseModel
from app.ml.sentiment import analyze_sentiment
from app.ml.fraud import predict_fraud
from app.ml.churn import predict_churn

router = APIRouter(prefix="/ai", tags=["ai-models"])

class SentimentInput(BaseModel):
    text: str

class FraudInput(BaseModel):
    transaction_amount: float
    location: str

class ChurnInput(BaseModel):
    complaint_frequency: int
    account_age: int
    negative_sentiment: float

@router.post("/sentiment")
def get_sentiment(data: SentimentInput):
    return analyze_sentiment(data.text)

@router.post("/fraud/predict")
def check_fraud(data: FraudInput):
    return predict_fraud(data.model_dump())

@router.post("/churn/predict")
def check_churn(data: ChurnInput):
    return predict_churn(data.model_dump())
