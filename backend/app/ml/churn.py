from app.ml.churn_model import churn_model_instance

def predict_churn(customer_data: dict) -> dict:
    """
    Predict customer churn using trained model if available, else fall back to rule-based stub.
    """
    try:
        # Expected features: complaint_frequency, negative_sentiment, account_age, support_interactions, transaction_drop
        features = {
            "complaint_frequency": customer_data.get("complaint_frequency", 0),
            "negative_sentiment": customer_data.get("negative_sentiment", 0.0),
            "account_age": customer_data.get("account_age", 12.0),
            "support_interactions": customer_data.get("support_interactions", 1),
            "transaction_drop": customer_data.get("transaction_drop", 0.1)
        }
        res = churn_model_instance.predict(features)
        return {
            "risk_level": res["risk_level"],
            "score": res["probability"]
        }
    except Exception as e:
        print(f"Warning: ML Churn model prediction failed ({e}). Using rule-based stub fallback.")

    complaint_freq = customer_data.get("complaint_frequency", 0)
    account_age_months = customer_data.get("account_age", 12)
    negative_sentiment = customer_data.get("negative_sentiment", 0) # 0 to 1
    
    risk_score = (complaint_freq * 0.15) + (negative_sentiment * 0.4) - (account_age_months * 0.005)
    
    if risk_score > 0.6:
        risk_level = "High Risk"
    elif risk_score > 0.3:
        risk_level = "Medium Risk"
    else:
        risk_level = "Low Risk"
        
    return {
        "risk_level": risk_level,
        "score": round(max(0, risk_score), 2)
    }

