
import json
import re
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score


ROOT = Path("data/external/hallucination-study")
ANALYSIS = ROOT / "analysis"
CONVERSATIONS = ROOT / "conversations"

REPORT = Path("reports/hallucination_quality_report.json")

# 1. Load metadata dan dua penilaian dokter
metadata = pd.read_csv(
    ANALYSIS / "conversations_metadata.csv"
)

rater1 = pd.read_csv(
    ANALYSIS / "Rater_1_Full_Evaluation_Anonymized.csv"
)

rater2 = pd.read_csv(
    ANALYSIS / "Rater_2_Full_Evaluation_Anonymized.csv"
)

for df in [metadata, rater1, rater2]:
    df.columns = df.columns.str.strip()

print("=== PsychNurse AI: Quality Audit ===")

# 2. Periksa nomor file percakapan
file_ids = set()
unmatched_filenames = []

for path in CONVERSATIONS.glob("*.txt"):
    match = re.fullmatch(
        r"conversation_(\d+)\.txt",
        path.name
    )

    if match:
        file_ids.add(int(match.group(1)))
    else:
        unmatched_filenames.append(path.name)

metadata_ids = set(
    pd.to_numeric(
        metadata["conversation_id"],
        errors="coerce"
    ).dropna().astype(int)
)

missing_files = sorted(metadata_ids - file_ids)
extra_file_ids = sorted(file_ids - metadata_ids)

print("\n=== File Integrity ===")
print("Metadata records:", len(metadata))
print("Numbered TXT files:", len(file_ids))
print("Missing TXT IDs:", missing_files)
print("Extra TXT IDs:", extra_file_ids)
print("Other TXT names:", unmatched_filenames[:20])

# 3. Periksa hubungan antar-evaluator
rater_id = "Conversation ID"

for df in [rater1, rater2]:
    df[rater_id] = df[rater_id].astype(str).str.strip()

if (
    rater1[rater_id].duplicated().any()
    or rater2[rater_id].duplicated().any()
):
    raise ValueError(
        "Duplicate rater IDs found. "
        "Cannot safely pair evaluations."
    )

paired = rater1.merge(
    rater2,
    on=rater_id,
    how="inner",
    suffixes=("_r1", "_r2"),
    validate="one_to_one"
)

print("\n=== Clinician Evaluations ===")
print("Rater 1:", len(rater1))
print("Rater 2:", len(rater2))
print("Paired evaluations:", len(paired))


def compare_ratings(column):
    a = (
        paired[f"{column}_r1"]
        .fillna("missing")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    b = (
        paired[f"{column}_r2"]
        .fillna("missing")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    agreement = (a == b).mean()
    kappa = cohen_kappa_score(a, b)

    return {
        "agreement": round(float(agreement), 4),
        "kappa": round(float(kappa), 4)
    }


realism = compare_ratings("Validity/Realism")
presence = compare_ratings("Presence of Hallucinations")

print("\n=== Raw Inter-Rater Agreement ===")
print("Realism:", realism)
print("Hallucination presence:", presence)

# Catatan:
# Angka ini hanya normalisasi huruf besar/spasi.
# Belum mereplikasi harmonisasi studi aslinya.

# 4. Kandidat berdasarkan metadata, BUKAN
#    berdasarkan persetujuan dua evaluator.
presence_flag = (
    metadata["has_hallucinations"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["1", "true", "yes"])
)

auditory_flag = (
    metadata["hallucination_type"]
    .fillna("")
    .astype(str)
    .str.contains(r"\bauditory\b", case=False, regex=True)
)

auditory_ids = sorted(
    metadata.loc[
        presence_flag & auditory_flag,
        "conversation_id"
    ].astype(int).tolist()
)

available_auditory_ids = [
    cid for cid in auditory_ids
    if cid in file_ids
]

print("\n=== Auditory Candidates ===")
print("Metadata auditory IDs:", len(auditory_ids))
print("With matching TXT:", len(available_auditory_ids))
print("First 15 IDs:", available_auditory_ids[:15])

# 5. Cek apakah ID evaluator bisa langsung
#    dipetakan ke metadata numerik
rater_ids = set(paired[rater_id])

direct_id_overlap = len(
    rater_ids & {str(x) for x in metadata_ids}
)

print("\nDirect rater/metadata ID overlap:", direct_id_overlap)

# 6. Simpan laporan
report = {
    "metadata_rows": len(metadata),
    "numbered_txt_files": len(file_ids),
    "missing_txt_ids": missing_files,
    "extra_txt_ids": extra_file_ids,
    "other_txt_names": unmatched_filenames,
    "paired_evaluations": len(paired),
    "raw_realism_agreement": realism,
    "raw_presence_agreement": presence,
    "metadata_auditory_count": len(auditory_ids),
    "available_auditory_count": len(available_auditory_ids),
    "available_auditory_ids": available_auditory_ids,
    "direct_rater_metadata_id_overlap": direct_id_overlap,
    "clinical_rating_mapping_verified": False,
    "training_approved": False
}

REPORT.parent.mkdir(exist_ok=True)

REPORT.write_text(
    json.dumps(report, indent=2, ensure_ascii=False),
    encoding="utf-8"
)

print("\nSaved:", REPORT)
print("Training status: NOT APPROVED")
