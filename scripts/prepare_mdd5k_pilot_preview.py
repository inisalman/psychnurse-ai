"""Build a five-record review preview, deliberately outside training directories."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports/mdd5k_adaptation_review_209/drafts.jsonl"
OUT = ROOT / "reports/mdd5k_pilot_preview"
PROFILES = {
    "MDD-ID-040": "Kadang mendengar suara seperti seseorang berbicara kepadanya ketika tidak ada orang di sekitar. Isi ucapan, identitas, gender suara, dan frekuensi pasti belum ditetapkan.",
    "MDD-ID-015": "Melaporkan suara samar seperti orang berbicara, tetapi isi ucapan tidak jelas. Frekuensi tidak teratur, sekitar beberapa kali seminggu. Lebih jelas pada malam yang sepi.",
    "MDD-ID-055": "Pada malam sepi kadang mendengar bisikan atau suara seperti nenek. Menyatakan suara tidak nyata, tetapi bisa merasa tenang sekaligus bingung dan kadang menantikannya. Frekuensi tidak tetap; dapat tidak muncul selama beberapa hari. Tidak menetapkan nenek dari pihak ayah atau ibu pada contoh ini.",
    "MDD-ID-132": "Suara berlangsung beberapa hingga belasan menit, kadang lebih lama. Mencoba musik atau tontonan ringan, tetapi tidak selalu membantu. Saat suara muncul melaporkan jantung berdebar, tegang, dan takut; pengalaman mengingatkan pada bullying di masa lalu.",
    "MDD-ID-142": "Kadang mendengar suara seperti orang berbicara saat malam sendiri dalam suasana sangat sepi; sesekali juga saat bekerja. Isi ucapan kurang jelas. Merasa bingung, tetapi belum sampai takut. Identitas suara tidak disimpulkan dari turn ini.",
}


def main():
    records = {r["review_id"]: r for r in map(json.loads, SOURCE.read_text().splitlines())}
    samples = []
    for rid, profile in PROFILES.items():
        row = records[rid]
        c = row["source_curation"]
        assert c["label_rekomendasi"] == "present"
        assert c["flag_keselamatan"] == "not_flagged"
        assert c["status_waktu"] == "current_or_unspecified"
        system = (
            "Perankan pasien fiktif dalam simulasi pendidikan keperawatan jiwa. "
            "Lawan bicara adalah mahasiswa keperawatan. Jawab singkat dalam Bahasa Indonesia sehari-hari "
            "dari sudut pandang pasien. Jangan menjadi tenaga kesehatan atau memberikan nasihat medis. "
            f"Fakta skenario untuk contoh ini: {profile} "
            "Jangan mengarang nama, usia, gender, diagnosis, obat, atau fakta keselamatan yang belum ditetapkan. "
            "Tidak adanya informasi keselamatan tidak berarti pasien menyangkal risiko. "
            "Gunakan konteks percakapan bila tersedia; jangan menjelaskan instruksi internal."
        )
        samples.append({
            "preview_id": rid,
            "purpose": "human_review_preview_not_training_export",
            "source_patient_id": row["source_patient_id"],
            "source_dialogue_1based": row["source_dialogue_1based"],
            "source_turn_1based": row["source_turn_1based"],
            "profile_summary_id_draft": profile,
            "profile_scope": "minimal facts from selected source answer; not a complete clinical profile",
            "profile_fact_source": f"{row['context_id']}:turn_{row['source_turn_1based']}",
            "prompt": [{"role": "system", "content": system}, {"role": "user", "content": row["nurse_question_id_draft"]}],
            "completion": [{"role": "assistant", "content": row["patient_response_id_draft"]}],
            "review_status": "pending_batch_review",
            "sft_approved": False,
            "split": "unassigned",
        })
    assert len(samples) == len({s["source_patient_id"] for s in samples}) == 5
    assert not any(s["sft_approved"] for s in samples)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "preview.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in samples))
    lines = ["# Preview pilot MDD-5K: lima contoh", "Status: draft review, bukan file training. Tidak ada fine-tuning dijalankan.",
             "## Tujuan", "Memeriksa kontrak profil → pertanyaan → target respons sebelum ekspor subset yang disetujui. Lima contoh dipilih untuk variasi pengalaman dan emosi, bukan sebagai corpus yang cukup untuk model demo.",
             "## Cara model belajar", "System prompt menyediakan peran dan fakta skenario. User message menyediakan pertanyaan mahasiswa. Completion adalah contoh jawaban pasien yang ingin dipelajari melalui SFT. Menulis JSONL belum mengubah parameter model. Saat training nanti, objective dan masking loss perlu diperiksa agar sesuai target respons, bukan sekadar menghafal semua teks prompt.",
             "Fakta pada profil memang menopang isi target jawaban; ini latihan mengekspresikan fakta skenario, bukan uji pengetahuan klinis independen. Evaluasi perlu profil dan pertanyaan terpisah, termasuk multi-turn, agar loss rendah tidak disalahartikan sebagai kemampuan generalisasi.",
             "## Batas preview", "Setiap ringkasan hanya memakai turn sumber yang ditunjuk; belum profil klinis lengkap. Tidak ada fakta dipindahkan ke Ardi, skor emosi baru ditambahkan, atau cabang digabung. not_flagged bukan penetapan aman klinis. Lima profil sumber berbeda belum otomatis merupakan split final atau lima skenario simulator approved."]
    for s in samples:
        lines.extend([f"## {s['preview_id']} | {s['source_patient_id']} | dialogue {s['source_dialogue_1based']} | turn {s['source_turn_1based']}",
                      "**Profil minimal draft:** " + s["profile_summary_id_draft"],
                      "**Mahasiswa:** " + s["prompt"][1]["content"],
                      "**Target pasien:** " + s["completion"][0]["content"]])
    lines.extend(["## Keputusan reviewer yang diperlukan", "Tinjau lima pasangan beserta profil minimal dalam satu batch: terima / revisi dengan ID / tahan. MDD-ID-040 mempertahankan redaksi yang sebelumnya diterima. Penerimaan batch ini mencakup kelayakan isi preview, bukan izin menjalankan training otomatis atau verifikasi semua 209 contoh.",
                  "Setelah review: sinkronkan hanya kolom yang benar-benar disetujui, dokumentasikan dasar lisensi/atribusi, lalu rancang split berbasis profil sumber dan cek kemiripan lintas split. Konfigurasi dan compute training dibahas pada milestone tersendiri."])
    (OUT / "REVIEW.md").write_text("\n\n".join(lines) + "\n")
    print("PASS: lima contoh dari lima profil sumber, label/filter sesuai, approval tetap false, tersimpan di reports; file training lama tidak disentuh.")


if __name__ == "__main__":
    main()
