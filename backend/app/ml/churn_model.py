import os
import joblib
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "models", "churn_model.joblib")

class ChurnModel:
    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(MODEL_PATH):
            self.model = joblib.load(MODEL_PATH)
        else:
            print(f"Warning: Churn model not found at {MODEL_PATH}. Prediction will return mock data.")

    def predict(self, features: dict) -> dict:
        if not self.model:
            prob = min((features.get("complaint_frequency", 0) * 0.1) + (features.get("transaction_drop", 0) * 0.5), 0.99)
            risk_level = "High Risk" if prob > 0.7 else "Medium Risk" if prob > 0.3 else "Low Risk"
            return {"risk_level": risk_level, "probability": round(prob, 2)}
        
        df = pd.DataFrame([features])
        prob = self.model.predict_proba(df)[0][1]
        
        risk_level = "High Risk" if prob > 0.7 else "Medium Risk" if prob > 0.3 else "Low Risk"
        
        return {
            "risk_level": risk_level,
            "probability": round(prob, 2)
        }

churn_model_instance = ChurnModel()
