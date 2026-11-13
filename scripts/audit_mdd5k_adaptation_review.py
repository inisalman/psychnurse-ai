"""Read-only QA of adaptation drafts; similarity flags are not clinical decisions."""

import collections
import difflib
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "reports/mdd5k_adaptation_review_209"


def normalize(text):
    return re.sub(r"[^\w]+", " ", text.casefold()).strip()


def main():
    path = BASE / "drafts.jsonl"
    records = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(records) == len({r["review_id"] for r in records}) == 209
    assert all(not r["sft_approved"] for r in records)
    assert all(r["nurse_question_id_draft"].strip() and r["patient_response_id_draft"].strip() for r in records)
    pairs = []
    for index, left in enumerate(records):
        for right in records[index + 1:]:
            source = difflib.SequenceMatcher(None, normalize(left["source_answer_zh"]), normalize(right["source_answer_zh"]), autojunk=False).ratio()
            draft = difflib.SequenceMatcher(None, normalize(left["patient_response_id_draft"]), normalize(right["patient_response_id_draft"]), autojunk=False).ratio()
            if max(source, draft) >= 0.85:
                pairs.append({
                    "left": left["review_id"], "right": right["review_id"],
                    "source_character_similarity": round(source, 4),
                    "draft_character_similarity": round(draft, 4),
                    "same_source_profile": left["source_patient_id"] == right["source_patient_id"],
                    "same_source_branch": left["context_id"] == right["context_id"],
                    "decision": "candidate_for_review_not_automatic_removal",
                })
    priorities = collections.defaultdict(list)
    for r in records:
        c = r["source_curation"]
        if c["flag_keselamatan"] != "not_flagged":
            priority = "A: review sensitif"
        elif c["label_rekomendasi"] == "ambiguous" or c["status_waktu"] != "current_or_unspecified":
            priority = "B: makna atau waktu belum jelas"
        elif c["label_rekomendasi"] != "present":
            priority = "C: contoh pembeda atau konteks"
        else:
            priority = "D: lanjut review konteks dan terjemahan"
        priorities[priority].append(r["review_id"])
    report = {
        "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "rows": len(records), "threshold": 0.85,
        "method": "difflib character similarity on normalized source/draft answers, not semantic similarity",
        "candidate_pairs": pairs,
        "exclusive_review_priorities": dict(sorted(priorities.items())),
        "sft_approved": 0,
        "split_status": "not_created_pending_review_and_source_profile_grouping",
    }
    (BASE / "qa_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# QA draft adaptasi MDD-5K",
        "Status: pemeriksaan teknis draft; tidak memberikan approval klinis atau SFT.",
        "## Hasil",
        f"209 ID unik dan pasangan adaptasi terisi. Ditemukan {len(pairs)} pasangan kandidat kemiripan teks dengan ambang 0,85 pada respons sumber atau adaptasi.",
        "Kemiripan dihitung dari urutan karakter dengan difflib, bukan makna klinis. Kalimat penyangkalan pendek dapat mirip secara wajar; tidak ada baris dihapus otomatis. Parafrasa dengan makna sama tetapi kata berbeda bisa lolos dari pemeriksaan ini.",
        "## Kelompok review",
    ]
    for name, ids in sorted(priorities.items()):
        lines.extend([f"### {name}: {len(ids)} entri", ", ".join(ids)])
    lines.extend([
        "Kelompok ini saling eksklusif berdasarkan urutan prioritas, bukan label kelayakan. Kelompok D belum otomatis siap training. Label kurasi, izin penggunaan, dan kolom approval tetap tidak berubah.",
        "## Kandidat kemiripan",
        "| Kiri | Kanan | Sumber | Adaptasi | Profil sama | Cabang sama |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for p in sorted(pairs, key=lambda x: max(x["source_character_similarity"], x["draft_character_similarity"]), reverse=True):
        lines.append(f"| {p['left']} | {p['right']} | {p['source_character_similarity']:.3f} | {p['draft_character_similarity']:.3f} | {p['same_source_profile']} | {p['same_source_branch']} |")
    lines.extend([
        "## Keputusan sebelum split",
        "Gunakan source_patient_id sebagai kelompok split agar cabang serta turunannya tidak tersebar ke training dan evaluasi. Jangan split acak per baris. Pasangan mirip lintas profil perlu review tambahan meskipun split per profil sudah diterapkan.",
        "Dua profil fiktif evaluasi simulator harus tetap terpisah dari training. Pemisahan tersebut berbeda dari split berdasarkan profil sumber MDD-5K; keduanya diperlukan. Belum ada split final dibuat.",
        "## Langkah berikutnya",
        "Review redaksi dan konteks secara batch, dokumentasikan izin sumber, lalu susun profil yang disetujui sebelum ekspor SFT. Fondasi literatur dapat dikerjakan sebagai milestone berikutnya untuk mendukung perilaku dan SP; paket adaptasi ini sendiri belum menyediakan evidence SP1–SP4.",
    ])
    (BASE / "QA_SUMMARY.md").write_text("\n\n".join(lines) + "\n")
    print(json.dumps({"rows": len(records), "similarity_candidate_pairs": len(pairs), "priority_counts": {k: len(v) for k, v in sorted(priorities.items())}, "approved_for_sft": 0}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
