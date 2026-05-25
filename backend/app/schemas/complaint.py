from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ComplaintBase(BaseModel):
    customer_id: int
    category: str
    priority: Optional[str] = "Medium"

class ComplaintCreate(ComplaintBase):
    text: str # For sentiment analysis

class ComplaintResponse(ComplaintBase):
    complaint_id: int
    status: str
    sentiment: str
    fraud_flag: bool
    created_at: datetime
    resolved_at: Optional[datetime] = None

    class Config:
        from_attributes = True
