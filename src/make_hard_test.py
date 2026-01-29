import pandas as pd
import random
import re
from pathlib import Path

INPUT = Path("../data/tickets.csv")
OUTPUT = Path("../data/hard_test.csv")

N_HARD = 300
SEED = 42

PRODUCT_WORDS = [
    "outlook", "teams", "adobe", "vpn", "onedrive",
    "sharepoint", "windows", "acrobat", "kofax"
]

def clean_text(text: str) -> str:
    text = text.lower()

    # remove product names
    for w in PRODUCT_WORDS:
        text = re.sub(rf"\b{w}\b", "", text, flags=re.IGNORECASE)

    # remove emails and domains
    text = re.sub(r"\S+@\S+", "", text)
    text = re.sub(r"\b[\w.-]+\.(no|com|org)\b", "", text)

    # shorten text (simulate bad descriptions)
    words = text.split()
    if len(words) > 8:
        words = words[:random.randint(4, 8)]

    text = " ".join(words)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def main():
    random.seed(SEED)
    df = pd.read_csv(INPUT)

    hard = df.sample(n=N_HARD, random_state=SEED).copy()
    hard["original_text"] = hard["title"] + " " + hard["body"]

    hard["text"] = hard["original_text"].apply(clean_text)

    hard = hard[["id", "text", "category", "priority"]]

    hard.to_csv(OUTPUT, index=False)
    print(f"Hard test set written to {OUTPUT.resolve()} ({len(hard)} rows)")

if __name__ == "__main__":
    main()
