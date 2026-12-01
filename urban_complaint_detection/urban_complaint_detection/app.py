"""Flask web app: submit a complaint -> category, department, priority, location, confidence."""
import io, csv, datetime, joblib, pandas as pd
from collections import Counter
from flask import Flask, render_template, request, jsonify, Response
from priority import DEPARTMENT, urgency, extract_location

app = Flask(__name__)
model = joblib.load("models/complaint_classifier.joblib")
LOG = []   # in-memory complaint register (resets on restart)

def analyse(text: str) -> dict:
    proba = model.predict_proba([text])[0]
    order = proba.argsort()[::-1]
    classes = model.classes_
    category = classes[order[0]]
    level, score, reasons = urgency(text)
    return {
        "text": text,
        "category": category,
        "confidence": round(float(proba[order[0]]) * 100, 1),
        "top3": [{"category": classes[i], "p": round(float(proba[i]) * 100, 1)} for i in order[:3]],
        "department": DEPARTMENT[category],
        "priority": level,
        "priority_score": score,
        "priority_reasons": reasons,
        "location": extract_location(text),
        "time": datetime.datetime.now().strftime("%d %b %Y, %H:%M"),
        "needs_review": bool(proba[order[0]] < 0.5),
    }

@app.route("/")
def index():
    return render_template("index.html")

@app.post("/api/analyse")
def api_analyse():
    text = (request.get_json(silent=True) or {}).get("text", "").strip()
    if len(text) < 8:
        return jsonify({"error": "Describe the problem in a sentence or two (at least 8 characters)."}), 400
    result = analyse(text)
    result["id"] = len(LOG) + 1
    LOG.append(result)
    return jsonify(result)

@app.post("/api/batch")
def api_batch():
    f = request.files.get("file")
    if not f:
        return jsonify({"error": "Choose a CSV file with a 'text' column."}), 400
    df = pd.read_csv(f)
    if "text" not in df.columns:
        return jsonify({"error": "The CSV needs a column named 'text'."}), 400
    out = []
    for t in df["text"].dropna().astype(str).head(500):
        r = analyse(t); r["id"] = len(LOG) + 1
        LOG.append(r); out.append(r)
    return jsonify({"count": len(out)})

@app.get("/api/register")
def api_register():
    cats = Counter(r["category"] for r in LOG)
    pri = Counter(r["priority"] for r in LOG)
    return jsonify({
        "complaints": LOG[::-1][:50],
        "by_category": dict(cats.most_common()),
        "by_priority": {k: pri.get(k, 0) for k in ("High", "Medium", "Low")},
        "total": len(LOG),
    })

@app.get("/api/export")
def api_export():
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "time", "text", "category", "confidence", "department", "priority", "location"])
    for r in LOG:
        w.writerow([r["id"], r["time"], r["text"], r["category"], r["confidence"],
                    r["department"], r["priority"], r["location"]])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=complaint_register.csv"})

if __name__ == "__main__":
    app.run(debug=True)
