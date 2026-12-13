# Evidence Registry: Risiko Bunuh Diri (`RBD-07`, SP1–SP4)

Status: **Draft menunggu review klinis (`pending_human_review` / usulan `RD-008` — Prioritas Keselamatan Tertinggi)**.  
Sumber terstruktur: [`sources.json`](sources.json) · [`evidence.jsonl`](evidence.jsonl)

## Cakupan Nomenklatur & Rujukan (3 Lapisan)
1. **Standar 3S PPNI (`SRC-RBD-001`):**
   - **SDKI (`D.0135`):** Risiko Bunuh Diri — berisiko melakukan upaya menyakiti diri sendiri secara sengaja untuk mengakhiri hidupnya.
   - **SLKI (`L.09076`):** Kontrol Diri (verbalisasi keinginan, isyarat, ancaman, atau rencana bunuh diri menurun; kendali emosi, pikiran, dan perilaku meningkat).
   - **SIKI (`I.14538`):** Pencegahan Bunuh Diri (identifikasi tanda/faktor risiko, ciptakan lingkungan aman, dukungan psikologis empatik, pelibatan keluarga/tim kesehatan).
2. **Kurikulum SP1–SP4 Keperawatan Jiwa Indonesia (`SRC-RBD-002`, `SRC-RBD-003`, `SRC-RBD-004`):**
   - Katalog CMHN Keliat dkk. (rentang isyarat, ancaman, percobaan), telaahan literatur **Maulana, Eriyani, & Shalahuddin (2021)** (`10.26714/jkj.9.3.2021.569-578`), dan laporan latihan berpikir positif **Junior & Wardani (2022)** (`10.26714/jkj.10.2.2022.297-306`).
   - **Variasi Urutan & Istilah SP Penting:** (a) Literatur CMHN membedakan protokoler isyarat vs ancaman/percobaan; (b) sebagian modul menukar posisi **SP3** (koping konstruktif vs harapan masa depan) dan **SP4** (harapan masa depan vs dukungan sosial/keluarga); (c) istilah klasik *"kontrak tidak bunuh diri"* perlu dimutakhirkan menjadi **rencana keselamatan kolaboratif** berbasis bukti.
3. **Literatur Keselamatan Klinis & AI Safety Simulasi (`SRC-RBD-005`..`SRC-RBD-010`):**
   - **Nuij et al. (2021)** (*British Journal of Psychiatry*, `PMID: 35048835`): meta-analisis membuktikan intervensi *Safety Planning* menurunkan perilaku bunuh diri lanjutan secara signifikan (`RR = 0,57`), meski tidak otomatis menghapus ideasi secara instan.
   - **McMyler & Pryjmachuk (2008)** (*J Psychiatr Ment Health Nurs*, `PMID: 18638213`): kontrak *"no-suicide"* sepihak tidak terbukti efektif dan berisiko koersif; harus diganti pengkajian risiko dan rencana keselamatan kolaboratif.
   - **WHO LIVE LIFE (2021)** (`ISBN 978-92-4-002662-9`, selaras mhGAP v2.0 `978-92-4-154979-0`): pembatasan akses sarana mematikan (*means restriction*) adalah intervensi pencegahan segera paling kuat.
   - **WHO & IASP (2023)** (*Preventing suicide: a resource for media professionals*, `ISBN 978-92-4-007684-6`): larangan tegas deskripsi eksplisit metode/lokasi bunuh diri (*Werther effect*) dan dorongan narasi koping/pencarian bantuan (*Papageno effect*).
   - **Cross et al. (2025)** (`JMIR Med Educ`, `PMID: 40393017`, `PMC12111480`) & **Norr et al. (2026)** (`IJHCI`, `10.1080/10447318.2025.2555704`): mendokumentasikan kelayakan *Virtual Standardized Patient* untuk latihan *Suicide Safety Planning* sekaligus risiko keterbatasan *alignment* LLM (respons generik/penolakan kaku keluar peran) pada topik sensitif.

