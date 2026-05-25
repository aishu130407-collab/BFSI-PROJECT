from app.ml.fraud_model import fraud_model_instance

def predict_fraud(transaction_data: dict) -> dict:
    """
    Predict fraud using trained model if available, else fall back to rule-based stub.
    """
    try:
        # Expected features for Random Forest: transaction_amount, location, device, transaction_type, frequency, customer_history
        # Ensure we provide defaults for any missing expected features
        features = {
            "transaction_amount": transaction_data.get("transaction_amount", 0.0),
            "location": transaction_data.get("location", "Local"),
            "device": transaction_data.get("device", "Mobile"),
            "transaction_type": transaction_data.get("transaction_type", "Payment"),
            "frequency": transaction_data.get("frequency", 1),
            "customer_history": transaction_data.get("customer_history", 5.0)
        }
        res = fraud_model_instance.predict(features)
        return {
            "fraud_detected": res["is_fraud"],
            "probability": res["confidence"]
        }
    except Exception as e:
        print(f"Warning: ML Fraud model prediction failed ({e}). Using rule-based stub fallback.")

    amount = transaction_data.get("transaction_amount", 0)
    location = transaction_data.get("location", "local")
    
    risk_score = 0.1
    
    if amount > 10000:
        risk_score += 0.5
    if location.lower() == "unknown" or location.lower() == "international" or location.lower() == "foreign":
        risk_score += 0.3
        
    probability = min(risk_score, 0.99)
    is_fraud = probability > 0.7
    
    return {
        "fraud_detected": is_fraud,
        "probability": round(probability, 2)
    }

