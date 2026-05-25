from sqlalchemy.orm import Session
from app.models import User, Customer, Complaint, Transaction, FraudAlert
from app.auth.auth_handler import get_password_hash
import datetime

def seed_db(db: Session):
    # Check if we already have users
    if db.query(User).count() > 0:
        print("Database already seeded.")
        return

    print("Seeding database with BFSI customer intelligence data...")

    # 1. Create Users
    admin_user = User(
        username="admin",
        email="admin@cip-bfsi.com",
        hashed_password=get_password_hash("admin123"),
        role="Admin"
    )
    analyst_user = User(
        username="analyst",
        email="analyst@cip-bfsi.com",
        hashed_password=get_password_hash("analyst123"),
        role="Analyst"
    )
    agent_user = User(
        username="agent",
        email="agent@cip-bfsi.com",
        hashed_password=get_password_hash("agent123"),
        role="Agent"
    )
    db.add_all([admin_user, analyst_user, agent_user])
    db.commit()

    # 2. Create Customers
    c1 = Customer(name="Rajesh Kumar", email="rajesh.kumar@gmail.com", phone="+91 98765 43210", account_type="Credit Card", risk_score=18.0, customer_sentiment="Neutral")
    c2 = Customer(name="Priya Sharma", email="priya.sharma@yahoo.com", phone="+91 98123 45678", account_type="Home Loan", risk_score=8.0, customer_sentiment="Positive")
    c3 = Customer(name="Amit Patel", email="amit.patel@outlook.com", phone="+91 97654 32109", account_type="Savings Account", risk_score=45.0, customer_sentiment="Negative")
    c4 = Customer(name="Sneha Reddy", email="sneha.reddy@gmail.com", phone="+91 99887 76655", account_type="Checking Account", risk_score=12.0, customer_sentiment="Positive")
    c5 = Customer(name="Vikram Singh", email="vikram.singh@corporate.com", phone="+91 95555 44433", account_type="Current Account", risk_score=82.0, customer_sentiment="Negative")
    db.add_all([c1, c2, c3, c4, c5])
    db.commit()

    # Refresh customers to get IDs
    db.refresh(c1)
    db.refresh(c2)
    db.refresh(c3)
    db.refresh(c4)
    db.refresh(c5)

    # 3. Create Transactions
    t1 = Transaction(customer_id=c1.id, transaction_amount=15400.0, location="Chennai", device="Mobile App", transaction_type="Transfer", is_fraud=True, risk_score=85.0)
    t2 = Transaction(customer_id=c2.id, transaction_amount=2500.0, location="Mumbai", device="Web Portal", transaction_type="Payment", is_fraud=False, risk_score=5.0)
    t3 = Transaction(customer_id=c3.id, transaction_amount=500.0, location="Delhi", device="ATM", transaction_type="Withdrawal", is_fraud=False, risk_score=12.0)
    t4 = Transaction(customer_id=c5.id, transaction_amount=120000.0, location="Unknown Location", device="Unknown Device", transaction_type="Transfer", is_fraud=True, risk_score=95.0)
    t5 = Transaction(customer_id=c1.id, transaction_amount=150.0, location="Chennai", device="Mobile App", transaction_type="Payment", is_fraud=False, risk_score=2.0)
    db.add_all([t1, t2, t3, t4, t5])
    db.commit()

    # Refresh transactions
    db.refresh(t1)
    db.refresh(t4)

    # 4. Create Fraud Alerts
    fa1 = FraudAlert(transaction_id=t1.id, customer_id=c1.id, description="Unusually high transfer amount to a new beneficiary in Chennai", risk_score=85.0, status="Pending")
    fa2 = FraudAlert(transaction_id=t4.id, customer_id=c5.id, description="Large fund transfer from foreign location on an unrecognized device", risk_score=95.0, status="Pending")
    db.add_all([fa1, fa2])
    db.commit()

    # 5. Create Complaints
    comp1 = Complaint(
        complaint_id="CMP-4928",
        customer_id=c1.id,
        category="Fraud Alert Recovery",
        priority="High",
        status="Open",
        sentiment="Negative",
        fraud_flag=True,
        description="I received an unrecognized transaction alert of Rs. 15,400 on my credit card. Please block the card immediately.",
        created_at=datetime.datetime.now() - datetime.timedelta(hours=1)
    )
    comp2 = Complaint(
        complaint_id="CMP-4927",
        customer_id=c2.id,
        category="Loan Operations",
        priority="Medium",
        status="Open",
        sentiment="Neutral",
        fraud_flag=False,
        description="Loan application status inquiry. The support page says it was approved, but I haven't received confirmation email.",
        created_at=datetime.datetime.now() - datetime.timedelta(hours=4)
    )
    comp3 = Complaint(
        complaint_id="CMP-4910",
        customer_id=c3.id,
        category="Account Settlement",
        priority="Medium",
        status="Open",
        sentiment="Negative",
        fraud_flag=False,
        description="Double charge of Rs. 500 on my debit card at the local merchant site. Please refund the duplicated charge.",
        created_at=datetime.datetime.now() - datetime.timedelta(hours=10)
    )
    comp4 = Complaint(
        complaint_id="CMP-4888",
        customer_id=c4.id,
        category="Customer Support",
        priority="Low",
        status="Resolved",
        sentiment="Positive",
        fraud_flag=False,
        description="Thank you for resolving the credit card login issue so quickly! Great experience.",
        created_at=datetime.datetime.now() - datetime.timedelta(days=2),
        resolved_at=datetime.datetime.now() - datetime.timedelta(days=1)
    )
    db.add_all([comp1, comp2, comp3, comp4])
    db.commit()

    print("Database seeding completed successfully.")
