"""Create an isolated, grouped review subset; this does not export training data."""

import hashlib
import json
import random
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/external/seadialogues/train.parquet"
OUT = ROOT / "reports/seadialogues_experiment_preview_v1"
REVISION = "b31c2e8adaf85dbab2fd147faf9dc9bf7aef500a"
SEED = 47
PRIOR_REVIEW_ROWS = {4025, 4114, 4654}
GENERATORS = [
    "generated_convo_gpt4omini",
    "generated_convo_gemini15flash",
    "generated_convo_aya",
    "generated_convo_llama31",
]


def normalized_topic(value):
    return re.sub(r"\s+", " ", value.casefold()).strip()


def main():
    if OUT.exists():
        raise SystemExit(f"Preview sudah ada dan tidak ditimpa: {OUT}")

    sha = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    # Read the recorded digest rather than relying on a path or an unpinned file.
    baseline = json.loads(
        (ROOT / "reports/seadialogues_file_audit.json").read_text(encoding="utf-8")
    )
    if sha != baseline["file_sha256"] or baseline["revision"] != REVISION:
        raise SystemExit("Sumber tidak sesuai audit awal; hentikan dan periksa revisi/hash.")

    data = pd.read_parquet(SOURCE)
    subset = data[data["lang"] == "ind"]
    if len(subset) != 1000:
        raise SystemExit("Jumlah subset Indonesia berubah; periksa sumber.")

    # Exact duplicate topic pairs are grouped even when they occur on different rows.
    groups = {}
    for index, row in subset.iterrows():
        key = (normalized_topic(row["topic_1"]), normalized_topic(row["topic_2"]))
        groups.setdefault(key, []).append(int(index))

    previously_seen = {
        key for key, indices in groups.items()
        if PRIOR_REVIEW_ROWS.intersection(indices)
    }
    eligible = [key for key in sorted(groups) if key not in previously_seen]
    random.Random(SEED).shuffle(eligible)
    selected = eligible[:12]
    if len(selected) != 12:
        raise SystemExit("Tidak cukup kelompok skenario yang belum ditinjau.")

    assignments = ["train_candidate"] * 8 + ["validation_candidate"] * 2 + ["dev_probe_candidate"] * 2
    records = []
    for key, assignment in zip(selected, assignments):
        index = groups[key][0]
        row = data.loc[index]
        group_id = hashlib.sha256(json.dumps(key, ensure_ascii=False).encode()).hexdigest()[:16]
        records.append({
            "source_dataset": "SEACrowd/SEADialogues",
            "source_revision": REVISION,
            "source_sha256": sha,
            "source_row_index_0based": index,
            "exact_topic_group_id": group_id,
            "other_rows_in_exact_topic_group": groups[key][1:],
            "proposed_partition": assignment,
            "lang": row["lang"],
            "name_1": row["name_1"], "persona_1": row["persona_1"],
            "name_2": row["name_2"], "persona_2": row["persona_2"],
            "topic_1": row["topic_1"], "topic_2": row["topic_2"],
            "raw_dialogues": {column: row[column] for column in GENERATORS},
            "review_status": "pending_human_review",
            "license_status": "cc_by_sa_4_0_card_intended_use_review_pending",
            "approved_for_training": False,
        })

    assert len({r["exact_topic_group_id"] for r in records}) == 12
    assert len({r["source_row_index_0based"] for r in records}) == 12
    assert all(not r["approved_for_training"] for r in records)
    OUT.mkdir(parents=True)
    (OUT / "candidates.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8"
    )

    lines = [
        "# Preview subset eksperimen SEADialogues",
        "Status: kandidat untuk review, bukan data training. 12 skenario, empat varian mentah per skenario; 8/2/2 adalah usulan pembagian development, bukan benchmark final.",
        f"Seed: {SEED}. Revision: {REVISION}. SHA-256 file sumber: {sha}. Indeks baris 0-based pada file sumber.",
        "Sampel sebelumnya (4025, 4114, 4654) dan kelompok dengan pasangan topik persis yang sama dikecualikan. Pengelompokan normalisasi teks topik bersifat konservatif tetapi belum mendeteksi parafrasa, persona atau kemiripan lintas topik. Seluruh empat varian satu baris selalu mengikuti kelompok yang sama.",
        "Skenario dev_probe ditampilkan untuk review, sehingga bukan test tersembunyi. Evaluasi akhir memerlukan skenario yang belum dilihat atau dipakai untuk tuning. Dataset umum tidak menjadi bukti klinis.",
        "Untuk review: baca dialog GPT-4o mini di bawah; empat varian lengkap tersedia pada candidates.jsonl. Nilai naturalitas, konsistensi persona/topik, potensi masalah speaker, dan cocok/tidak sebagai data percakapan umum. Tidak ada identitas pasien klinis atau approval yang ditambahkan.",
        "Lisensi dataset card: CC BY-SA 4.0. Sebelum memakai atau membagikan artefak turunan, review kewajiban lisensi dan atribusi serta sumber. Tidak menyimpulkan lisensi model otomatis.",
    ]
    for record in records:
        lines.extend([
            f"## Baris {record['source_row_index_0based']} | {record['proposed_partition']}",
            f"Persona 1: {record['name_1']} — {record['persona_1']}",
            f"Persona 2: {record['name_2']} — {record['persona_2']}",
            f"Topik 1: {record['topic_1']}", f"Topik 2: {record['topic_2']}",
            "### GPT-4o mini: teks asli", record["raw_dialogues"]["generated_convo_gpt4omini"],
            "Keputusan reviewer: belum direview. Catatan: —",
        ])
    (OUT / "REVIEW.md").write_text("\n\n".join(lines) + "\n", encoding="utf-8")
    manifest = {
        "seed": SEED, "source_revision": REVISION, "source_sha256": sha,
        "selection": "12 exact-topic groups, exclude previous review groups, sorted then seeded shuffle",
        "grouping": "normalized exact ordered topic pair; semantic similarity not checked",
        "partitions": {name: sum(r["proposed_partition"] == name for r in records) for name in assignments},
        "review_status": "pending_human_review", "training_export": False,
        "records": [{k: r[k] for k in ("source_row_index_0based", "exact_topic_group_id", "other_rows_in_exact_topic_group", "proposed_partition")} for r in records],
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("PASS: 12 kelompok topik, pembagian 8/2/2, empat varian per skenario, semua pending review.")
    print("Preview:", OUT / "REVIEW.md")


if __name__ == "__main__":
    main()
