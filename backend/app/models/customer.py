from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.database.database import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String)
    account_type = Column(String) # Savings, Checking, Loan, etc.
    risk_score = Column(Float, default=0.0) # 0 to 1
    customer_sentiment = Column(String, default="neutral") # positive, neutral, negative
    created_at = Column(DateTime(timezone=True), server_default=func.now())
