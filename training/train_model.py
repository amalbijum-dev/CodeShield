"""
Reproduce CodeShield training.
Run from the package root: python training/train_model.py
"""
import json
import re
import pandas as pd
import numpy as np
import joblib
from pathlib import Path
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix

ROOT = Path(__file__).resolve().parents[1]

def clean_code(code):
    code = str(code)
    code = re.sub(r"/\*.*?\*/", " ", code, flags=re.S)
    code = re.sub(r"//[^\n]*", " ", code)
    code = re.sub(r'"(?:\\.|[^"\\])*"', " STR_LITERAL ", code)
    code = re.sub(r"'(?:\\.|[^'\\])*'", " CHAR_LITERAL ", code)
    code = re.sub(r"\b(?:OMITGOOD|OMITBAD)\b", "OMITVARIANT", code, flags=re.I)
    code = re.sub(r"\b(?:good|bad)(?:[A-Z0-9_]*)\b", "VARIANTFUNC", code, flags=re.I)
    return code

df = pd.read_csv(ROOT / "data" / "juliet_processed.csv").dropna(subset=["code", "label", "cwe"])
df["label"] = df["label"].astype(int)
splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
train_idx, test_idx = next(splitter.split(df["code"], df["label"], groups=df["cwe"]))
model = Pipeline([
    ("tfidf", TfidfVectorizer(analyzer="char", preprocessor=clean_code,
                              ngram_range=(3, 5), min_df=2,
                              max_features=180000, sublinear_tf=True,
                              dtype=np.float32)),
    ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced",
                                      solver="liblinear", random_state=42))
])
model.fit(df.iloc[train_idx]["code"], df.iloc[train_idx]["label"])
y_true = df.iloc[test_idx]["label"]
y_pred = model.predict(df.iloc[test_idx]["code"])
p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, average="binary", zero_division=0)
results = {
    "accuracy": float(accuracy_score(y_true, y_pred)),
    "vulnerable_precision": float(p),
    "vulnerable_recall": float(r),
    "vulnerable_f1": float(f1),
    "confusion_matrix": confusion_matrix(y_true, y_pred, labels=[0, 1]).tolist()
}
print(json.dumps(results, indent=2))
joblib.dump(model, ROOT / "models" / "codeshield_juliet_v1.joblib", compress=3)
