"""
NetPrint - Phase 3: Model Training
=====================================
Trains a Random Forest classifier on features.csv,
evaluates it, and saves the model to models/classifier.pkl

Usage:
    cd backend
    pip install scikit-learn pandas numpy matplotlib seaborn
    python train_model.py
"""

import os
import json
import joblib
import numpy  as np
import pandas as pd

from sklearn.ensemble          import RandomForestClassifier
from sklearn.model_selection   import train_test_split, cross_val_score
from sklearn.metrics           import (classification_report,
                                       confusion_matrix,
                                       accuracy_score)
from sklearn.preprocessing     import LabelEncoder

# ───────────────────────────────────────────────────────────────
#  CONFIG
# ───────────────────────────────────────────────────────────────

CSV_PATH    = "dataset/features.csv"
MODEL_DIR   = "models"
MODEL_PATH  = os.path.join(MODEL_DIR, "classifier.pkl")
META_PATH   = os.path.join(MODEL_DIR, "model_meta.json")

# Features to train on — must match columns in features.csv
FEATURE_COLS = [
    "totalPackets",
    "totalBytesTransferred",
    "meanPktSize",
    "minPktSize",
    "maxPktSize",
    "uniqueDestIPs",
    "dnsQueryCount",
    "packets_per_ip",
    "mean_iat",
    "iat_std",
    "pct_HTTPS",
    "pct_HTTP",
    "pct_TCP",
    "pct_UDP",
    "pct_DNS",
    "pct_ICMP",
    "pct_ARP",
    "bytesPerSecond",
]

LABEL_COL = "label"
TEST_SIZE = 0.2    # 80% train, 20% test
RANDOM_STATE = 42


# ───────────────────────────────────────────────────────────────
#  LOAD DATA
# ───────────────────────────────────────────────────────────────

def load_data():
    print(f"[i] Loading {CSV_PATH} ...")
    df = pd.read_csv(CSV_PATH)

    print(f"[i] Shape: {df.shape}")
    print(f"[i] Label distribution:\n{df[LABEL_COL].value_counts().to_string()}\n")

    # Check for missing values
    missing = df[FEATURE_COLS].isnull().sum()
    if missing.any():
        print("[!] Missing values detected — filling with 0:")
        print(missing[missing > 0])
        df[FEATURE_COLS] = df[FEATURE_COLS].fillna(0)

    X = df[FEATURE_COLS].values
    y = df[LABEL_COL].values

    return X, y, df


# ───────────────────────────────────────────────────────────────
#  TRAIN
# ───────────────────────────────────────────────────────────────

def train(X, y):
    print("=" * 60)
    print("[►] Splitting data  80% train / 20% test ...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y   # keep label distribution equal in both splits
    )
    print(f"    Train: {len(X_train)} samples")
    print(f"    Test : {len(X_test)} samples\n")

    # ── Random Forest ──────────────────────────────────────
    print("[►] Training Random Forest ...")
    model = RandomForestClassifier(
        n_estimators=200,       # 200 trees
        max_depth=None,         # grow fully
        min_samples_split=2,
        min_samples_leaf=1,
        max_features="sqrt",    # standard for classification
        class_weight="balanced",
        random_state=RANDOM_STATE,
        n_jobs=-1               # use all CPU cores
    )
    model.fit(X_train, y_train)
    print("[✓] Training complete\n")

    return model, X_train, X_test, y_train, y_test


# ───────────────────────────────────────────────────────────────
#  EVALUATE
# ───────────────────────────────────────────────────────────────

