import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, f1_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Paths
DATA_PATH = Path("../data/tickets.csv")
MODEL_DIR = Path("../models")
MODEL_DIR.mkdir(exist_ok=True)

# 1. Load data
df = pd.read_csv(DATA_PATH)

# Combine title + body
df["text"] = df["title"].fillna("") + " " + df["body"].fillna("")

X = df["text"]
y = df["category"]

# 2. Train / test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.15, random_state=42, stratify=y
)

# 3. Vectorizer
vectorizer = TfidfVectorizer(
    ngram_range=(1, 2),
    min_df=3,
    max_df=0.9,
    stop_words=None
)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# 4. Model
model = LogisticRegression(
    max_iter=1000,
    verbose=0
)

model.fit(X_train_vec, y_train)

# 5. Evaluation
y_pred = model.predict(X_test_vec)

acc = accuracy_score(y_test, y_pred)
f1 = f1_score(y_test, y_pred, average="macro")

print("\n=== Evaluation ===")
print(f"Accuracy:  {acc:.3f}")
print(f"Macro F1:  {f1:.3f}\n")
print(classification_report(y_test, y_pred))

# 6. Confusion matrix
cm = confusion_matrix(y_test, y_pred, labels=model.classes_)

plt.figure(figsize=(10, 8))
sns.heatmap(cm, annot=False, cmap="Blues",
            xticklabels=model.classes_,
            yticklabels=model.classes_)
plt.title("Confusion Matrix – Ticket Category Classification")
plt.xlabel("Predicted")
plt.ylabel("True")
plt.tight_layout()

plt.savefig(MODEL_DIR / "confusion_matrix.png")
plt.close()

# 7. Save model + vectorizer
joblib.dump(model, MODEL_DIR / "ticket_classifier.joblib")
joblib.dump(vectorizer, MODEL_DIR / "tfidf_vectorizer.joblib")

print(f"\nModel saved to {MODEL_DIR.resolve()}")
