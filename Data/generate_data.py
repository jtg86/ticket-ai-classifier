from __future__ import annotations
import random
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta
import argparse
import re

CATEGORIES = [
    "Outlook/Exchange",
    "Teams",
    "MFA/Innlogging",
    "OneDrive/SharePoint",
    "Adobe",
    "Windows/PC",
    "Nettverk/VPN",
    "Printer/Scan",
    "Skole/Feide",
    "Annet",
]

PRIORITIES = ["Lav", "Medium", "Høy"]

MUNICIPALITIES = [
    "Arendal", "Grimstad", "Valle", "Bykle", "Vennesla", "Evje og Hornnes", "Tvedestrand"
]

DEVICES = ["PC", "Laptop", "iPhone", "Android", "Thin client"]
OS = ["Windows 11", "Windows 10", "macOS", "iOS", "Android"]
CHANNELS = ["Portal", "E-post", "Telefon", "Teams"]

ADOBE_CODES = ["Exit Code: 7", "DW071", "DW003", "1603", "Error 1310", "Error 1606"]
MFA_ISSUES = ["MFA loop", "får ikke kode", "Authenticator spør hele tiden", "ny telefon", "SMS kommer ikke"]
OUTLOOK_ISSUES = ["henger i Utboks", "delt postboks vises ikke", "kalenderdeling", "autodiscover", "regler flytter ikke mail"]
TEAMS_ISSUES = ["ingen lyd i møte", "kan ikke bli med i kanal", "møtelink virker ikke", "kamera funker ikke", "lagger"]
ONEDRIVE_ISSUES = ["synk står fast", "mangler filer", "tilgang til delt mappe", "sharepoint åpner ikke", "konfliktkopi"]
NETWORK_ISSUES = ["wifi tregt", "ethernet virker ikke", "VPN dropper", "ingen internett", "dns-feil"]
PRINTER_ISSUES = ["printer offline", "utskrift blir hengende", "Kofax skanner ikke", "får ikke lagt til printer", "feil kø"]
WINDOWS_ISSUES = ["profil lastes ikke", "blue screen", "bitlocker recovery", "pc starter ikke", "oppdatering feiler"]
FEIDE_ISSUES = ["feil passord", "konto låst", "teams for elev fungerer ikke", "innlogging feiler", "mangler lisens"]

# Templates per category: (title_template, body_template)
TEMPLATES = {
    "Outlook/Exchange": [
        ("Outlook: {issue}", "Hei, jeg har problem med Outlook. {details}\nMvh {name}"),
        ("Delt postboks {mailbox} - {issue}", "Hei. {details}\nGjelder {mailbox}.\n{urgency}\n- {name}"),
        ("Kalenderdeling - {issue}", "Hei! Kalenderen min {details}. Kan dere sjekke?\n{env}\n{name}"),
    ],
    "Teams": [
        ("Teams: {issue}", "Hei, Teams {details}\nEnhet: {device} ({os})\n{name}"),
        ("Problem i Teams-møte", "Hei. I møte i dag {details}\n{urgency}\n{name}"),
    ],
    "MFA/Innlogging": [
        ("Kan ikke logge inn - {issue}", "Hei, får ikke logget inn. {details}\n{env}\n{name}"),
        ("Authenticator - {issue}", "Hei, {details}\nEnhet: {device}\n{name}"),
    ],
    "OneDrive/SharePoint": [
        ("OneDrive: {issue}", "Hei. {details}\nPå {os}\n{name}"),
        ("SharePoint: {issue}", "Hei! {details}\nGjelder område: {site}\n{name}"),
    ],
    "Adobe": [
        ("Adobe installasjon feiler ({code})", "Hei. Adobe install feiler.\nFeil: {code}\n{details}\n{name}"),
        ("Acrobat Pro: {code}", "Hei, får ikke installert Acrobat Pro.\n{code}\n{env}\n{name}"),
    ],
    "Windows/PC": [
        ("PC-problem: {issue}", "Hei, {details}\nEnhet: {device} ({os})\n{name}"),
        ("Oppstart feiler", "Hei. PC starter ikke. {details}\nSerienr: {serial}\n{name}"),
    ],
    "Nettverk/VPN": [
        ("Nettverk: {issue}", "Hei, {details}\nLokasjon: {location}\n{name}"),
        ("VPN-problemer", "Hei. VPN {details}\n{urgency}\n{name}"),
    ],
    "Printer/Scan": [
        ("Printer: {issue}", "Hei, {details}\nPrinter: {printer}\n{name}"),
        ("Skanning/Kofax", "Hei. {details}\n{location}\n{name}"),
    ],
    "Skole/Feide": [
        ("Feide: {issue}", "Hei. {details}\nSkole: {school}\n{name}"),
        ("Elevkonto - {issue}", "Hei, {details}\nBruker: {user}\n{name}"),
    ],
    "Annet": [
        ("Trenger hjelp", "Hei. {details}\n{name}"),
        ("Spørsmål", "Hei! {details}\nMvh {name}"),
    ],
}

