"""Trains and compares text classifiers, saves the best deployable model + reports."""
import json, joblib, pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import Pipeline
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.metrics import (accuracy_score, f1_score, classification_report,
                             confusion_matrix, ConfusionMatrixDisplay)

df = pd.read_csv("data/complaints.csv").dropna()
X_train, X_test, y_train, y_test = train_test_split(
    df.text, df.category, test_size=0.2, stratify=df.category, random_state=42)

def tfidf():
    return TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True,
                           min_df=2)

candidates = {
    "Naive Bayes": MultinomialNB(alpha=0.3),
    "Logistic Regression": LogisticRegression(max_iter=2000, C=5),
    "Linear SVM": LinearSVC(C=1.0),
}

results, fitted = {}, {}
for name, clf in candidates.items():
    pipe = Pipeline([("tfidf", tfidf()), ("clf", clf)])
    cv = cross_val_score(pipe, X_train, y_train, cv=5, scoring="f1_macro")
    pipe.fit(X_train, y_train)
    pred = pipe.predict(X_test)
    results[name] = {
        "cv_f1_macro_mean": round(float(cv.mean()), 4),
        "test_accuracy": round(accuracy_score(y_test, pred), 4),
        "test_f1_macro": round(f1_score(y_test, pred, average="macro"), 4),
    }
    fitted[name] = pipe
    print(f"{name:22s} CV-F1 {cv.mean():.3f} | test acc {results[name]['test_accuracy']:.3f} | test F1 {results[name]['test_f1_macro']:.3f}")

# Deployed model: Logistic Regression (gives probabilities -> confidence score)
final = fitted["Logistic Regression"]
joblib.dump(final, "models/complaint_classifier.joblib")

pred = final.predict(X_test)
report = classification_report(y_test, pred)
open("reports/classification_report.txt", "w").write(report)
json.dump(results, open("reports/model_comparison.json", "w"), indent=2)
print("\n" + report)

fig, ax = plt.subplots(figsize=(9, 8))
ConfusionMatrixDisplay(confusion_matrix(y_test, pred, labels=final.classes_),
                       display_labels=final.classes_).plot(ax=ax, xticks_rotation=40, colorbar=False, cmap="Blues")
ax.set_title("Confusion matrix - Logistic Regression (test set)")
plt.tight_layout(); plt.savefig("reports/confusion_matrix.png", dpi=150); plt.close()

names = list(results)
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(names, [results[n]["test_f1_macro"] for n in names], color="#1d6f8a")
ax.set_ylim(0.5, 1.02); ax.set_ylabel("Macro F1 (test)"); ax.set_title("Model comparison")
plt.tight_layout(); plt.savefig("reports/model_comparison.png", dpi=150); plt.close()

# Top keywords per category (explainability)
vec, clf = final.named_steps["tfidf"], final.named_steps["clf"]
terms = np.array(vec.get_feature_names_out())
with open("reports/top_keywords.txt", "w") as f:
    for i, c in enumerate(clf.classes_):
        f.write(f"{c}: " + ", ".join(terms[np.argsort(clf.coef_[i])[-8:][::-1]]) + "\n")
print("Saved model + reports.")