def evaluate(model, X_train, X_test, y_train, y_test):
    print("=" * 60)
    print("[►] Evaluating ...\n")

    # Test accuracy
    y_pred       = model.predict(X_test)
    test_accuracy = accuracy_score(y_test, y_pred)

    # Train accuracy (to check overfitting)
    train_accuracy = accuracy_score(y_train, model.predict(X_train))

    # 5-fold cross validation on full dataset
    print("[i] Running 5-fold cross validation (this takes ~10s) ...")
    cv_scores = cross_val_score(model, 
                                np.vstack([X_train, X_test]),
                                np.concatenate([y_train, y_test]),
                                cv=5, scoring="accuracy", n_jobs=-1)

    print(f"\n── Accuracy ────────────────────────────────────────")
    print(f"  Train accuracy : {train_accuracy * 100:.2f}%")
    print(f"  Test  accuracy : {test_accuracy  * 100:.2f}%")
    print(f"  CV    accuracy : {cv_scores.mean() * 100:.2f}% "
          f"(± {cv_scores.std() * 100:.2f}%)")

    if train_accuracy - test_accuracy > 0.10:
        print("\n  [!] Warning: gap between train and test accuracy is large")
        print("      Model may be overfitting — consider reducing n_estimators")
    else:
        print("\n  [✓] Train/test gap is small — model generalises well")

    # Per class report
    print(f"\n── Classification Report ───────────────────────────")
    print(classification_report(y_test, y_pred, digits=3))

    # Confusion matrix
    labels = sorted(set(y_test))
    cm     = confusion_matrix(y_test, y_pred, labels=labels)
    print(f"── Confusion Matrix ────────────────────────────────")
    header = f"{'':>14}" + "".join(f"{l[:8]:>12}" for l in labels)
    print(header)
    for i, row_label in enumerate(labels):
        row = f"  {row_label:<12}" + "".join(f"{cm[i][j]:>12}" for j in range(len(labels)))
        print(row)

    # Feature importance
    print(f"\n── Top 10 Most Important Features ──────────────────")
    importances = model.feature_importances_
    indices     = np.argsort(importances)[::-1]
    for rank, idx in enumerate(indices[:10], 1):
        bar = "█" * int(importances[idx] * 100)
        print(f"  {rank:>2}. {FEATURE_COLS[idx]:<25} {importances[idx]:.4f}  {bar}")

    return {
        "train_accuracy" : round(train_accuracy, 4),
        "test_accuracy"  : round(test_accuracy,  4),
        "cv_mean"        : round(cv_scores.mean(), 4),
        "cv_std"         : round(cv_scores.std(),  4),
        "feature_importances": {
            FEATURE_COLS[i]: round(float(importances[i]), 6)
            for i in range(len(FEATURE_COLS))
        }
    }


# ───────────────────────────────────────────────────────────────
#  SAVE MODEL
# ───────────────────────────────────────────────────────────────

def save_model(model, metrics):
    os.makedirs(MODEL_DIR, exist_ok=True)

    # Save model
    joblib.dump(model, MODEL_PATH)
    print(f"\n[✓] Model saved : {MODEL_PATH}")

    # Save metadata — needed by classify.py later
    meta = {
        "feature_cols"   : FEATURE_COLS,
        "labels"         : list(model.classes_),
        "n_estimators"   : model.n_estimators,
        "test_accuracy"  : metrics["test_accuracy"],
        "cv_mean"        : metrics["cv_mean"],
        "cv_std"         : metrics["cv_std"],
        "feature_importances": metrics["feature_importances"],
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)
    print(f"[✓] Metadata saved: {META_PATH}")


# ───────────────────────────────────────────────────────────────
#  QUICK SANITY CHECK
# ───────────────────────────────────────────────────────────────

def sanity_check(model):
    """
    Load the saved model and run one prediction to confirm
    it works correctly before we plug it into Flask.
    """
    print(f"\n[►] Sanity check — loading model from disk ...")
    loaded = joblib.load(MODEL_PATH)

    # Dummy input — all zeros
    dummy   = np.zeros((1, len(FEATURE_COLS)))
    pred    = loaded.predict(dummy)[0]
    proba   = loaded.predict_proba(dummy)[0]
    classes = loaded.classes_

    print(f"[✓] Model loaded successfully")
    print(f"    Dummy prediction : {pred}")
    print(f"    Probabilities    :")
    for label, prob in zip(classes, proba):
        bar = "█" * int(prob * 20)
        print(f"      {label:<15} {prob:.4f}  {bar}")


# ───────────────────────────────────────────────────────────────
#  ENTRY POINT
# ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("NetPrint — Phase 3: Model Training")
    print("=" * 60)

    X, y, df = load_data()
    model, X_train, X_test, y_train, y_test = train(X, y)
    metrics = evaluate(model, X_train, X_test, y_train, y_test)
    save_model(model, metrics)
    sanity_check(model)

    print("\n" + "=" * 60)
    print(f"[✓] Done. Test accuracy: {metrics['test_accuracy']*100:.2f}%")
    print(f"[i] Next step: Phase 4 — update classify.py to use this model")