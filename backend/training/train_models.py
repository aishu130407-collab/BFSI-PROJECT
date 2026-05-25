import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
import joblib

MODELS_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODELS_DIR, exist_ok=True)

def train_fraud_model():
    print("Generating synthetic fraud data...")
    # Synthetic Data
    n_samples = 1000
    np.random.seed(42)
    data = {
        "transaction_amount": np.random.exponential(scale=1000, size=n_samples),
        "location": np.random.choice(["Local", "Foreign", "High-Risk"], n_samples),
        "device": np.random.choice(["Mobile", "Desktop", "Unknown"], n_samples),
        "transaction_type": np.random.choice(["Transfer", "Withdrawal", "Payment"], n_samples),
        "frequency": np.random.poisson(lam=5, size=n_samples),
        "customer_history": np.random.uniform(0, 10, n_samples)
    }
    df = pd.DataFrame(data)
    
    # Label: Fraud is more likely if amount is high and location is High-Risk
    df["is_fraud"] = ((df["transaction_amount"] > 5000) & (df["location"] == "High-Risk")).astype(int)
    # Add some noise
    flip_indices = np.random.choice(n_samples, size=int(n_samples * 0.05), replace=False)
    df.loc[flip_indices, "is_fraud"] = 1 - df.loc[flip_indices, "is_fraud"]

    X = df.drop("is_fraud", axis=1)
    y = df["is_fraud"]

    numeric_features = ["transaction_amount", "frequency", "customer_history"]
    categorical_features = ["location", "device", "transaction_type"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
        ])

    pipeline = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", RandomForestClassifier(n_estimators=100, random_state=42))
    ])

    print("Training fraud model...")
    pipeline.fit(X, y)
    
    model_path = os.path.join(MODELS_DIR, "fraud_model.joblib")
    joblib.dump(pipeline, model_path)
    print(f"Fraud model saved to {model_path}")

def train_churn_model():
    print("Generating synthetic churn data...")
    n_samples = 1000
    np.random.seed(42)
    data = {
        "complaint_frequency": np.random.poisson(lam=2, size=n_samples),
        "negative_sentiment": np.random.poisson(lam=1, size=n_samples),
        "account_age": np.random.uniform(1, 120, n_samples), # months
        "support_interactions": np.random.poisson(lam=3, size=n_samples),
        "transaction_drop": np.random.uniform(0, 1, n_samples) # percentage drop
    }
    df = pd.DataFrame(data)
    
    # Label: Churn likely if high complaints and transaction drop
    prob_churn = (df["complaint_frequency"] * 0.15) + (df["negative_sentiment"] * 0.1) + (df["transaction_drop"] * 0.4) - (df["account_age"] * 0.001)
    df["is_churn"] = (prob_churn > 0.5).astype(int)

    X = df.drop("is_churn", axis=1)
    y = df["is_churn"]

    pipeline = Pipeline(steps=[
        ("scaler", StandardScaler()),
        ("classifier", RandomForestClassifier(n_estimators=100, random_state=42))
    ])

    print("Training churn model...")
    pipeline.fit(X, y)
    
    model_path = os.path.join(MODELS_DIR, "churn_model.joblib")
    joblib.dump(pipeline, model_path)
    print(f"Churn model saved to {model_path}")

if __name__ == "__main__":
    train_fraud_model()
    train_churn_model()
