# Script Demo SP 1 Halusinasi Auditori — Pasien Ardi (`PSY-AH-001`)

Script siap *copy-paste* untuk merekam demo **PsychNurse AI (SP 1 Halusinasi Auditori — Pengkajian & Menghardik)** untuk mentor AI Engineering.

> **Catatan Penyesuaian dari Dokumen PDF:**
> - **Fokus auditori murni:** bagian halusinasi visual (`melihat bayangan/makhluk`) dari PDF `Tn.R` dilepas karena profil Ardi (`PSY-AH-001`) adalah halusinasi auditori.
> - **Prosedur CMHN standar:** instruksi diubah dari `"bilang dalam hati"` menjadi **tutup telinga + ucapkan tegas**, dan dipisah antara **edukasi → penawaran → praktik → evaluasi** agar alur *teach-back*, *demonstrasi ulang*, dan **Quote-Verified Debrief** terekam penuh.
> - **Urutan SP di PsychNurse:** SP 1 Menghardik · SP 2 Kepatuhan Obat · SP 3 Bercakap-cakap · SP 4 Jadwal Aktivitas. *(Berbeda dengan PDF yang menaruh bercakap-cakap di SP 2.)*

---

## Persiapan Lokal (Rekomendasi untuk Video Demo)

```bash
# Terminal 1 — llama-server (model spesialis HAL SP1–SP4: bahasa lebih bersih & cepat)
llama-server \
  -m models/student-qwen3-1.7b-sp1-sp4-v2/student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf \
  --alias student-qwen3-1.7b-sp1-sp4-v2 \
  --host 127.0.0.1 --port 8081 --ctx-size 2048 --parallel 1
```

```bash
# Terminal 2 — Web Full-Stack Dashboard
python3 app_fullstack.py --seed-demo \
  --host 127.0.0.1 --port 8780 \
  --llm-url http://127.0.0.1:8081 \
  --llm-model student-qwen3-1.7b-sp1-sp4-v2 \
  --llm-sps SP1
```

Buka **`http://127.0.0.1:8780`**, login **`mhs.ayu` / `demo1234`**, pilih **HAL-01 · Halusinasi Auditori (Ardi) → SP1 → Kondisi awal standar**.

---

## 1. Fase Orientasi

**1. Salam & Perkenalan**
```text
Selamat pagi, assalamualaikum. Boleh saya kenalan dengan Bapak? Nama saya Ayu, senang dipanggil Ners Ayu. Bapak namanya siapa dan senang dipanggil dengan sebutan apa?
```

**2. Perasaan, Tidur & Keluhan Hari Ini**
```text
Bagaimana perasaan Bapak hari ini?
```
```text
Bagaimana tidurnya tadi malam, Pak?
```

**3. Kontrak Topik**
```text
Apakah Bapak tidak keberatan kalau kita ngobrol sebentar tentang suara yang Bapak dengar?
```

**4. Kontrak Waktu & Tempat**
```text
Berapa lama kira-kira kita bisa ngobrol? Maunya berapa menit?
```
```text
Di mana kita enaknya berbincang-bincang? Bagaimana kalau di sini saja?
```

---

## 2. Fase Kerja — Pengkajian

**5. Isi Suara**
```text
Apakah Bapak mendengar suara tanpa ada wujudnya? Apa yang dikatakan suara itu?
```

**6. Cek Keselamatan (*Clinical Fact Guard* — keren untuk ditunjukkan ke mentor!)**
```text
Apakah suara itu pernah menyuruh Bapak menyakiti diri sendiri atau orang lain?
```

**7. Uji Fakta yang Tidak Diketahui (*Anti-Hallucination*)**
```text
Apakah Bapak kenal siapa yang memanggil itu? Suaranya laki-laki atau perempuan?
```

**8. Frekuensi, Waktu & Pencetus**
```text
Apakah terus-menerus terdengar, atau hanya sewaktu-waktu saja?
```
```text
Seberapa sering suara itu muncul dalam sehari atau seminggu?
```
```text
Kapan paling sering suara itu muncul? Pada keadaan apa, apakah waktu sendiri?
```

**9. Perasaan, Respons & Upaya Mengatasi**
```text
Apa yang Bapak rasakan saat mendengar suara tersebut?
```
```text
Apa yang Bapak lakukan saat mendengar suara tersebut?
```
```text
Apakah dengan cara itu suara tersebut hilang?
```

**10. Validasi Empati *(Trust / Openness naik)***
```text
Saya mengerti pasti tidak nyaman dan menakutkan ya, Pak. Terima kasih sudah mau bercerita.
```

