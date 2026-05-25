import os
import joblib
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "models", "fraud_model.joblib")

class FraudModel:
    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(MODEL_PATH):
            self.model = joblib.load(MODEL_PATH)
        else:
            print(f"Warning: Fraud model not found at {MODEL_PATH}. Prediction will return mock data.")

    def predict(self, features: dict) -> dict:
        if not self.model:
            # Fallback mock prediction if model is not trained yet
            is_fraud = features.get("transaction_amount", 0) > 10000
            return {"is_fraud": is_fraud, "confidence": 0.85 if is_fraud else 0.95}
        
        # Prepare DataFrame
        df = pd.DataFrame([features])
        # Needs to match training features exactly (e.g. categorical encoding)
        # Simplified: expecting preprocessed features or pipeline handling it.
        # Assuming training pipeline includes preprocessing.
        prob = self.model.predict_proba(df)[0][1]
        is_fraud = bool(prob > 0.5)
        
        return {
            "is_fraud": is_fraud,
            "confidence": round(prob if is_fraud else 1 - prob, 2)
        }

fraud_model_instance = FraudModel()
