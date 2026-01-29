import sys
import joblib
from pathlib import Path

MODEL_DIR = Path("../models")

model = joblib.load(MODEL_DIR / "ticket_classifier.joblib")
vectorizer = joblib.load(MODEL_DIR / "tfidf_vectorizer.joblib")

if len(sys.argv) < 2:
    print("Usage: python predict.py \"ticket text here\"")
    sys.exit(1)

text = sys.argv[1]

X = vectorizer.transform([text])
probs = model.predict_proba(X)[0]
pred = model.predict(X)[0]

classes = model.classes_
confidence = max(probs)

print("\n=== Prediction ===")
print(f"Text: {text}")
print(f"Predicted category: {pred}")
print(f"Confidence: {confidence:.2%}\n")

print("Top alternatives:")
for cls, p in sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)[:3]:
    print(f"  {cls:25s} {p:.2%}")
