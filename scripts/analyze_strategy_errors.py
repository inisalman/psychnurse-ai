
import json
from collections import Counter
from pathlib import Path

import joblib
import pandas as pd
from datasets import load_dataset
from sklearn.metrics import confusion_matrix


MODEL_PATH = "models/esconv_strategy_svm.joblib"
DATASET_ID = "thu-coai/esconv"

Path("reports").mkdir(exist_ok=True)
Path("data/processed").mkdir(parents=True, exist_ok=True)


def prepare_split(dataset):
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

            texts.append(
                f"Seeker: {previous_seeker_message}\n"
                f"Supporter: {content}"
            )

            labels.append(strategy.strip("[]"))

    return texts, labels


print("=== PsychNurse AI: Error Analysis ===")

# Load model hasil training
model = joblib.load(MODEL_PATH)

# Gunakan validation set, bukan test set
validation = load_dataset(
    DATASET_ID,
    split="validation"
)

X_val, y_val = prepare_split(validation)

predictions = model.predict(X_val)

# Hitung confusion matrix
labels = sorted(set(y_val) | set(predictions))

matrix = confusion_matrix(
    y_val,
    predictions,
    labels=labels
)

matrix_df = pd.DataFrame(
    matrix,
    index=labels,
    columns=labels
)

matrix_df.to_csv(
    "reports/svm_confusion_matrix.csv"
)

# Cari prediksi yang salah
errors = []

for text, actual, predicted in zip(
    X_val, y_val, predictions
):
    if actual != predicted:
        errors.append({
            "text": text,
            "actual": actual,
            "predicted": predicted
        })

errors_df = pd.DataFrame(
    errors,
    columns=["text", "actual", "predicted"]
)

errors_df.to_csv(
    "data/processed/svm_errors.csv",
    index=False
)

print("Total validation samples:", len(y_val))
print("Incorrect predictions:", len(errors))
print(
    "Error rate:",
    f"{len(errors) / len(y_val):.2%}"
)

# Temukan pasangan kategori yang sering tertukar
confusions = Counter(
    (error["actual"], error["predicted"])
    for error in errors
)

print("\nTop 10 classification confusions:")

for (actual, predicted), count in confusions.most_common(10):
    print(f"{actual} -> {predicted}: {count}")

print("\n=== Example Errors ===")

for error in errors[:5]:
    print("\nActual:", error["actual"])
    print("Predicted:", error["predicted"])
    print("Text:", error["text"][:300])

print("\nAnalysis completed!")
