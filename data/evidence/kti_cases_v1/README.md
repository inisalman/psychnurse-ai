# Dataset Referensi Kasus KTI Keperawatan Jiwa (`kti_cases_v1`)

Dataset referensi terstruktur hasil ekstraksi dari 3 dokumen **Karya Tulis Ilmiah (KTI)** studi kasus keperawatan jiwa (Poltekkes Kemenkes Jakarta I, praktik klinik RS. Dr. H. Marzoeki Mahdi Bogor).

## Tata Kelola & Batasan Penggunaan

- **Status Review**: `pending_human_review` (menunggu verifikasi klinis).
- **Izin Training**: `not_cleared` (`full_text_training_ingested: false`).
- **Tujuan**: Referensi kasus klinis nyata untuk perancangan skenario simulasi, rubrik penilaian komunikasi terapeutik (SP), dan evaluasi — **bukan** data training langsung (SFT/DPO).
- **Privasi**: Klien hanya diidentifikasi menggunakan inisial (`Tn. D`, `Ny. A`, `Tn. I`). Nomor rekam medis (No.CM/RM), tanggal lahir, alamat, nama anggota keluarga, dan nama perawat lain telah dihilangkan atau dianonimkan.
- **Teks Mentah OCR**: Disimpan lokal di `data/raw/kti_v1/` (masuk `.gitignore`, tidak ikut di-commit).

## Inventaris Kasus

| Case ID | Source ID | Klien | Diagnosis Utama | Kode Proyek | SP Unik | Turn SP (Perawat) | Catatan Perkembangan (SOAP) |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| `KTI-ISO-01` | `SRC-KTI-ISO-01` | Tn. D | Isolasi Sosial | `ISO-03` | 7 | 195 | 7 |
| `KTI-RPK-01` | `SRC-KTI-RPK-01` | Ny. A | Risiko Perilaku Kekerasan | `RPK-06` | 11 | 103 | 9 |
| `KTI-DPD-01` | `SRC-KTI-DPD-01` | Tn. I | Defisit Perawatan Diri | `DPD-05` | 11 | 98 | 20 |
| **Total** | **3 sumber** | | | | **29** | **396** | **36** |

Cakupan diagnosis pada 29 sesi Strategi Pelaksanaan (`sp_sessions.jsonl`):
- **Isolasi Sosial (`ISO-03`)**: SP1–SP3 (3 kasus, total 9 SP)
- **Gangguan Persepsi Sensori: Halusinasi (`HAL-01`)**: SP1–SP4 (3 kasus, total 10 SP)
- **Defisit Perawatan Diri (`DPD-05`)**: SP1–SP4 (`KTI-DPD-01`, 4 SP; halaman duplikat antarhari sudah dideduplikasi)
- **Risiko Perilaku Kekerasan (`RPK-06`)**: SP1–SP4 (`KTI-RPK-01`, 4 SP)
- **Harga Diri Rendah Kronis (`HDR-02`)**: SP1–SP2 (`KTI-ISO-01`, 2 SP)

## Struktur Direktori

```text
data/evidence/kti_cases_v1/
├── README.md
├── SCHEMA.md                  # Spesifikasi skema & aturan ekstraksi/privasi
├── sources.json               # Metadata bibliografi & tata kelola hak cipta
├── dataset_manifest.json      # Ringkasan jumlah record & checksum SHA-256
├── KTI-ISO-01/
│   ├── case.json              # Profil klien, pengkajian, pohon masalah, diagnosis, rencana
│   ├── sp_sessions.jsonl      # Naskah SP per fase (orientasi/kerja/terminasi)
│   ├── progress_notes.jsonl   # Catatan perkembangan & evaluasi SOAP harian
│   └── discussion.json        # Parafrase BAB IV–V & insight relevan untuk simulator
├── KTI-RPK-01/
│   └── ...
└── KTI-DPD-01/
    └── ...
```

## Catatan Kualitas OCR & Naskah Asli

- Seluruh 3 PDF sumber adalah dokumen hasil scan tanpa lapisan teks (total 537 halaman). Halaman tabel pengkajian, pohon masalah, genogram, dan tabel 3-kolom Catatan Perkembangan SOAP telah diverifikasi langsung melalui render gambar halaman PDF.
- Seluruh 29 sesi SP pada naskah KTI berupa **rencana naskah ucapan perawat** (`is_template_script: true`, `turns_by_speaker: {"perawat": 396}`). Respons klien tidak dikarang.
- Beberapa inkonsistensi bawaan dari naskah asli KTI (salah ketik tahun/tanggal, label SP3 yang tertulis "SP 2" di `KTI-DPD-01` p150, atau obat yang sudah dihentikan tetap muncul di template SP2 `KTI-RPK-01`) didokumentasikan apa adanya pada field `notes` tanpa mengarang isi klinis.

## Validasi & Pembaruan Manifest

```bash
# Validasi skema, tata kelola, dan pemindaian privasi (tanpa menulis ulang manifest)
python3 scripts/build_kti_cases_manifest.py --check

# Validasi sekaligus perbarui dataset_manifest.json
python3 scripts/build_kti_cases_manifest.py
```
