from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

class CustomerBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    account_type: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    account_type: Optional[str] = None

class CustomerResponse(CustomerBase):
    id: int
    risk_score: float
    customer_sentiment: str
    created_at: datetime

    class Config:
        from_attributes = True
