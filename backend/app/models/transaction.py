from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"))
    transaction_amount = Column(Float)
    location = Column(String)
    device = Column(String)
    transaction_type = Column(String) # Transfer, Withdrawal, Payment
    created_at = Column(DateTime(timezone=True), server_default=func.now())