NAMES = ["Ola", "Kari", "Per", "Anne", "Mette", "Kristian", "Simon", "Gerd", "Almir"]
SITES = ["Prosjektportalen", "Intranett", "Team-område", "Skoleportal", "Fagsystem"]
SCHOOLS = ["Tangen vgs", "Sam Eyde vgs", "Bykle skule", "Valle skule", "Grimstad ungdomsskole"]
PRINTERS = ["HP-Laser-01", "Canon-2etg", "UniPrint-Kommune", "FollowMe-Printer"]
LOCATIONS = ["Rådhuset", "Skolebygg A", "Biblioteket", "Kontor 5. etg", "Helsesenteret"]

def maybe_typos(s: str, rng: random.Random) -> str:
    # Add minor noise occasionally
    if rng.random() < 0.20:
        s = s.replace("ikke", "ikek") if rng.random() < 0.5 else s
    if rng.random() < 0.15:
        s = s.replace("problem", "problm") if rng.random() < 0.5 else s
    if rng.random() < 0.10:
        s = s + ("!!" if rng.random() < 0.5 else "...")
    if rng.random() < 0.10:
        s = s.upper() if rng.random() < 0.3 else s
    return s

def choose_issue(category: str, rng: random.Random) -> str:
    mapping = {
        "Adobe": ADOBE_CODES,
        "MFA/Innlogging": MFA_ISSUES,
        "Outlook/Exchange": OUTLOOK_ISSUES,
        "Teams": TEAMS_ISSUES,
        "OneDrive/SharePoint": ONEDRIVE_ISSUES,
        "Nettverk/VPN": NETWORK_ISSUES,
        "Printer/Scan": PRINTER_ISSUES,
        "Windows/PC": WINDOWS_ISSUES,
        "Skole/Feide": FEIDE_ISSUES,
    }
    return rng.choice(mapping.get(category, ["trenger hjelp"]))

def choose_priority(category: str, issue: str) -> str:
    # simple heuristic
    high_triggers = ["kan ikke", "starter ikke", "konto låst", "bitlocker", "Exit Code", "1603", "ingen internett"]
    if any(t.lower() in (issue.lower()) for t in high_triggers):
        return "Høy"
    if category in ("MFA/Innlogging", "Nettverk/VPN"):
        return "Medium"
    return random.choice(["Lav", "Medium"])

def random_details(category: str, issue: str, rng: random.Random) -> str:
    snippets = [
        f"Det startet {rng.choice(['i dag', 'i går', 'etter en oppdatering', 'plutselig'])}.",
        f"Jeg har prøvd å starte på nytt {rng.randint(1,3)} ganger.",
        f"Fungerer på en annen enhet: {rng.choice(['ja', 'nei'])}.",
        f"Bruker {rng.choice(['jobb-PC', 'privat PC', 'skole-PC'])}.",
    ]
    if category == "Outlook/Exchange":
        snippets.append("Gjelder også delt postboks og/eller regler.")
    if category == "Adobe":
        snippets.append("Installeres via Software Center/Company Portal, men feiler.")
    if category == "Teams":
        snippets.append("Problemet skjer spesielt i møter.")
    if category == "MFA/Innlogging":
        snippets.append("Får kode, men blir bare sendt tilbake igjen.")
    return " ".join(rng.sample(snippets, k=rng.randint(2,4)))

def make_ticket(i: int, rng: random.Random, start: datetime) -> dict:
    category = rng.choice(CATEGORIES)
    title_t, body_t = rng.choice(TEMPLATES[category])
    issue = choose_issue(category, rng)

    fields = {
        "issue": issue,
        "details": random_details(category, issue, rng),
        "name": rng.choice(NAMES),
        "device": rng.choice(DEVICES),
        "os": rng.choice(OS),
        "mailbox": rng.choice(["post@kommune.no", "service@kommune.no", "felles@enhet.no"]),
        "code": rng.choice(ADOBE_CODES),
        "env": f"Kommune: {rng.choice(MUNICIPALITIES)}",
        "site": rng.choice(SITES),
        "school": rng.choice(SCHOOLS),
        "user": f"elev{rng.randint(1000,9999)}",
        "serial": f"{rng.choice('ABCDEFGH')}{rng.randint(1000000,9999999)}",
        "printer": rng.choice(PRINTERS),
        "location": rng.choice(LOCATIONS),
        "urgency": rng.choice(["Haster litt.", "Ikke kritisk.", "Dette stopper arbeidet mitt."]),
    }

    title = title_t.format(**fields)
    body = body_t.format(**fields)

    title = maybe_typos(title, rng)
    body = maybe_typos(body, rng)

    created_at = start + timedelta(minutes=rng.randint(0, 60*24*30))
    priority = choose_priority(category, issue)

    return {
        "id": f"TCK-{i:05d}",
        "created_at": created_at.isoformat(timespec="minutes"),
        "channel": rng.choice(CHANNELS),
        "title": title,
        "body": body,
        "category": category,
        "priority": priority,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=5000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=str, default="tickets.csv")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    start = datetime.now() - timedelta(days=30)

    rows = [make_ticket(i+1, rng, start) for i in range(args.n)]

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print(f"Wrote {len(rows)} rows -> {args.out}")

if __name__ == "__main__":
    main()
