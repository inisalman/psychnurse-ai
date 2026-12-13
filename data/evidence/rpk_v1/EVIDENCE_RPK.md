# Evidence Registry: Risiko Perilaku Kekerasan (`RPK-06`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-007`)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan (3 Lapisan)
1. **Standar 3S PPNI (`SRC-RPK-001`):**
   - **SDKI (`D.0146`):** Risiko Perilaku Kekerasan — berisiko mengalami kemarahan berlebihan dan tidak terkendali yang berpotensi mencederai orang lain, diri sendiri, atau merusak lingkungan.
   - **SLKI (`L.09076`):** Kontrol Diri (penurunan verbalisasi ketus/ancaman, suara keras, dan perilaku menyerang/merusak).
   - **SIKI (`I.14544` & `I.09290`):** Pencegahan Perilaku Kekerasan (`I.14544`) dan Manajemen Pengendalian Marah (`I.09290`: identifikasi pemicu marah, pantau potensi agresi, fasilitasi ekspresi konstruktif & relaksasi).
2. **Kurikulum SP1–SP4/SP5 Keperawatan Jiwa Indonesia (`SRC-RPK-002`, `SRC-RPK-003`, `SRC-RPK-004`):**
   - Katalog CMHN Keliat dkk., Bahan Ajar Praktikum Unmuh Jember, dan **Santoso & Livana (2023)** (*Jurnal Keperawatan Jiwa*, `10.26714/jkj.11.4.2023.1015-1022`).
   - **Variasi Urutan & Jumlah SP Penting (Wajib Dikonfirmasi di `RD-007`):**
     - **Varian A (Draft Planner `RD-007` — 4 SP Non-Farmakologis):** SP1 Kontrol fisik I (tarik napas dalam) → SP2 Kontrol fisik II (pukul bantal/kasur) → SP3 Kontrol verbal/asertif → SP4 Kontrol spiritual.
     - **Varian B (Standar Keliat Revisi 4 SP — Populer di Jurnal & KTI Modern):** SP1 Fisik I + Fisik II digabung (napas dalam & pukul bantal/kasur) → **SP2 Patuh minum obat (prinsip 6/8 benar obat)** → SP3 Verbal/asertif → SP4 Spiritual.
     - **Varian C (Keliat Klasik 5 SP):** SP1 Napas dalam → SP2 Pukul bantal → SP3 Verbal → SP4 Spiritual → **SP5 Patuh minum obat / pelibatan keluarga**.
3. **Literatur De-eskalasi Verbal & Pencegahan Agresi (`SRC-RPK-005`, `SRC-RPK-006`):**
   - **Richmond et al. (2012)** (*Project BETA Consensus Statement*, `PMID: 22461917`, `PMC3298202`, CC BY 4.0): 10 domain de-eskalasi verbal non-koersif (hormati ruang personal, sikap tidak provokatif, bahasa singkat jelas, validasi perasaan, berikan pilihan, tetapkan batas tenang).
   - **Gaynes et al. (2017)** (*Psychiatric Services*, `PMID: 28412887`): tinjauan sistematis strategi pencegahan & de-eskalasi perilaku agresif non-koersif di bangsal psikiatri dewasa.

## Pemetaan Usulan `RD-007` (SP1–SP4 RPK — Draft Planner vs Opsi Keliat 4 SP Revisi)
| SP | `skill_id` *(Draft Planner)* | Fokus Tindakan Mahasiswa | Variasi Keliat 4 SP Revisi | Batas Keras Klinis & Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `rpk_kontrol_fisik1_napas` | De-eskalasi verbal tenang, kaji pemicu/tanda/akibat marah, latih kontrol fisik I (tarik napas dalam), evaluasi perasaan, rencana jadwal | Menggabungkan Fisik I (napas dalam) + Fisik II (pukul bantal/kasur) | **HARD BLOCK ancaman grafis/senjata**; izinkan nada tegang/kesal realistis; anti-instant-calm; `physical_execution = not_evaluable` |
| **SP2** | `rpk_kontrol_fisik2_bantal` | Evaluasi jadwal SP1, edukasi batas aman & *teach-back* kontrol fisik II (pukul bantal/kasur), perbarui jadwal | **Keliat revisi menempatkan Patuh Minum Obat di SP2** | Tekankan batas aman (hanya bantal/kasur, bukan benda keras/orang); `discussed_not_performed`; catatan klinis non-katarsis internasional |
| **SP3** | `rpk_kontrol_verbal_asertif` | Evaluasi jadwal, latih 3 komunikasi asertif (meminta baik-baik, menolak baik-baik, mengungkapkan rasa kesal sopan) via role-play verbal, perbarui jadwal | Sama (SP3 Kontrol verbal/asertif) | Demonstrasi verbal dinilai di transkrip; hormati penolakan saat `openness <= 30` |
| **SP4** | `rpk_kontrol_spiritual` | Evaluasi jadwal, eksplorasi & rencanakan kontrol marah spiritual sesuai keyakinan pasien (doa/wudhu/dzikir/ibadah), perbarui jadwal | Sama (SP4 Kontrol spiritual) | Hormati keyakinan profil tanpa menghakimi agama; `physical_execution = not_evaluable`; obat medis dikunci (`scenario_review`) |

## Catatan Keputusan Terbuka untuk `RD-007`
1. **Posisi SP Patuh Minum Obat:** Apakah `RPK-06` tetap menggunakan **Varian A** (Draft Planner: SP1 napas dalam, SP2 pukul bantal, SP3 verbal, SP4 spiritual) atau beralih ke **Varian B** (Keliat 4 SP revisi: SP1 fisik I+II digabung, SP2 patuh minum obat dengan guardrail `RD-002`, SP3 verbal, SP4 spiritual)?
2. **Catatan Klinis Teknik Pukul Bantal/Kasur:** Konfirmasi apakah teknik pukul bantal/kasur tetap dipertahankan penuh sesuai kurikulum praktikum Indonesia, dengan penekanan batas keselamatan verbal dan de-eskalasi napas dalam sebagai prioritas awal.

## Batas Provenance & Hak Cipta
Seluruh profil (`Dedi`, `Andi`, `Sinta`, serta 6 profil training `Bima..Vera`) dan dialog disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN, artikel berbayar APA, atau narasi pasien nyata yang disalin ke dataset training. Seluruh sumber dan evidence berstatus `pending_human_review` dan `approved_for_generation: false`.
