from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# --- Auth Schemas ---
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: Optional[str] = "Agent"

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    role: str

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

# --- Customer Schemas ---
class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: str
    account_type: str

class CustomerCreate(CustomerBase):
    pass

class CustomerResponse(CustomerBase):
    id: int
    risk_score: float
    customer_sentiment: str
    created_at: datetime

    class Config:
        from_attributes = True

# --- Complaint Schemas ---
class ComplaintCreate(BaseModel):
    customer_id: int
    category: str
    priority: str
    description: str

class ComplaintResponse(BaseModel):
    id: int
    complaint_id: str
    customer_id: int
    category: str
    priority: str
    status: str
    sentiment: str
    fraud_flag: bool
    description: str
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True

# --- Analytics / ML Schemas ---
class SentimentRequest(BaseModel):
    text: str

class SentimentResponse(BaseModel):
    sentiment: str
    confidence: float

class DashboardOverview(BaseModel):
    total_customers: int
    active_complaints: int
    avg_risk_score: float
    fraud_alerts: int

class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None

# --- Transaction ---
class TransactionBase(BaseModel):
    customer_id: int
    transaction_amount: float
    location: str
    device: str
    transaction_type: str

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    is_fraud: bool
    risk_score: float
    created_at: datetime

    class Config:
        from_attributes = True

# --- FraudAlert ---
class FraudAlertBase(BaseModel):
    transaction_id: Optional[int] = None
    customer_id: int
    description: str
    risk_score: float
    status: str = "Pending"

class FraudAlertCreate(FraudAlertBase):
    pass

class FraudAlertResponse(FraudAlertBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

