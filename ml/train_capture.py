"""Train the host capture classifier on fields observable without payload inspection."""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import classification_report

FEATURES = ["dur", "spkts", "dpkts", "sbytes", "dbytes", "sttl", "dttl"]
ROOT = Path(__file__).resolve().parents[1]


def train():
    train_set, test_set = (
        pd.read_csv(ROOT / "dataset" / f"UNSW_NB15_{split}-set.csv",
                    usecols=FEATURES + ["label"]) for split in ("training", "testing")
    )
    model = DecisionTreeClassifier(max_depth=12, min_samples_leaf=25, random_state=42)
    model.fit(train_set[FEATURES], train_set.label)
    print(classification_report(test_set.label, model.predict(test_set[FEATURES]), digits=4))
    joblib.dump(model, ROOT / "ml/saved_models/capture_tree.joblib")


if __name__ == "__main__":
    train()
