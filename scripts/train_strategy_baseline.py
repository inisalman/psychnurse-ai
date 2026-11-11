import json
from collections import Counter
from pathlib import Path

import joblib
from datasets import load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.pipeline import Pipeline

DATASET_ID = "thu-coai/esconv"

Path("models").mkdir(exist_ok=True)
Path("reports").mkdir(exist_ok=True)

def prepare_split(dataset):
    """"
    Ubah dialog ESConv menjadi pasangan
    teks dan label strategi komunikasi.
    """
    texts = []
    labels = []

    for row in dataset:
        conversation = json.loads(row["text"])
        previous_seeker_message = ""

        for turn in conversation["dialog"]:
            speaker = turn.get("speaker")
            content = turn.get("text", "").strip()

            if speaker in ("usr", "seeker"):
                previous_seeker_message = content
                continue

            if speaker not in ("sys", "supporter"):
                continue

            strategy = turn.get("strategy")

            if not strategy:
                strategy = turn.get(
                    "annotation", {}
                ).get("strategy")

            if not content or not strategy:
                continue

            # Gunakan konteks percakapan sebelumnya
            model_input = (
                f"Seeker: {previous_seeker_message}\n"
                f"Supporter: {content}"
            )

            texts.append(model_input)
            labels.append(strategy.strip("[]"))

    return texts, labels

print("=== PsychNurse AI: Model A Training ===")

dataset = load_dataset(DATASET_ID)

print("\nAvailable splits:", list(dataset.keys()))

validation_name = next(
    (
        name for name in ("validation", "valid", "dev")
        if name in dataset
    ),
    None
)

if "train" not in dataset or validation_name is None:
    raise ValueError("Train/validation split tidak ditemukan.")

X_train, y_train = prepare_split(dataset["train"])
X_val, y_val = prepare_split(dataset[validation_name])

print("\nTraining samples:", len(X_train))
print("Validation samples:", len(X_val))
print("\nTraining label distribution:")

for label, count in Counter(y_train).most_common():
    print(f"{label}: {count}")

# Membuat pipeline machine learning
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=2,
            max_features=3000
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42
        )
    )
])

print("\nTraining model...")
model.fit(X_train, y_train)

print("Evaluating validation set...")
predictions = model.predict(X_val)

accuracy = accuracy_score(y_val, predictions)
macro_f1 = f1_score(
    y_val,
    predictions,
    average="macro",
    zero_division=0
)

report = classification_report(
    y_val,
    predictions,
    zero_division=0
)

print("\nClassification Report:")
print(report)

# Simpan model
joblib.dump(
    model,
    "models/esconv_strategy_baseline.joblib"
)

# Simpan laporan evaluasi
with open(
    "reports/esconv_baseline_report.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write(
        f"Dataset: {DATASET_ID}\n"
        f"Validation accuracy: {accuracy:.4f}\n"
        f"Validation macro F1: {macro_f1:.4f}\n\n"
        f"{report}"
    )

print("\nModel saved successfully!")