import pandas as pd
import random
import re
from pathlib import Path

INPUT = Path("../data/tickets.csv")
OUTPUT = Path("../data/hard_test_v2.csv")

N_HARD = 400
SEED = 42

# "Signaturord" som gjør oppgaven altfor lett (vi fjerner dem for test)
STRONG_HINTS = [
    # products/services
    "outlook","teams","adobe","vpn","onedrive","sharepoint","windows","acrobat","kofax",
    # Outlook-ish
    "utboks","autodiscover","delt postboks","fellespostboks","postboks","regler","kalenderdeling",
    # MFA-ish
    "authenticator","mfa","sms","kode","push","tofaktor","2fa","loop",
    # Adobe-ish
    "exit code","dw071","dw003","1603","installer","installasjon","acrobat pro",
    # Printer-ish
    "printer","utskrift","kø","queue","skanner","scan",
    # Network-ish
    "ethernet","wifi","wlan","dns","internett","nettverk",
    # School/Feide-ish
    "feide","elevkonto","konto låst","lisens",
]

# Masker feilkoder (slik at "DW071" ikke gir gratis fasit)
ERROR_PATTERNS = [
    r"\bexit\s*code\s*:\s*\d+\b",
    r"\bdw\d{3}\b",
    r"\b16\d{2}\b",  # 1603 etc
    r"\berror\s*\d+\b",
]

# Bytter noen tydelige fraser til mer generiske (støy)
GENERIC_REPLACEMENTS = [
    ("kan ikke logge inn", "får ikke tilgang"),
    ("får ikke logget inn", "kommer ikke inn"),
    ("sender ikke", "får ikke til"),
    ("starter ikke", "virker ikke"),
    ("feiler", "går ikke"),
    ("problem", "trøbbel"),
]

def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"\S+@\S+", "", text)  # emails
    text = re.sub(r"\b[\w.-]+\.(no|com|org)\b", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def mask_errors(text: str) -> str:
    for pat in ERROR_PATTERNS:
        text = re.sub(pat, "<errorcode>", text, flags=re.IGNORECASE)
    return text

def remove_strong_hints(text: str) -> str:
    for w in STRONG_HINTS:
        text = re.sub(rf"\b{re.escape(w)}\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def make_more_ambiguous(text: str, rng: random.Random) -> str:
    for a, b in GENERIC_REPLACEMENTS:
        if rng.random() < 0.35:
            text = text.replace(a, b)

    # shorten aggressively (simulate poor descriptions)
    words = text.split()
    if len(words) > 10:
        words = words[:rng.randint(4, 10)]
    text = " ".join(words)

    # occasional typos
    if rng.random() < 0.20:
        text = text.replace("ikke", "ikek")
    if rng.random() < 0.12:
        text = text + ("..." if rng.random() < 0.5 else "!!")

    return re.sub(r"\s+", " ", text).strip()

def add_distractor(text: str, rng: random.Random) -> str:
    # add a generic distractor line 20% of the time to increase overlap
    distractors = [
        "har prøvd å starte på nytt",
        "fungerer på en annen enhet",
        "startet etter en oppdatering",
        "skjer bare av og til",
    ]
    if rng.random() < 0.20:
        text = f"{text}. {rng.choice(distractors)}"
    return text

def main():
    rng = random.Random(SEED)
    df = pd.read_csv(INPUT)

    hard = df.sample(n=N_HARD, random_state=SEED).copy()
    hard["original_text"] = (hard["title"].fillna("") + " " + hard["body"].fillna(""))

    out_texts = []
    for t in hard["original_text"].tolist():
        t = normalize(t)
        t = mask_errors(t)
        t = remove_strong_hints(t)
        t = make_more_ambiguous(t, rng)
        t = add_distractor(t, rng)

        if len(t) < 8:
            t = "får ikke til, trenger hjelp"
        out_texts.append(t)

    hard["text"] = out_texts
    hard = hard[["id", "text", "category", "priority"]]
    hard.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(hard)} rows -> {OUTPUT.resolve()}")

if __name__ == "__main__":
    main()