"""
Use the trained CodeShield Juliet baseline on a C/C++ source file.
Run: python predict.py path/to/file.cpp
"""
import sys
from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent / "models" / "codeshield_juliet_v1.joblib"

def predict_code(source_code: str):
    model = joblib.load(MODEL_PATH)
    probabilities = model.predict_proba([source_code])[0]
    label = int(model.predict([source_code])[0])
    return {
        "prediction": "vulnerable" if label == 1 else "non_vulnerable",
        "vulnerable_probability": round(float(probabilities[1]), 4),
        "non_vulnerable_probability": round(float(probabilities[0]), 4),
        "warning": "Research baseline only; not proof that code is safe or exploitable."
    }

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python predict.py path/to/source.cpp")
    source = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    print(predict_code(source))
