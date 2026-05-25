from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models import Complaint, Customer
from app.schemas import ComplaintCreate, ComplaintResponse
from app.auth.auth_handler import decode_token
from app.ml.sentiment import analyze_sentiment
from app.websocket.manager import manager
from typing import List
import uuid

router = APIRouter(prefix="/complaints", tags=["Complaints"])

@router.get("/", response_model=List[ComplaintResponse])
def get_complaints(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), token: dict = Depends(decode_token)):
    return db.query(Complaint).offset(skip).limit(limit).all()

@router.post("/", response_model=ComplaintResponse)
async def create_complaint(complaint: ComplaintCreate, db: Session = Depends(get_db), token: dict = Depends(decode_token)):
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == complaint.customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    unique_id = f"CMP-{str(uuid.uuid4())[:8].upper()}"
    
    # 1. Run AI Sentiment Analysis on the complaint description
    sentiment_res = analyze_sentiment(complaint.description)
    sentiment_label = sentiment_res["sentiment"].capitalize()
    
    # 2. Heuristics for Fraud Flagging (and update Customer risk score if fraud is suspected)
    fraud_keywords = ["fraud", "unauthorized", "stolen", "hack", "compromised", "scam", "phishing", "illegal"]
    is_fraud = any(kw in complaint.description.lower() for kw in fraud_keywords)
    
    new_complaint = Complaint(
        customer_id=complaint.customer_id,
        category=complaint.category,
        priority=complaint.priority,
        description=complaint.description,
        complaint_id=unique_id,
        sentiment=sentiment_label,
        fraud_flag=is_fraud
    )
    
    # Update customer sentiment and increase risk score if negative sentiment/suspected fraud
    customer.customer_sentiment = sentiment_label
    if sentiment_label == "Negative":
        customer.risk_score = min(100.0, customer.risk_score + 15.0)
    if is_fraud:
        customer.risk_score = min(100.0, customer.risk_score + 35.0)
        
    db.add(new_complaint)
    db.commit()
    db.refresh(new_complaint)
    
    # 3. Broadcast real-time alerts over WebSocket connection
    alert_type = "info"
    alert_title = "New complaint received"
    alert_msg = f"Ticket {unique_id} created for {customer.name}."
    
    if is_fraud:
        alert_type = "critical"
        alert_title = "High-risk complaint detected"
        alert_msg = f"Potential fraud flagged on ticket {unique_id} for {customer.name}."
    elif complaint.priority.lower() == "high":
        alert_type = "warning"
        alert_title = "SLA Escalation Warning"
        alert_msg = f"High priority ticket {unique_id} requires agent attention."
        
    await manager.broadcast({
        "type": alert_type,
        "title": alert_title,
        "message": alert_msg,
        "time": "Just now",
        "ticketId": unique_id
    })
    
    return new_complaint

@router.get("/analytics")
def get_complaint_analytics(db: Session = Depends(get_db), token: dict = Depends(decode_token)):
    total = db.query(Complaint).count()
    open_cases = db.query(Complaint).filter(Complaint.status == "Open").count()
    resolved = db.query(Complaint).filter(Complaint.status == "Resolved").count()
    
    return {
        "total_complaints": total,
        "open_cases": open_cases,
        "resolved_cases": resolved,
        "resolution_rate": round((resolved / total * 100) if total > 0 else 0, 2)
    }

