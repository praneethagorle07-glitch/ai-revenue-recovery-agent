from pathlib import Path
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, roc_auc_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "payments.csv"
MODEL = ROOT / "models" / "recovery_model.joblib"

FEATURES = [
    "amount", "attempts", "days_since_last_success",
    "prior_success_rate", "failure_reason", "channel", "customer_segment"
]
TARGET = "recovered"

NUMERIC = ["amount", "attempts", "days_since_last_success", "prior_success_rate"]
CATEGORICAL = ["failure_reason", "channel", "customer_segment"]

def train():
    df = pd.read_csv(DATA)
    X, y = df[FEATURES], df[TARGET]

    pre = ColumnTransformer([
        ("num", StandardScaler(), NUMERIC),
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL)
    ])

    pipe = Pipeline([
        ("preprocess", pre),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced"))
    ])
    pipe.fit(X, y)

    preds = pipe.predict_proba(X)[:, 1]
    print(f"Training ROC-AUC (demo only): {roc_auc_score(y, preds):.3f}")
    print(classification_report(y, pipe.predict(X), digits=3))

    MODEL.parent.mkdir(exist_ok=True)
    joblib.dump(pipe, MODEL)
    print(f"Saved model to {MODEL}")
    return pipe

def load():
    return joblib.load(MODEL)

if __name__ == "__main__":
    train()
