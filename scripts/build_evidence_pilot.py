"""Package the small, manually extracted literature pilot; approve nothing."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/evidence/pilot_v1"
SOURCES = [
    ("SRC-001", "Woods et al. (2015). Experiences of hearing voices: analysis of a novel phenomenological survey. Lancet Psychiatry, 2(4), 323–331.", "10.1016/S2215-0366(15)00006-1", "https://pubmed.ncbi.nlm.nih.gov/26360085/", "primary_mixed_methods_survey", "PubMed abstract and PMC indexed results/Table 4 retrieved; direct PMC open met browser challenge, not bypassed.", "CC BY stated in indexed PubMed record; exact licence version, exclusions and intended reuse need verification.", "Self-selected voice-hearing sample, n=153; varied clinical histories; not an Indonesian nursing intervention trial."),
    ("SRC-002", "NICE (2011). Service user experience in adult mental health: improving the experience of care for people using adult NHS mental health services. CG136.", None, "https://www.nice.org.uk/guidance/cg136/chapter/Recommendations", "official_guideline", "Official NICE indexed recommendation excerpts retrieved; direct open returned 403. Full-page verification pending.", "NICE rights and reuse conditions not verified; full text not ingested for training.", "UK adult mental health guidance; not evidence for fixed causal emotion transitions in a simulator."),
    ("SRC-003", "Martono, Julius (2020). Asuhan Keperawatan pada Tn. A dengan Gangguan Persepsi Sensori: Halusinasi Pendengaran di Ruang Belimbing RSKD Duren Sawit. KTI, STIKes Mitra Keluarga.", None, "https://repository.stikesmitrakeluarga.ac.id/repository/JULIUS%20MARTONO_201701077_KTI%20KEPERAWATAN_KEPERAWATAN%20JIWA_2020.pdf", "institutional_case_report", "Institutional PDF opened; theory/discussion SP passages inspected.", "Public access observed; no explicit redistribution/training permission established. Case narrative not ingested.", "Single case and secondary presentation of nursing methods; not national standard or controlled effectiveness evidence; internal numbering inconsistencies also observed."),
    ("SRC-004", "Suwastini, Pande Kadek (2022). Asuhan Keperawatan Jiwa pada Ny. M dengan Gangguan Persepsi Sensori: Halusinasi Pendengaran, Diagnosa Medis Skizofrenia Tak Terinci di Ruang Flamboyan Rumah Sakit Jiwa Menur Provinsi Jawa Timur. KIA, STIKES Hang Tuah Surabaya.", None, "https://repository.stikeshangtuah-sby.ac.id/id/eprint/956/1/KIA_HALUSINASI_PANDE_fix_FIX.pdf", "institutional_case_report", "Institutional PDF opened; theory and discussion SP passages inspected.", "Public access observed; no explicit redistribution/training permission established. Case narrative not ingested.", "Single case; SP discussion cites Keliat & Akemat (2009), original not retrieved. Describes local application rather than establishing general efficacy."),
]

ITEMS = [
    ("EV-001", "SRC-001", "Abstract findings; Table 4 characteristics", "Pengalaman suara memiliki karakter, isi, dan cara muncul yang beragam.", "Profil memerlukan atribut suara yang eksplisit.", "Gunakan variasi profil; jangan menetapkan satu bentuk suara universal.", "Hasil deskriptif sampel, bukan distribusi untuk mengacak profil Indonesia."),
    ("EV-002", "SRC-001", "Abstract findings; Table 4 emotions", "Responden melaporkan emosi negatif, positif, dan netral terhadap suara.", "Takut bukan satu-satunya respons emosional yang mungkin.", "Izinkan profil bingung, netral, atau merasa terhibur jika ditetapkan dan direview.", "Tidak menetapkan emosi setiap pasien atau probabilitas populasi."),
    ("EV-003", "SRC-001", "Abstract findings: thought-like/mixed voices", "Sebagian peserta menggambarkan pengalaman mirip pikiran atau campuran dengan suara auditori.", "Istilah suara di kepala perlu pengkajian makna.", "Tandai kandidat ambigu untuk review; jangan otomatis menolak atau memastikan halusinasi hanya dari frasa itu.", "Deskripsi subjektif bukan alat diagnosis maupun label otomatis."),
    ("EV-004", "SRC-001", "Abstract findings; Table 4 bodily effects", "Sensasi tubuh juga dilaporkan bersama pengalaman suara.", "Keluhan tubuh dapat menjadi bagian konteks pengalaman.", "Pisahkan fakta tubuh dari fakta suara dan tinjau keduanya per profil.", "Keterkaitan tidak membuktikan suara menyebabkan keluhan tubuh."),
    ("EV-005", "SRC-002", "Recommendations: indexed passage on trusting, supportive, empathic and non-judgemental relationships", "Pedoman menganjurkan waktu untuk membangun hubungan suportif, empatik, dan tidak menghakimi.", "Komunikasi dan hubungan merupakan bagian penting pengalaman pelayanan.", "Rancang respons pasien yang peka konteks hubungan, lalu review aturan tersebut.", "Tidak menentukan delta trust, ambang menutup diri, atau efek pasti satu ucapan."),
    ("EV-006", "SRC-002", "Recommendations; official QS14 statement 1 cross-reference to CG136 1.1.1/1.1.7/1.1.9", "NICE menekankan empati, martabat, dan penghormatan dalam layanan kesehatan jiwa.", "Perasaan pasien perlu diperlakukan dengan hormat.", "Masukkan contoh komunikasi menghormati dan merendahkan dalam evaluasi simulator.", "Rekomendasi normatif tidak membuktikan pemulihan hubungan dalam sejumlah giliran tertentu."),
    ("EV-007", "SRC-003", "PDF page 81 (1-based), printed p.66; discussion SP1 criteria", "Kriteria SP1 memuat pengkajian isi, frekuensi, waktu, pencetus, perasaan, respons, dan upaya menghadapi suara.", "Pengkajian memerlukan beberapa dimensi, bukan sekadar ada/tidaknya suara.", "Tambahkan field skenario dan contoh pengkajian per dimensi.", "Penyajian KTI perlu dibandingkan dengan rujukan asal; bukan bukti efektivitas."),
    ("EV-008", "SRC-003", "PDF page 81 (1-based), printed p.66; SP sequence", "Urutan yang ditulis: SP1 menghardik, SP2 obat, SP3 bercakap-cakap, SP4 aktivitas.", "Ada rujukan institusional yang sesuai pemetaan PRD saat ini.", "Catat sebagai varian urutan A, dengan sumber dan versi.", "Bukan standar nasional; penomoran pada bagian lain dokumen tidak selalu konsisten."),
    ("EV-009", "SRC-004", "PDF page 50 (1-based), printed p.36; implementation SP1", "SP1 mencakup pengenalan pengalaman suara dan latihan menghardik.", "SP1 dalam dokumen menggabungkan pengkajian dan latihan coping.", "Sediakan tahap pengkajian sebelum latihan SP1; respons latihan tetap tergantung profil.", "Tidak menyimpulkan teknik pasti berhasil atau suara langsung hilang."),
    ("EV-010", "SRC-004", "PDF page 114 (1-based), printed p.94; SP2–SP4 discussion", "Urutan dokumen ini: SP2 bercakap-cakap, SP3 kegiatan, SP4 penggunaan obat teratur.", "Penomoran SP2–SP4 berbeda dari SRC-003.", "Pisahkan identitas keterampilan dari nomor SP; pilih pemetaan kurikulum secara eksplisit setelah review.", "Rujukan asal Keliat & Akemat (2009) belum diverifikasi; PRD tidak diubah otomatis."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sources = []
    for sid, citation, doi, url, kind, access, rights, limitations in SOURCES:
        sources.append(dict(source_id=sid, citation=citation, doi=doi, url=url,
                            source_type=kind, retrieved_on="2026-11-13", access_observation=access,
                            rights_observation=rights, limitations=limitations,
                            review_status="pending_human_review", training_permission="not_cleared",
                            full_text_training_ingested=False))
    evidence = []
    for eid, sid, location, finding, interpretation, proposal, limitation in ITEMS:
        evidence.append(dict(evidence_id=eid, source_ids=[sid], source_location=location,
                             finding_paraphrase_id=finding, clinical_interpretation_draft=interpretation,
                             simulation_proposal=proposal, uncertainty=limitation,
                             extraction_confidence="provisional_pending_source_and_human_review",
                             review_status="pending_human_review", approved_for_generation=False))
    assert len({s["source_id"] for s in sources}) == 4
    assert len({e["evidence_id"] for e in evidence}) == 10
    assert all(set(e["source_ids"]) <= {s["source_id"] for s in sources} for e in evidence)
    assert all(not e["approved_for_generation"] for e in evidence)
    verification_path = OUT / "source_verification.json"
    if verification_path.exists():
        verification = json.loads(verification_path.read_text())
        for source in sources:
            source["verification_update"] = verification["sources"].get(source["source_id"], {})
        for item in evidence:
            policies = [verification["sources"].get(sid, {}).get("generation_policy") for sid in item["source_ids"]]
            if "exclude_pending_permission" in policies:
                item["review_status"] = "on_hold_permission"
                item["generation_exclusion_reason"] = "NICE intended-use permission not confirmed; retain only as research audit note."
    (OUT / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n")
    (OUT / "evidence.jsonl").write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in evidence))
    lines = ["# Evidence pilot PsychNurse AI", "Tanggal: 13 November 2026. Status: draft untuk review pemilik proyek.",
             "## Tujuan belajar", "Membedakan temuan sumber, interpretasi klinis, dan usulan aturan simulasi. Empat sumber dan sepuluh item ini belum menjadi knowledge base approved dan belum dipakai menghasilkan data training.",
             "## Cara memperoleh sumber", "Pencarian web dilakukan pada PubMed/PMC, NICE, dan repositori institusi. Ekstraksi pilot dilakukan manual dengan bantuan AI, bukan crawler atau pipeline API otomatis. CAPTCHA PMC tidak dilewati; halaman NICE gagal dibuka langsung. Keterbatasan akses dicatat; sebagian evidence mengandalkan cuplikan terindeks resmi. Dokumen penuh tidak disalin ke training, dan narasi pasien KTI tidak dipakai sebagai profil sintetis.",
             "## Sumber"]
    for s in sources:
        lines.extend([f"### {s['source_id']}", f"[{s['citation']}]({s['url']})", "Jenis: " + s["source_type"],
                      "Akses: " + s["access_observation"], "Izin: " + s["rights_observation"], "Keterbatasan: " + s["limitations"]])
    lines.extend(["## Evidence untuk review", "Semua temuan diparafrasakan secara singkat; usulan simulasi bukan kutipan maupun kesimpulan eksperimen sumber."])
    for e in evidence:
        lines.extend([f"### {e['evidence_id']} | {e['source_ids'][0]}", "Lokasi: " + e["source_location"],
                      "**Temuan:** " + e["finding_paraphrase_id"], "**Interpretasi draft:** " + e["clinical_interpretation_draft"],
                      "**Usulan simulasi:** " + e["simulation_proposal"], "**Batas bukti:** " + e["uncertainty"]])
    lines.extend(["## Temuan yang perlu keputusan", "Dua KTI berbeda dalam urutan SP2–SP4. PRD mempertahankan pemetaan saat ini sebagai rancangan, bukan klaim standar nasional. Konfirmasi kurikulum/rujukan asal sebelum membekukan konfigurasi SP. Pemisahan skill_id dari nomor SP merupakan usulan desain yang belum diimplementasikan.",
                  "## Belum didukung pilot ini", "Belum ada bukti spesifik tentang pasien menutup sesi setelah sejumlah ucapan tertentu, delta trust/distress/openness, kecepatan pemulihan setelah permintaan maaf, atau efektivitas klinis simulator. Semuanya tetap asumsi desain. Tidak ada klaim sepuluh item ini cukup untuk seluruh SP.",
                  "## Review berikutnya", "Reviewer memberi status terima/revisi/tahan pada tiap evidence, memilih pemetaan SP yang sesuai kurikulum, lalu menuntaskan akses/izin yang masih belum jelas sebelum generasi. Persetujuan isi tidak otomatis menyelesaikan izin sumber. Tahap berikutnya memerlukan verifikasi full-page NICE, lisensi artikel, dan sumber primer SP."])
    if verification_path.exists():
        lines.extend(["## Pembaruan verifikasi sumber", "Lihat SOURCE_VERIFICATION.md dan source_verification.json. CC BY 4.0 teridentifikasi pada indeks resmi artikel Woods; penggunaan AI NICE memerlukan verifikasi izin khusus. EV-005 dan EV-006 ditahan untuk generasi. Izin KTI dan isi sumber primer SP belum terkonfirmasi. Semua item tetap belum approved."])
    (OUT / "REVIEW.md").write_text("\n\n".join(lines) + "\n")
    print("PASS: 4 sumber, 10 evidence unik, semua source reference valid, 0 approved untuk generasi; artefak pilot tersimpan.")


if __name__ == "__main__":
    main()
