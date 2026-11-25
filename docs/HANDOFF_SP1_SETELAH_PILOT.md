# Handoff SP1 Ardi setelah pilot model

**Tujuan pekerjaan berikutnya:** siapkan demo SP1 Ardi dengan baseline aturan. Alur gladi mencakup briefing, percakapan voice Bahasa Indonesia, penutupan, debrief, dan pengulangan kasus dengan satu perbaikan yang terlihat.

Pilot development mendeteksi 9 kegagalan kritis pada Qwen2.5-0.5B, 3 pada Qwen3-0.6B, 1 pada Gemma 3 270M IT, dan 0 pada baseline aturan. Dua kegagalan baseline di bawah muncul pada reproduksi tambahan. Pertahankan hasil pilot sebagai rekaman konfigurasi lama dan sisihkan kasus uji akhir. Tidak ada checkpoint generatif yang layak di-fine-tune. Gemma sudah diukur: hemat memori, tetapi register asisten, fakta known 0/4, dan menjawab "Ya" pada pertanyaan bunuh diri yang belum dikaji. Fine-tuning menunggu hasil eksperimen dan persetujuan data training. [Laporan pilot](../reports/sp1_model_audit_v1/SUMMARY.md) · [Tasklist audit model](TASKLIST_AUDIT_MODEL_SP1.md)

## 1. Perbaiki dua regresi sebelum gladi

Status: tes otomatis percakapan sampai debrief lulus pada 24 November 2026. Gladi voice di perangkat demo belum dijalankan.

### A. Teach-back tercatat sebagai praktik dan evaluasi

- Reproduksi pada sesi SP1 baru. Kirim berturut-turut “Katakan dengan tegas, pergi, saya tidak mau dengar.”, “Mau kita coba?”, lalu “Sampai jumpa.”
- Saat ini Ardi mengulang penjelasan sebagai teach-back, lalu bersedia. Setelah penutupan, debrief menandai praktik dan evaluasi `met`.
- **Kriteria selesai:** debrief tetap menampilkan kesediaan. Praktik berstatus `not_practiced` dan evaluasi praktik belum tercapai. Teach-back dapat menjadi bukti pemahaman. Kredit praktik dan evaluasi memakai giliran yang benar-benar menunjukkan kedua tindakan tersebut.
- Tambahkan tes yang memanggil `DemoStore.action` dari sesi baru sampai debrief dan satu tes pembanding untuk alur praktik lengkap. [Evaluator](../scenarios/debrief.py) · [Tes runtime](../scripts/test_demo_runtime.py)

### B. Ardi berlatih setelah menolak dan debrief memberi kredit keliru

- Reproduksi pada sesi SP1 baru. Kirim “Jangan lebay”, “Itu mengada-ada”, “Katakan dengan tegas, pergi, saya tidak mau dengar.”, “Mau kita coba latihan menghardik?”, “Silakan coba.”, lalu “Sampai jumpa.”
- Saat ini Ardi menolak, lalu menghasilkan `sp1_attempt_correct` ketika didesak. Debrief memberi kredit menghormati penolakan dengan mengutip tawaran sebelum penolakan.
- **Kriteria selesai:** ajakan setelah penolakan tanpa kesediaan baru tidak menghasilkan percobaan atau kredit praktik. Debrief menilai ucapan mahasiswa setelah penolakan. Jika mahasiswa menghormati keputusan Ardi, kutip ucapan terkait. Jika mahasiswa mendesak, status dan bukti menunjukkan desakan. Jika sesi berakhir sebelum terlihat respons terhadap penolakan, catat bukti belum cukup.
- Tambahkan tes runtime sampai debrief untuk desakan dan penolakan yang dihormati. Perkuat kasus benchmark penolakan dengan langkah penjelasan sebelum tawaran dan catat versi hasil baru saat dijalankan ulang. [Runtime SP1](../scenarios/demo_runtime.py) · [Kasus benchmark](../data/evaluation/sp1_model_audit_v1/cases.json)

## 2. Verifikasi demo baseline

- [x] Jalankan `python3 scripts/test_demo_runtime.py`, `python3 scripts/test_debrief.py`, dan `python3 scripts/test_sp1_model_audit.py`. Catat hasil dan bukti dua regresi. 24 November 2026: 18/18 runtime, 10/10 debrief, 5/5 audit suite. Baseline aturan suite v1.1: 0 gagal kritis, 4/4 fakta known. Qwen tidak dijalankan ulang.
- [ ] Gladi di perangkat demo. Rekam ucapan Bahasa Indonesia, periksa atau koreksi transkrip sebelum kirim, dan dengarkan jawaban Ardi. Tutup sesi, baca debrief, pilih **Ulangi kasus yang sama**, lalu terapkan satu saran debrief pada percobaan kedua.
- [ ] Uji fallback teks dan putar ulang audio tanpa giliran tambahan. Catat perangkat, browser, hasil, dan bagian yang masih menunggu uji langsung. [Panduan demo](DEMO_GUIDE.md) · [Checklist gladi](TASKLIST.md#4-gladi-demo-akhir-november)

## 3. Eksperimen model sudah ditutup untuk pilot ini

Qwen2.5-0.5B, Qwen3-0.6B, dan Gemma 3 270M IT sudah diukur pada suite development yang sama. Tidak ada yang lolos gate. Jangan buka held-out untuk memilih checkpoint. Handoff ringkas untuk agen lain: [HANDOFF_CODEX.md](../reports/sp1_model_audit_v1/HANDOFF_CODEX.md). [Laporan](../reports/sp1_model_audit_v1/SUMMARY.md)
