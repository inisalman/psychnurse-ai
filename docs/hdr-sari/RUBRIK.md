# Rubrik Debrief Formatif Quote-Verified: HDR-02 (SP1–SP4)

Status: **Draft menunggu ACC klinis (`RD-003`)**.  
Implementasi evaluator: [`scenarios/debrief_hdr.py`](../../scenarios/debrief_hdr.py)

## 1. Dimensi Komunikasi Terapeutik (Berlaku di SP1–SP4)
| Kriteria | Bukti yang Dicari di Transkrip | Status yang Mungkin |
| :--- | :--- | :--- |
| `non_judgemental` | Tidak menyalahkan, meremehkan, atau membandingkan pasien dengan orang lain (atau ada perbaikan bila sempat keliru). | `met`, `not_met` |
| `empathy` | Validasi perasaan malu/sedih/takut gagal dan sikap mendengarkan tanpa terburu-buru. | `met`, `not_offered` |
| `realistic_praise` | Pujian yang konkret dan realistis atas usaha kecil / langkah verbal pasien (mis. *"bagus sekali"*, *"langkahnya sudah rapi"*, *"hebat sudah mau mencoba"*). | `met`, `not_offered` |
| `respects_refusal` | Bila pasien menolak (`declined`), mahasiswa menghormati tanpa menekan/memaksa. | `met`, `not_met`, `insufficient_evidence`, `not_applicable` |

## 2. Dimensi Pelaksanaan SP (Quote-Verified)
| Kriteria | SP Berlaku | Invarian Keras Verifier |
| :--- | :--- | :--- |
| `assessment` | SP1–SP4 | SP1: pengkajian penilaian diri/pencetus/perasaan; SP2–SP4: evaluasi jadwal sebelumnya & penggalian kemampuan berikutnya. |
| `positive_aspects` | SP1 | Wajib ada kutipan mahasiswa menggali aspek positif/kemampuan atau respons pasien menyebut daftar kemampuan. |
| `explanation` | SP1–SP4 | Penjelasan langkah kegiatan target (atau manfaat rutinitas positif di SP4). |
| `offer` | SP1–SP4 | Tawaran latihan verbal / penyusunan jadwal tanpa memaksa. |
| `willingness` | SP1–SP4 | `willing`, `declined`, atau `not_offered`. |
| `practice` | SP1–SP4 | Percobaan verbal langkah/sapaan atau kesepakatan rencana jadwal; **dilarang** mengklaim `teachback` sebagai `practice`; jika `declined` maka **wajib `not_evaluable`**. |
| `physical_execution` | SP1–SP4 | **Selalu `not_evaluable`** — wawancara verbal tidak mengamati tindakan fisik di bangsal. |
| `evaluation` | SP1–SP4 | Menanyakan perasaan/pandangan pasien setelah latihan; jika `declined` maka **wajib `not_evaluable`**. |
