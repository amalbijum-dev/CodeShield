# CodeShield – Juliet Vulnerability Detection Baseline

A trained machine-learning baseline for classifying Juliet source-code test samples as
`vulnerable` or `non_vulnerable`.

## Dataset
- Source: NIST SARD Juliet C/C++ 1.3 ZIP supplied in this conversation.
- The archive contains `.c` and `.cpp` files.
- **Scope warning:** the files with explicit `*_good*` / `*_bad*` filename labels extracted by this pipeline were all `.cpp`. This artifact is therefore based on C++ samples and is not validated as a pure-C model.
- 10,214 explicitly labelled samples were extracted.
- Labels: `*_bad*` = vulnerable (1); `*_good*` = non-vulnerable (0).
- CWE identifiers were read from the source paths.
- Empty samples and exact duplicates were removed; conflicting duplicate code labels were excluded.

## Model
Character-level TF-IDF (3–5 character n-grams) + class-balanced Logistic Regression.
Comments, string/character literals and explicit Juliet good/bad naming markers are neutralized during feature extraction.

## Evaluation
The evaluation holds out entire CWE categories from training (grouped split), which is stricter than a random row split. See `training/evaluation.txt` and `training/evaluation.json` for the exact metrics and held-out CWE categories.

- Accuracy: 0.9941
- Vulnerable precision: 0.9865
- Vulnerable recall: 1.0000
- Vulnerable F1: 0.9932

## Run
```bash
pip install -r requirements.txt
python predict.py path/to/source.cpp
```

## Retrain
```bash
python training/train_model.py
```

## Limitations
This is a lightweight research baseline trained on synthetic Juliet examples. High performance on Juliet does not imply equivalent performance on real-world code. It is a binary screening classifier, not a static analyzer, exploitability proof, CWE classifier, or guarantee that code is safe. Validate on independent real-world datasets before deployment.
