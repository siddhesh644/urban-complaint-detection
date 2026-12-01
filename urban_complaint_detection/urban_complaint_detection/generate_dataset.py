"""
Generates a synthetic dataset of citizen complaints for urban infrastructure.

NOTE: This is a SYNTHETIC dataset so the project runs without any download.
For real-world results, replace data/complaints.csv with real complaints
(e.g. municipal grievance portals, open 311-style data) using the same two
columns: text,category
"""
import random, csv, re

random.seed(42)

CATEGORIES = {
    "Road Damage": [
        "huge pothole in the middle of the road", "road is badly damaged and full of craters",
        "potholes everywhere after the rain", "broken road surface causing bikes to skid",
        "deep crack in the road surface", "road has caved in near the bus stop",
        "speed breaker is broken and uneven", "asphalt has peeled off and the road is in terrible condition",
        "road repair work left half done with loose gravel", "big pit on the main road damaging vehicles",
        "footpath tiles are broken and the pavement is sunken",
    ],
    "Garbage & Sanitation": [
        "garbage has not been collected for several days", "dustbin is overflowing and there is a foul smell",
        "waste is dumped openly on the footpath", "street is not swept and litter is everywhere",
        "dead animal lying on the road since morning", "people are burning garbage causing smoke",
        "public toilet is extremely dirty and unusable", "garbage truck does not come to our lane",
        "heap of rubbish near the market attracting stray dogs", "plastic waste and debris dumped on vacant plot",
    ],
    "Water Supply": [
        "no water supply since morning", "water pipeline has burst and water is being wasted",
        "water is leaking from the main pipe", "dirty brown water is coming from the taps",
        "very low water pressure in our building", "tanker water has not been delivered",
        "water supply timing is irregular and insufficient", "contaminated drinking water with bad smell",
        "pipe leakage near the water meter", "water valve is broken and flooding the lane with clean water",
    ],
    "Drainage & Sewage": [
        "sewage is overflowing onto the street", "drain is blocked and causing waterlogging",
        "open manhole without a cover", "stormwater drain is choked with plastic",
        "water logging even after a small rain", "foul smell coming from the gutter",
        "sewer line is choked and dirty water is entering homes", "nala is overflowing near the residential colony",
        "manhole cover is missing and it is dangerous", "drain cleaning was never done before monsoon",
    ],
    "Streetlight & Electrical": [
        "street light has not been working for a week", "lamp post is flickering all night",
        "the whole lane is dark at night", "electric wire is hanging dangerously from the pole",
        "transformer is sparking near the school", "frequent power cuts in our area",
        "streetlights are switched on during the day and wasting power", "electric pole is leaning and may fall",
        "street light bulb is fused and the road is unsafe at night", "loose live wires near the footpath",
    ],
    "Traffic & Signals": [
        "traffic signal is not working at the junction", "heavy traffic jam every day due to poor management",
        "no zebra crossing near the school", "signal timing is wrong and causes long queues",
        "road signs and lane markings are missing", "no traffic police at the busy intersection",
        "wrong way driving is common because there are no signboards", "pedestrian signal is not working at the crossing",
        "vehicles are speeding and there is no speed limit board", "faded road markings are confusing drivers",
    ],
    "Encroachment & Illegal Parking": [
        "vehicles are parked illegally blocking the road", "hawkers have encroached the footpath",
        "illegal construction on public land", "shop owners have occupied the pavement",
        "autos and tempos block the society entrance", "illegal hoardings and banners installed on the road",
        "unauthorised stalls are blocking pedestrians", "building material kept on the road for months",
        "illegal parking near the hospital gate", "encroachment on the drain side by shopkeepers",
    ],
    "Public Property Damage": [
        "bus stop shelter is broken and unsafe", "park benches and playground equipment are damaged",
        "public toilet door and fittings are vandalised", "railing along the bridge is broken",
        "garden in the colony is neglected and the fence is damaged", "subway walls are defaced and tiles are broken",
        "road divider is damaged by a vehicle and not repaired", "community hall roof is leaking and windows are broken",
        "signboard of the public library has fallen", "statue area fencing has been vandalised",
    ],
}

LOCS = [
    "near {p}", "at {p}", "opposite {p}", "outside {p}", "behind {p}", "in front of {p}", "close to {p}",
]
PLACES = [
    "the railway station", "City Mall", "Gandhi Chowk", "the bus depot", "Sector 12", "Shivaji Nagar",
    "MG Road", "the government school", "Station Road", "Tilak Nagar", "the market", "Lake View Society",
    "Ram Mandir", "the civil hospital", "Nehru Park", "Ambedkar Road", "Lokmanya Colony", "the flyover",
    "Patel Nagar", "Green Valley Apartments", "the main circle", "Sai Baba Temple", "Bazaar Peth",
]
OPENERS = ["", "", "", "Please look into this: ", "Complaint: ", "Urgent: ", "Sir/Madam, ", "Hello, ",
           "Request to the municipal corporation - ", "Dear authorities, ", "Kindly note - "]
SUFFIXES = [
    "", "", "", " Please take action.", " It has been like this for {n} days.",
    " This is causing a lot of trouble to residents.", " Kindly resolve at the earliest.",
    " Children and elderly people are suffering.", " There is a risk of accident.",
    " Nobody has responded to our earlier complaints.", " It has been {n} weeks now.",
    " Please send someone immediately.",
]

def typo(s, p=0.04):
    out = []
    for ch in s:
        r = random.random()
        if ch.isalpha() and r < p / 2:
            continue                      # dropped letter
        out.append(ch)
        if ch.isalpha() and p / 2 <= r < p:
            out.append(ch)                # doubled letter
    return "".join(out)

def make_one(cat):
    issue = random.choice(CATEGORIES[cat])
    loc = random.choice(LOCS).format(p=random.choice(PLACES))
    text = f"{random.choice(OPENERS)}{issue} {loc}."
    text += random.choice(SUFFIXES).format(n=random.randint(2, 20))
    # 12% of complaints mention a second, different problem (realistic noise)
    if random.random() < 0.12:
        other = random.choice([c for c in CATEGORIES if c != cat])
        text += " Also, " + random.choice(CATEGORIES[other]) + "."
    r = random.random()
    if r < 0.25:
        text = text.lower()
    if random.random() < 0.3:
        text = typo(text)
    return re.sub(r"\s+", " ", text).strip()

if __name__ == "__main__":
    rows, per_class = [], 400
    for cat in CATEGORIES:
        seen = set()
        while len(seen) < per_class:
            seen.add(make_one(cat))
        rows += [(t, cat) for t in seen]
    random.shuffle(rows)
    with open("data/complaints.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "category"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} complaints across {len(CATEGORIES)} categories -> data/complaints.csv")
