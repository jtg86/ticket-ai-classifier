import joblib
import numpy as np
from pathlib import Path

MODEL_DIR = Path("../models")

model = joblib.load(MODEL_DIR / "ticket_classifier.joblib")
vectorizer = joblib.load(MODEL_DIR / "tfidf_vectorizer.joblib")

feature_names = np.array(vectorizer.get_feature_names_out())
classes = model.classes_
coef = model.coef_

TOP_N = 15

print("\n=== TOP FEATURES PER CATEGORY ===\n")
for i, cls in enumerate(classes):
    top_idx = np.argsort(coef[i])[-TOP_N:][::-1]
    top_terms = feature_names[top_idx]
    top_weights = coef[i][top_idx]
    print(f"[{cls}]")
    for term, w in zip(top_terms, top_weights):
        print(f"  {term:25s} {w:.3f}")
    print()
