# Urban Infrastructure Complaint Detection

An NLP system that reads a citizen's complaint (free text) and automatically:
1. **Classifies** it into one of 8 infrastructure categories
2. **Routes** it to the responsible municipal department
3. **Scores urgency** (High / Medium / Low) from safety keywords and how long it has been pending
4. **Extracts the location** mentioned in the text
5. Shows a **complaint register** dashboard and lets you analyse a CSV of many complaints

## Categories
Road Damage, Garbage & Sanitation, Water Supply, Drainage & Sewage, Streetlight & Electrical,
Traffic & Signals, Encroachment & Illegal Parking, Public Property Damage.

## How to run
```bash
pip install -r requirements.txt
python generate_dataset.py     # creates data/complaints.csv (3,200 complaints)
python train_model.py          # trains 3 models, saves best deployable one + reports/
python app.py                  # open http://127.0.0.1:5000
```

## Project structure
| File | Purpose |
|---|---|
| `generate_dataset.py` | Builds a synthetic labelled dataset (typos, mixed-case, two-problem complaints) |
| `train_model.py` | TF-IDF (unigrams+bigrams) + Naive Bayes / Logistic Regression / Linear SVM; metrics, confusion matrix |
| `priority.py` | Department mapping, rule-based urgency scoring, location extraction (regex) |
| `app.py` | Flask backend + REST API (`/api/analyse`, `/api/batch`, `/api/register`, `/api/export`) |
| `templates/index.html` | Web interface |
| `reports/` | Classification report, confusion matrix, model comparison, top keywords |

## Method
Complaint text -> TF-IDF vectoriser (word 1-2 grams, sublinear TF) -> classifier.
80/20 stratified split, 5-fold cross-validation on the training part, macro-F1 as the main metric.
Logistic Regression is deployed because it outputs probabilities, which become the confidence score.
Complaints below 50% confidence are flagged "needs review".

## Results (synthetic test set, 640 complaints)
| Model | Test accuracy | Macro F1 |
|---|---|---|
| Naive Bayes | 0.959 | 0.959 |
| Logistic Regression (deployed) | 0.969 | 0.969 |
| Linear SVM | 0.978 | 0.978 |

## Limitations (be honest about these in your viva)
- The dataset is **synthetic**, so accuracy on real citizen complaints will be lower. Replace `data/complaints.csv`
  with real data (same columns: `text,category`) and re-run `train_model.py`.
- Urgency is **rule-based**, not learned; location extraction is a simple regex.
- English only. No images.

## Future work
Hindi/Marathi/Hinglish support (multilingual BERT), image-based detection (YOLO for potholes/garbage),
map view with GPS, database storage, SLA tracking and email/SMS alerts.
