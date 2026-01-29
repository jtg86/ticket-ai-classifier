import pandas as pd
import joblib
from pathlib import Path
from sklearn.metrics import classification_report, accuracy_score, f1_score

DATA = Path("../data/hard_test_v2.csv")
MODEL_DIR = Path("../models")

model = joblib.load(MODEL_DIR / "ticket_classifier.joblib")
vectorizer = joblib.load(MODEL_DIR / "tfidf_vectorizer.joblib")

df = pd.read_csv(DATA)

X = vectorizer.transform(df["text"])
y_true = df["category"]
y_pred = model.predict(X)

acc = accuracy_score(y_true, y_pred)
f1 = f1_score(y_true, y_pred, average="macro")

print("\n=== HARD TEST V2 EVALUATION ===")
print(f"Accuracy:  {acc:.3f}")
print(f"Macro F1:  {f1:.3f}\n")
print(classification_report(y_true, y_pred))