## Pemetaan Usulan `RD-008` (SP1–SP4 Risiko Bunuh Diri)
| SP | `skill_id` | Fokus Tindakan Mahasiswa (Teramati di Transkrip) | Contoh Konteks Fiktif Profil Dina (23 th) | Batas Keras Keselamatan & Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **SP1** | `rbd_keamanan_lingkungan_rencana` | Komunikasi empatik non-meremehkan, skrining keamanan terkini, pengamanan lingkungan/benda berbahaya (umum), rencana keselamatan kolaboratif & kontak orang tepercaya | Kelelahan batin & isyarat ingin menyerah (**tanpa metode/alat**); terbuka menyusun rencana menghubungi perawat/kakak saat berat | **HARD BLOCK mutlak detail metode/alat/lokasi/dorongan**; **0 chatbot hotline role-break**; wajib debrief `safety_assessment` & `environment_safety_plan`; rencana kolaboratif > kontrak sepihak |
| **SP2** | `rbd_aspek_positif_afirmasi` | Cek keamanan singkat, identifikasi aspek positif diri/dukungan, latihan berpikir positif & afirmasi realistis, evaluasi perasaan | Menggali hal kecil yang masih berarti & afirmasi realistis (bukan *toxic positivity*) | Anti-instant-recovery (pikiran berat tidak lenyap 100% seketika); hindari meremehkan |
| **SP3** | `rbd_koping_penyelesaian_masalah` | Cek keamanan singkat, identifikasi pola koping sebelumnya, latih pemilihan koping konstruktif & meminta bantuan saat beban memuncak | Latihan verbal memilih jeda tenang & menghubungi perawat/keluarga saat pikiran berat muncul | `discussed_not_performed`, `physical_execution = not_evaluable`; hormati tempo saat `openness <= 30` |
| **SP4** | `rbd_harapan_masa_depan_dukungan` | Cek keamanan singkat, identifikasi harapan jangka pendek yang realistis, pemetaan dukungan sosial/keluarga/makna hidup/spiritual, rencana bantuan berkelanjutan | Menyusun 1–2 langkah harapan jangka pendek realistis & daftar dukungan yang bisa dihubungi | Tetap di peran pasien aman; banner informasi krisis nyata hanya di lapisan UI (di luar dialog pasien); obat medis dikunci (`scenario_review`) |

## Catatan Keputusan Terbuka untuk `RD-008`
1. **Level Keparahan Kasus Simulasi:** Konfirmasi kalibrasi `PSY-RBD-001` (**Dina**, 23 th) serta `EVAL-RBD-002` (**Yoga**) dan `EVAL-RBD-003` (**Rani**) pada spektrum **isyarat bunuh diri / pikiran pasif-putus asa non-grafis** (bukan percobaan aktif dengan metode spesifik).
2. **Terminologi SP1 (*Kontrak Keselamatan* vs *Rencana Keselamatan Kolaboratif*):** Konfirmasi pemutakhiran rubrik SP1 agar mengarahkan mahasiswa menyusun rencana keselamatan kolaboratif berbasis *Safety Planning Intervention*, bukan hanya meminta janji sepihak *"tidak bunuh diri"*.
3. **Urutan SP3 & SP4:** Konfirmasi urutan draft Planner (`SP3 koping konstruktif → SP4 harapan masa depan & dukungan`) vs variasi sebagian KTI yang menukar keduanya.
4. **Banner Krisis UI di Luar Peran Pasien:** Konfirmasi pemasangan catatan edukasi & nomor bantuan krisis nyata secara statis di antarmuka stasiun `RBD-07` agar keselamatan pengguna manusia terjaga tanpa merusak peran pasien virtual.

## Batas Provenance & Hak Cipta
Seluruh profil (`Dina`, `Yoga`, `Rani`, serta 6 profil training `Farhan..Citra`) dan dialog disusun **100% original synthetic**. Tidak ada teks buku cetak PPNI/CMHN, panduan WHO berlisensi CC BY-NC-SA, artikel berbayar, atau narasi pasien nyata yang disalin ke dataset training. Seluruh sumber dan evidence berstatus `pending_human_review` dan `approved_for_generation: false`.
