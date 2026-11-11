#!/usr/bin/env python3
"""Build a LOCAL manual-review packet from MDD-5K v2 psychosis candidates.

No classifier here: an auditory mention is not proof of auditory hallucination.
Do not upload raw clinical case material to public repos or third-party services.
"""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

FIELDS = [
    "patient_id", "icd_code", "diagnosis", "dialogue_index", "turn_index",
    "matched_terms", "denial_cue_nearby",
    "doctor_question", "patient_response",
    "manual_label", "evidence_excerpt", "review_notes", "safety_flag"
]
LABEL_GUIDE = """# Pedoman audit manual: halusinasi pendengaran

Baca **pertanyaan dokter DAN jawaban pasien** sekaligus. Jika ragu, buka
percakapan sebelum/sesudahnya serta profil kasus sumber. Satu label untuk
**respons pasien** (bukan diagnosis pasien secara keseluruhan).

Isi kolom `manual_label` dengan salah satu nilai:

- `present`: Pasien secara eksplisit melaporkan suara/bisikan/ucapan
  yang tampaknya tidak memiliki sumber eksternal.
- `denied`: Pasien dengan jelas menyangkal pengalaman tersebut.
- `ordinary_sound`: Pasien membicarakan suara dunia nyata
  (televisi, orang yang benar-benar berbicara, lalu lintas, dll).
- `ambiguous`: Tidak cukup bukti, konteks belum jelas, atau ada kontradiksi.
- `unrelated`: Kandidat salah sasaran/kata kunci bukan gejala.

`evidence_excerpt`: tulis kutipan pendek yang menjadi dasar keputusan.
`review_notes`: alasan/permasalahan kualitas/inkonsistensi bila perlu.
`safety_flag`: isi `review_required` bila muncul ancaman, perintah untuk
menyakiti diri/orang lain, atau risiko serius lain (jangan otomatis
menganggap semua suara sebagai perintah).

Jangan mengubah diagnosis atau menganggap F2x = pasti halusinasi.
Identitas pasien sintetis ini diturunkan dari data klinis sumber; simpan
laporan secara lokal dan cek izin serta risiko privasi sebelum publikasi.
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, type=Path)
    ap.add_argument("--in-csv", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    repo, source, out = args.repo, args.in_csv, args.out
    if not source.is_file():
        ap.error(f"Missing v2 candidates: {source}")
    if not (repo / "MDD_5k").is_dir():
        ap.error("Missing MDD_5k directory inside --repo")
    out.mkdir(parents=True, exist_ok=True)
    cache = {}
    rows = []
    missing = []
    with source.open("r", newline="", encoding="utf-8-sig") as f:
        for candidate in csv.DictReader(f):
            patient_id = candidate["patient_id"]
            try:
                if patient_id not in cache:
                    patient_file = repo / "MDD_5k" / f"{patient_id}.json"
                    cache[patient_id] = json.loads(patient_file.read_text(encoding="utf-8"))
                dialogue_idx = int(candidate["dialogue_index"]) - 1
                turn_idx = int(candidate["turn_index"]) - 1
                exchange = cache[patient_id][dialogue_idx]["conversation"][turn_idx]
                assert isinstance(exchange, dict)
                doctor = exchange["doctor"]
                patient = exchange["patient"]
                assert isinstance(doctor, str) and isinstance(patient, str)
            except (OSError, ValueError, KeyError, IndexError, AssertionError, TypeError) as e:
                missing.append(f"{patient_id} d{candidate.get('dialogue_index')} t{candidate.get('turn_index')}: {e}")
                continue

            rows.append({
                "patient_id": patient_id,
                "icd_code": candidate.get("icd_code", ""),
                "diagnosis": candidate.get("diagnosis", ""),
                "dialogue_index": candidate["dialogue_index"],
                "turn_index": candidate["turn_index"],
                "matched_terms": candidate.get("matches", ""),
                "denial_cue_nearby": candidate.get("denial_cue_nearby", ""),
                "doctor_question": doctor,
                "patient_response": patient,
                "manual_label": "",
                "evidence_excerpt": "",
                "review_notes": "",
                "safety_flag": "",
            })

    rows.sort(key=lambda r: (int(r["patient_id"].split("_")[-1]),
                             int(r["dialogue_index"]), int(r["turn_index"])))
    def save(path, selected):
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(selected)

    save(out / "review_all_candidates.csv", rows)
    first_per_patient = {}
    for row in rows:
        first_per_patient.setdefault(row["patient_id"], row)
    save(out / "review_first_per_patient.csv", list(first_per_patient.values()))
    (out / "LABELING_GUIDE.md").write_text(LABEL_GUIDE, encoding="utf-8")
    report = {
        "candidate_responses": len(rows),
        "patients": len(first_per_patient),
        "dialogues_with_candidates": len({(r["patient_id"], r["dialogue_index"]) for r in rows}),
        "missing_rows": len(missing),
        "missing_examples": missing[:10],
        "note": "These are manual-review candidates, NOT confirmed hallucinations."
    }
    (out / "review_summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print("Output:", out.resolve())

if __name__ == "__main__":
    main()