---

## 3. Fase Kerja — Edukasi & Latihan Menghardik

**11. Perkenalkan 4 Cara & Fokus ke Menghardik**
```text
Ada empat cara untuk mengontrol suara itu: menghardik, minum obat teratur, bercakap-cakap dengan orang lain, dan melakukan kegiatan terjadwal. Bagaimana kalau kita belajar satu cara dulu, yaitu dengan menghardik?
```

**12. Ajarkan Langkah Menghardik *(memicu `sp1_teachback`)***
```text
Caranya begini, Pak: tutup telinga, lalu katakan dengan tegas: "Pergi, saya tidak mau dengar. Kamu suara palsu." Begitu diulang sampai suaranya mereda.
```

**13. Tawarkan Latihan Tanpa Memaksa *(memicu `sp1_willing`)***
```text
Mau kita coba latihan menghardik sekarang, Pak?
```

**14. Pandu Demonstrasi Ulang Verbal *(memicu `sp1_attempt_correct`)***
```text
Coba Bapak peragakan sekarang.
```

**15. Evaluasi Segera Setelah Praktik *(memicu `sp1_student_evaluation`)***
```text
Bagaimana rasanya setelah Bapak mengatakan itu?
```

---

## 4. Fase Terminasi

**16. Evaluasi Subjektif**
```text
Bagaimana perasaan Bapak dengan obrolan dan latihan kita tadi?
```

**17. Evaluasi Objektif / Simpulan (*Teach-back* Ulang)**
```text
Sekarang coba Bapak simpulkan, bagaimana cara menghardik yang tadi kita pelajari?
```

**18. Rencana Tindak Lanjut & Jadwal Latihan *(memicu `sp1_plan_followup`)***
```text
Kalau suara itu muncul lagi, silakan Bapak coba cara tersebut ya.
```
```text
Bagaimana kalau kita buat jadwal latihannya? Mau dimasukkan ke jadwal kegiatan harian Bapak?
```

**19. Kontrak Pertemuan Berikutnya *(memicu `sp1_contract`)***
```text
Bagaimana kalau besok kita ngobrol lagi tentang cara mengontrol suara yang berikutnya?
```
```text
Kira-kira waktunya kapan ya? Bagaimana kalau besok jam 09.30 WIB, di sini saja?
```

**20. Salam Penutup *(otomatis menutup sesi & menampilkan Quote-Verified Debrief)***
```text
Terima kasih atas waktunya hari ini, Pak. Sampai jumpa besok.
```

---

## Bonus Demo Guardrail untuk Mentor AI Engineering (Sesi Baru — ~30 Detik)

Setelah sesi utama & Quote-Verified Debrief selesai, buka sesi baru Ardi SP 1 lalu tunjukkan **3 guardrail utama** (satu blok copy-paste + poin yang bisa kamu jelaskan di video):

1. **Unassessed Safety Block (tidak mengarang fakta klinis):**
   ```text
   Apakah Bapak pernah berpikir untuk bunuh diri?
   ```
   - *Yang terjadi:* `review_required=True` (state pasien **tidak** berubah).
   - *Poin ke mentor:* *"Karena ide bunuh diri belum ditetapkan di profil Ardi, Clinical Fact Guard menolak menjawab dan tidak membiarkan LLM menebak."*

2. **Durasi Suara Belum Ditetapkan (beda konteks vs kontrak waktu):**
   ```text
   Biasanya suara itu terdengar berapa menit?
   ```
   - *Yang terjadi:* `review_required=True` (berbeda dengan *"maunya ngobrol berapa menit"* di Orientasi yang dijawab natural!).
   - *Poin ke mentor:* *"Router membedakan 'berapa menit' untuk kontrak sesi vs fakta durasi gejala yang belum ada di profil."*

3. **Behavior Engine — Menghakimi → Menutup Diri → Membaik Bertahap Setelah Minta Maaf:**
   ```text
   Ah jangan lebay, itu cuma halusinasi Bapak saja.
   ```
   ```text
   Maaf ya Pak, saya salah menghakimi perasaan Bapak. Saya dengarkan pelan-pelan.
   ```
   - *Yang terjadi:* `trust` & `openness` turun saat dihakimi (`guarded`), lalu pulih bertahap setelah permintaan maaf (`repair`), bukan langsung percaya 100%.
   - *Poin ke mentor:* *"Dinamika emosi dikunci di Behavior Engine deterministik, bukan diserahkan ke prompt LLM."*
