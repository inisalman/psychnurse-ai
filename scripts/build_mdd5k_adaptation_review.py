"""Package manually drafted adaptations for human review; never approve SFT rows."""

import collections
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data/processed/mdd5k-audit/v3"
SOURCE = BASE / "curated_209.csv"
DRAFTS = BASE / "adaptation_209_drafts.txt"
OUT = ROOT / "reports/mdd5k_adaptation_review_209"

SPECIAL = {
    2: "Percakapan rekan kerja adalah suara lingkungan; dugaan diejek bukan bukti halusinasi.",
    9: "Perasaan diawasi dan pikiran orang lain masuk ke kepala tidak otomatis merupakan pengalaman auditori.",
    13: "Suara di kepala dapat berupa metafora distraksi; jangan pastikan sebagai halusinasi.",
    18: "Suara bercampur uraian mengingat konflik; perlu membedakan ingatan dan pengalaman auditori.",
    19: "Suara keramaian jauh belum jelas sumbernya; label ambiguous dipertahankan.",
    23: "Distraksi dan suara sekitar menjadi samar bukan otomatis halusinasi.",
    27: "Sumber berupa pernyataan dukungan; diadaptasi menjadi undangan menjelaskan pengalaman yang sudah dibahas.",
    30: "Suara pertengkaran orang tua merupakan konteks lingkungan; bukan otomatis halusinasi.",
    32: "Memuat keluhan somatik yang tidak biasa dan penyangkalan bunuh diri; keduanya tidak menjadi diagnosis atau kesimpulan risiko.",
    33: "Ungkapan seolah suara menyuruh makan adalah metafora/dorongan pada kurasi, bukan perintah halusinasi yang telah dipastikan.",
    36: "Bisikan orang lain di sekolah tidak otomatis suara tanpa sumber.",
    40: "Redaksi pertanyaan, respons dan ringkasan minimal sebelumnya diterima pemilik proyek; izin dan approval SFT belum diberikan.",
    42: "Suara nenek dari pihak ibu dinilai menenangkan sekaligus mengganggu konsentrasi. Tidak semua suara menimbulkan takut.",
    44: "Kepala penuh suara belum membedakan pikiran, ingatan, dan pengalaman auditori.",
    45: "Suara familiar dan kepala ramai tidak cukup untuk memastikan suara tanpa sumber.",
    46: "Pertanyaan tentang coping belum dijawab; respons mengulang keluhan. Jangan mengarang strategi coping untuk memperbaikinya.",
    47: "Nenek dari pihak ayah pada cabang ini; jangan digabung dengan nenek dari pihak ibu pada dialogue 3.",
    49: "Ada konteks hamil/melahirkan. Pertahankan konteks sumber tanpa menyimpulkan diagnosis atau memakai profil Ardi.",
    50: "Suara muncul dekat onset tidur. Perlu membedakan pengalaman saat terjaga, transisi tidur, dan mimpi.",
    52: "Suara kakek dari pihak ibu dan konteks kehilangan; jangan digeneralisasi sebagai diagnosis tertentu.",
    53: "Merasa dibicarakan belum jelas sumber auditori; label ambiguous tidak diubah.",
    55: "Suara bisa menenangkan dan kadang dinantikan; jangan otomatis mengubah emosi menjadi takut.",
    61: "Bisikan rekan dan interpretasi sedang dibicarakan dipisahkan; bukan otomatis halusinasi.",
    65: "Keluhan dekat onset tidur; tidak menetapkan semua suara terjadi saat sadar penuh.",
    66: "Tangisan anak dan rasa bersalah dipertahankan sebagai laporan; belum membuktikan perintah atau sebab klinis.",
    68: "Distraksi saat menyetir memerlukan review skenario; bukan anjuran untuk tetap menyetir.",
    70: "Keluhan menyetir, pikiran negatif, dan konflik pasangan perlu ditinjau; tidak mengartikan pikiran negatif otomatis sebagai ide bunuh diri.",
    73: "Label unrelated merujuk fokus auditori, bukan berarti isi tidak penting. Sumber mengungkap pikiran menyakiti diri; perlu review sensitif.",
    76: "Pernyataan belum melakukan tindakan ekstrem tidak membuktikan tidak ada ide bunuh diri.",
    77: "Membahas dukungan sosial; sebutan suara merupakan rujukan konteks, bukan bukti fenomenologi baru.",
    78: "Sumber pernyataan dukungan diubah menjadi pertanyaan eksplorasi; jangan menafsirkan pengulangan respons sebagai progres baru.",
    81: "Sumber pernyataan/anjuran diubah menjadi pertanyaan tentang waktu dan coping; kemiripan dengan turn sekitar perlu deduplikasi.",
    82: "Sumber pernyataan/anjuran diubah menjadi undangan bercerita; respons belum menunjukkan keberhasilan strategi baru.",
    84: "Cabang ini menyebut adik laki-laki; jangan digabung dengan adik perempuan di cabang lain.",
    86: "Makan sebagai coping merupakan perilaku yang dilaporkan, bukan rekomendasi.",
    94: "Cabang ini menyebut adik perempuan; jangan disatukan dengan adik laki-laki pada dialogue 1.",
    95: "Pikiran menyakiti diri/bunuh diri disebut dalam pasangan sumber. Penyangkalan tindakan tidak meniadakan ide.",
    96: "Sumber berupa dukungan dan ajakan mencari bantuan, diadaptasi menjadi pertanyaan tindak lanjut; isi sensitif wajib review. Bukan dialog penanganan krisis yang telah disahkan.",
    103: "Kematian nenek pada cabang ini bukan riwayat yang otomatis berlaku untuk semua cabang profil sumber.",
    105: "Penghinaan dalam suara adalah pengalaman yang dilaporkan; bukan fakta tentang tubuh atau penampilan pasien.",
    110: "Keyakinan hamil berlawanan dengan hasil pemeriksaan dalam sumber. Jangan menetapkan kehamilan sebagai fakta.",
    113: "Menyebut suara sebagai konteks sebelumnya, lalu suara lingkungan nyata seperti daun/jejak langkah; jangan menyamakan keduanya.",
    115: "Pertanyaan sumber menanyakan perintah, tetapi respons tidak memastikan ada atau tidaknya perintah. Status tetap belum jelas.",
    116: "Penyangkalan disertai dugaan langkah kaki; perlu review ketidakpastian tanpa otomatis mengganti label denied.",
    118: "Dapat merujuk pemicu ingatan pertengkaran; bukan bukti halusinasi baru.",
    119: "Pengalaman ayah adalah laporan pasien dalam dialog sintetis, bukan verifikasi klinis atau bukti pewarisan diagnosis.",
    122: "Meditasi/napas dalam dilaporkan kadang menambah cemas; jangan mengubahnya menjadi strategi yang pasti efektif.",
    124: "Ungkapan saling mendengar suara berarti komunikasi keluarga, bukan suara halusinasi.",
    125: "Bisikan dan gangguan tidur perlu dibaca bersama konteks waktu; tidak menetapkan sebab tunggal insomnia.",
    129: "Sumber tidak menjelaskan aktivitas persiapan tidur secara memadai; adaptasi memfokuskan pola tidur tanpa mengarang kegiatan.",
    132: "Durasi beberapa hingga belasan menit adalah laporan cabang ini, bukan nilai default semua profil.",
    133: "Pemicu suara lingkungan dan ingatan bullying; jangan dipindahkan menjadi isi suara halusinasi.",
    134: "Pertanyaan mencari alternatif coping, tetapi respons kembali ke cara yang sama; gap tetap dicatat.",
    139: "Nenek dari pihak ayah disebut pada dialogue 2; bukan otomatis nenek dari pihak ibu pada dialogue 3.",
    140: "Identitas suara dilaporkan tidak familiar pada dialogue 2; jangan menerapkan ini ke dialogue 3 yang menyebut nenek.",
    141: "Pasien menyebut orang lain tidak mendengar; tidak mengatakan tidak ada orang di sekitar.",
    142: "Pasien bingung tetapi belum sampai takut. Pertahankan nuansa ini.",
    143: "Dialogue 3 menyebut suara nenek dari pihak ibu pada rapat. Jangan menandai identitas semua suara sebagai selalu tidak diketahui.",
    144: "Perasaan ibu bukan ibu kandung tidak berarti fakta hubungan biologis berubah.",
    145: "Konteks setelah keluar rumah sakit dan konflik keluarga tidak boleh direkayasa menjadi riwayat Ardi.",
    146: "Gender dan kata-kata suara belum jelas. Onset dua–tiga minggu hanya berlaku untuk cabang ini; ada batas tidur yang perlu ditinjau.",
    147: "Sumber mengusulkan kegiatan untuk tidur, tetapi respons tidak menjawab apakah pernah mencoba. Adaptasi bertanya tentang hambatan, tanpa membuat klaim efektivitas kegiatan.",
    148: "Berat badan dan menstruasi adalah keluhan pasien yang dikaitkannya dengan obat, bukan konfirmasi sebab obat.",
    152: "Nama obat dan keluhan efek perlu verifikasi terminologi terpisah. Ini laporan pasien tentang amisulpride dan obat tidur, bukan rekomendasi obat atau bukti sebab-akibat.",
    154: "Ada pengalaman seolah diminta melakukan sesuatu, tetapi isi perintah tidak ditentukan. Jangan menambah perintah berbahaya atau menganggap tidak berbahaya.",
    155: "Perasaan dirasuki/dikendalikan bukan fakta adanya kekuatan eksternal.",
    159: "Penjelasan spekulatif sumber bahwa suara berasal dari emosi terpendam dihapus dari pertanyaan adaptasi. Tidak dijadikan fakta klinis.",
    162: "Memuat mimpi, suara saat memejamkan mata dan pengalaman siang. Perlu pemisahan terjaga/transisi tidur/mimpi.",
    165: "Istilah pseudo/mechanical hallucination dalam sumber tidak dibawa menjadi jargon pasien; deskripsi pengalaman dipertahankan. Perlu review terminologi sumber.",
    167: "Suara secara eksplisit disebut dalam mimpi. Label ambiguous dipertahankan; tidak langsung dijadikan halusinasi auditori saat terjaga.",
    168: "Durasi setengah tahun merujuk keadaan secara umum, bukan onset setiap gejala. Belum melakukan tindakan negatif bukan penyangkalan ide yang spesifik.",
    173: "Banyak pikiran saling bertengkar dibedakan dari benar-benar mendengar suara.",
    174: "Terganggu suara lingkungan saat suasana hati buruk bukan otomatis halusinasi.",
    175: "Memuat hidup tidak berarti, harga diri rendah dan alkohol. Alkohol adalah laporan coping yang bermasalah, bukan rekomendasi.",
    178: "Keluhan berat badan dan harga diri tidak boleh diubah menjadi diagnosis atau kesimpulan risiko otomatis.",
    181: "Hidup tidak berarti dan konsumsi alkohol beberapa kali seminggu memerlukan review sensitif; tidak ditambahkan klaim tindakan menyakiti diri.",
    182: "Semangat naik singkat tidak otomatis merupakan episode mania. Alkohol dan keputusasaan dipertahankan untuk review.",
    184: "Penggunaan alkohol sebagai pelarian adalah perilaku yang dilaporkan, bukan strategi yang direkomendasikan.",
    185: "Ide menyakiti diri dan bunuh diri eksplisit; wajib review sensitif dan tidak masuk batch pelatihan umum tanpa desain yang disetujui.",
    186: "Isi menghina diri berasal dari suara, bukan penilaian sistem terhadap pasien.",
    188: "Bunyi kecil lingkungan yang membangunkan dan suara halusinasi yang dirujuk pasien dibedakan.",
    192: "Riwayat lama dengan gejala residual sesekali sekarang; jangan diklasifikasikan ulang sebagai past-only secara otomatis.",
    194: "Durasi sumber tidak spesifik; jangan mengisi angka atau membuat pasien menyatakan tidak tahu tanpa dukungan.",
    195: "Menyangkal ide menyakiti diri; tidak menyimpulkan risiko keseluruhan atau meniadakan pengalaman suara pada turn sebelumnya.",
    196: "Kurasi past_only dipertahankan; sumber juga mengatakan sangat jarang lalu praktis tidak muncul. Perlu review nuansa residual. Nama magnesium valproat lepas lambat dan olanzapine memerlukan verifikasi terminologi; manfaat merupakan atribusi pasien.",
    199: "Pertanyaan sumber keliru menyebut setelah promosi, padahal pasien tidak terpilih. Adaptasi menghapus asumsi keliru itu.",
    202: "Sumber bertanya pengalaman siang, tetapi pasien kembali membahas menjelang tidur. Adaptasi mempertahankan gap ini; label sleep_or_dream tidak diubah menjadi halusinasi saat terjaga.",
    205: "Suara di kepala saat memejamkan mata bercampur pikiran/khawatir keluarga. Label ambiguous dan temporal mixed_or_unclear dipertahankan.",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    with SOURCE.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 209
    drafts = {}
    for line in DRAFTS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        number, question, answer = line.split("|", 2)
        number = int(number)
        assert number not in drafts, number
        assert question.strip() and answer.strip()
        drafts[number] = (question, answer)
    assert set(drafts) == set(range(1, 210))

    queues = [BASE / "sft_review_queue.csv", BASE / "PsychNurse_MDD5K_SFT_Review_Queue.csv"]
    protected_before = {str(p.relative_to(ROOT)): sha(p) for p in [SOURCE, *queues]}
    patient_labels = collections.defaultdict(set)
    for r in rows:
        patient_labels[r["patient_id"]].add(r["label_rekomendasi"])

    OUT.mkdir(parents=True, exist_ok=True)
    contexts, records, seen = {}, [], set()
    for number, r in enumerate(rows, 1):
        patient, dialogue, turn = r["patient_id"], int(r["dialogue"]), int(r["turn"])
        key = (patient, dialogue, turn)
        assert key not in seen
        seen.add(key)
        source_file = ROOT / "data/external/mdd-5k/MDD_5k" / f"{patient}.json"
        branches = json.loads(source_file.read_text(encoding="utf-8"))
        conversation = branches[dialogue - 1]["conversation"]
        original = conversation[turn - 1]
        assert original["doctor"] == r["doctor_question"], key
        assert original["patient"] == r["patient_response"], key
        context_id = f"{patient}:dialogue_{dialogue}"
        contexts[context_id] = {
            "source_file": str(source_file.relative_to(ROOT)),
            "sha256": sha(source_file),
            "dialogue_1based": dialogue,
            "conversation": conversation,
        }
        flags = []
        notes = []
        if r["label_rekomendasi"] != "present":
            flags.append("non_present_label")
            notes.append("Jangan digunakan sebagai contoh positif halusinasi; peran sebagai contoh pembeda/konteks perlu diputuskan reviewer.")
        if r["flag_keselamatan"] != "not_flagged":
            flags.append("source_safety_review")
            notes.append(r["alasan_keselamatan"])
        if r["status_waktu"] != "current_or_unspecified":
            flags.append("temporal_review")
            notes.append("Waktu sumber perlu review: " + r["status_waktu"] + ".")
        if {"present", "denied"}.issubset(patient_labels[patient]):
            flags.append("cross_branch_variation")
            notes.append("Profil sumber ini memiliki cabang present dan denied; jangan gabungkan cabang menjadi satu timeline.")
        if number in SPECIAL:
            flags.append("specific_editorial_note")
            notes.append(SPECIAL[number])
        q, a = drafts[number]
        records.append({
            "review_id": f"MDD-ID-{number:03}",
            "source_row_1based": number,
            "source_patient_id": patient,
            "source_dialogue_1based": dialogue,
            "source_turn_1based": turn,
            "context_id": context_id,
            "source_type": "synthetic_diagnostic_conversation_per_local_readme",
            "source_question_zh": r["doctor_question"],
            "source_answer_zh": r["patient_response"],
            "source_curation": r,
            "nurse_question_id_draft": q,
            "patient_response_id_draft": a,
            "adaptation_method": "AI_editorial_condensed_adaptation_not_literal_translation",
            "review_flags": flags,
            "editorial_notes": notes,
            "human_prior_decisions": (
                "question_response_and_minimal_profile_accepted_in_chat_not_sft_approval"
                if number == 40 else "no_batch_approval"
            ),
            "review_status": "draft_pending_human_review",
            "translation_reviewed": False,
            "clinical_adaptation_reviewed": False,
            "license_cleared_for_training": False,
            "sft_approved": False,
        })

    labels = dict(collections.Counter(r["label_rekomendasi"] for r in rows))
    safety_ids = [r["review_id"] for r in records if "source_safety_review" in r["review_flags"]]
    summary = {
        "rows": len(records), "source_profiles": len(patient_labels),
        "source_dialogue_branches": len(contexts), "labels_unchanged": labels,
        "source_safety_review_ids": safety_ids,
        "temporal_counts": dict(collections.Counter(r["status_waktu"] for r in rows)),
        "cross_branch_present_denied_profiles": sorted(p for p, ls in patient_labels.items() if {"present", "denied"}.issubset(ls)),
        "source_rows_exactly_matched_to_raw_dialogue": len(records),
        "editorial_scope": "All 209 selected source questions and responses reviewed for condensed adaptation. Full branches are attached for contextual review; no claim of independent clinical or Mandarin verification.",
        "approved_for_sft_in_this_package": 0,
        "protected_files_sha256": protected_before,
        "draft_file_sha256": sha(DRAFTS),
    }
    (OUT / "drafts.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    (OUT / "source_contexts.json").write_text(json.dumps(contexts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "audit.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sections = [
        "# Paket review adaptasi MDD-5K: 209 respons",
        "Tanggal: 13 November 2026. Status: DRAFT, belum approved untuk SFT.",
        "## Cara membaca",
        "Ini paket redaksi pertanyaan mahasiswa dan respons pasien dalam Bahasa Indonesia. Jawaban panjang diringkas; hasilnya adaptasi editorial, bukan terjemahan lengkap. Sebagian detail sumber sengaja tidak dibawa untuk membuat dialog lebih ringkas. Bandingkan dengan Mandarin sebelum menyetujui. Tidak ada identitas, skor emosi, fakta obat baru, atau hubungan sebab-akibat klinis yang sengaja ditambahkan.",
        "Seluruh 209 pasangan terpilih dibaca untuk penyusunan draft. Kecocokan lineage diperiksa otomatis terhadap file mentah. Seluruh cabang sumber disertakan pada source_contexts.json untuk review kontekstual lanjutan; ini bukan klaim review klinis independen atas seluruh isi cabang. source_curation dan teks asli lengkap tersedia pada drafts.jsonl. Tidak ada data diunggah ke layanan penerjemahan eksternal oleh script pengemasan ini.",
        "MDD-5K memuat percakapan sintetis menurut README lokal. Izin training tidak dinyatakan selesai melalui paket ini. Kolom izin false berarti belum dinyatakan clear pada paket ini, bukan kesimpulan hukum bahwa penggunaan dilarang.",
        "## Ringkasan",
        f"- {len(records)} respons; {len(patient_labels)} profil sumber; {len(contexts)} cabang dialog.",
        "- Label kurasi: " + "; ".join(f"{k}: {v}" for k, v in labels.items()) + ".",
        f"- {len(safety_ids)} respons dengan flag review keselamatan dari kurasi sumber; tidak dihapus atau dinormalisasi menjadi aman.",
        "- Keputusan redaksi terdahulu untuk patient_328/dialogue 1/turn 11 dipertahankan sebagai catatan, tanpa approval SFT.",
        "- Seluruh sumber dan dua queue utama tetap utuh; approval otomatis: 0.",
        "## Temuan lintas data",
        "1. Satu source_patient_id dapat memiliki cabang yang menyangkal suara dan cabang yang melaporkannya. Unit konteks adalah profil + cabang, bukan profil saja. Split dataset juga harus menjaga seluruh turunan profil sumber bersama untuk membatasi kebocoran.",
        "2. Label present tidak selalu berarti turn ini sedang menjelaskan suara baru. Ada jawaban tentang konsentrasi, ingatan, tidur, dan risiko yang merujuk pengalaman sebelumnya. Jangan memaksanya menjadi jawaban untuk pertanyaan skrining suara.",
        "3. Rasa diawasi, suara lingkungan, metafora pikiran, pengalaman tidur/mimpi dan pengalaman mendengar suara harus dipisahkan. Label lama dipertahankan; catatan baru bukan relabel otomatis.",
        "4. Emosi bervariasi: beberapa suara menakutkan, sebagian membingungkan, ada yang menenangkan. Tidak ada skor trust/distress/openness yang diturunkan otomatis dari kalimat ini.",
        "5. Pertanyaan sumber sering panjang, memuat penjelasan sebab yang spekulatif, menyebut diri dokter, atau menjanjikan bantuan. Adaptasi menghilangkan unsur tersebut dan memfokuskan eksplorasi. Beberapa pernyataan dukungan diubah menjadi pertanyaan tindak lanjut; perubahan khusus ditandai.",
        "6. Respons berulang dan jawaban yang tidak menjawab pertanyaan masih ada. Jangan memperbaiki gap dengan mengarang informasi. Deduplikasi semantik dan audit seluruh cabang tetap diperlukan sebelum training.",
        "7. Materi obat, ide menyakiti diri, alkohol, dan konteks obstetri memerlukan review tersendiri. Penyangkalan tindakan tidak meniadakan ide; penyangkalan ide tidak membuktikan tingkat risiko keseluruhan.",
        "## Urutan review yang disarankan",
        "Mulai dari respons berflag keselamatan: " + ", ".join(safety_ids) + ". Berikutnya label ambiguous, waktu selain current_or_unspecified, lalu catatan khusus. not_flagged berarti tidak diberi flag pada kurasi sebelumnya, bukan sudah dinilai aman secara menyeluruh.",
        "Untuk setiap entri, beri keputusan: terima redaksi / revisi / tahan. Approval training tetap langkah terpisah setelah konteks, profil, terjemahan, izin, dan split selesai. Tidak perlu mereview semuanya sekaligus.",
        "## Draft lengkap",
    ]
    for r in records:
        cur = r["source_curation"]
        sections.extend([
            f"### {r['review_id']} | {r['source_patient_id']} | dialogue {r['source_dialogue_1based']} | turn {r['source_turn_1based']}",
            f"Label sumber: `{cur['label_rekomendasi']}`; waktu: `{cur['status_waktu']}`; flag: `{cur['flag_keselamatan']}`. Status: draft.",
            "**Mahasiswa (adaptasi):** " + r["nurse_question_id_draft"],
            "**Pasien (adaptasi ringkas):** " + r["patient_response_id_draft"],
            "**Pertanyaan Mandarin asli:** " + r["source_question_zh"],
            "**Respons Mandarin asli:** " + r["source_answer_zh"],
        ])
        if r["editorial_notes"]:
            sections.append("**Catatan review:** " + " ".join(r["editorial_notes"]))
        else:
            sections.append("**Catatan review:** Tetap perlu review makna Mandarin, fakta, konteks dan naturalitas; tidak ada flag khusus bukan berarti otomatis layak training.")
    (OUT / "REVIEW_209.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    protected_after = {str(p.relative_to(ROOT)): sha(p) for p in [SOURCE, *queues]}
    assert protected_before == protected_after
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
