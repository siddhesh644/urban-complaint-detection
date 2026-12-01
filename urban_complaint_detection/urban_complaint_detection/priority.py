"""Rule-based helpers: department routing, urgency scoring and location extraction."""
import re

DEPARTMENT = {
    "Road Damage": "Public Works Department (Roads)",
    "Garbage & Sanitation": "Solid Waste Management / Sanitation",
    "Water Supply": "Water Supply Department",
    "Drainage & Sewage": "Storm Water Drain & Sewerage Department",
    "Streetlight & Electrical": "Electrical / Street Lighting Department",
    "Traffic & Signals": "Traffic Police & Traffic Engineering",
    "Encroachment & Illegal Parking": "Anti-Encroachment / Town Planning",
    "Public Property Damage": "Estate & Public Property Department",
}

# word/phrase -> weight. Safety-critical words weigh the most.
HIGH_WORDS = {
    "accident": 3, "danger": 3, "sparking": 4, "sparks": 4,
    "live wire": 4, "live wires": 4, "electrocution": 4, "open manhole": 4, "manhole cover is missing": 4,
    "may fall": 3, "injur": 3, "hospital": 2, "school": 1, "children": 2, "elderly": 1,
    "overflowing": 2, "flooding": 2, "burst": 2, "contaminated": 3, "immediately": 2, "urgent": 2,
    "caved in": 3, "unsafe": 2, "risk": 2,
}
MEDIUM_WORDS = {
    "not working": 1, "blocked": 1, "choked": 1, "leaking": 1, "foul smell": 1, "broken": 1,
    "no water": 2, "waterlogging": 1, "water logging": 1, "dark": 1,
}

def urgency(text: str):
    t = text.lower()
    score, reasons = 0, []
    for w, wt in {**HIGH_WORDS, **MEDIUM_WORDS}.items():
        if w in t:
            score += wt
            reasons.append(w)
    # long-pending complaints get a bump
    m = re.search(r"(\d+)\s*(day|days|week|weeks)", t)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        days = n * 7 if unit.startswith("week") else n
        if days >= 7:
            score += 2
            reasons.append(f"pending {days} days")
    level = "High" if score >= 5 else "Medium" if score >= 2 else "Low"
    return level, score, reasons[:5]

LOC_PATTERN = re.compile(
    r"\b(?:near|at|opposite|outside|behind|in front of|close to|in)\s+((?:the\s+)?[A-Za-z0-9' ]{3,40}?)(?=[.,;!]|\s+(?:please|it|this|there|nobody|kindly|also|children)|$)",
    re.IGNORECASE,
)

def extract_location(text: str):
    m = LOC_PATTERN.search(text)
    return m.group(1).strip().title() if m else "Not mentioned"
