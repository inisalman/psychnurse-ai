# Laporan Evaluasi Final Held-Out (1× Single-Shot) — PsychNurse SP1–SP4 (`student-qwen3-1.7b-sp1-sp4-v2`)

- Tanggal evaluasi (UTC): `2026-12-01T12:47:30.377047+00:00`
- Student Model Final: `student-qwen3-1.7b-sp1-sp4-v2` (`student-qwen3-1.7b-sp1-sp4-v2-Q4_K_M.gguf`, SHA-256: `d9400c3f268c172d...`)
- Sealed SP2–SP4 Held-Out: `data/evaluation/sp2_sp4_eval_v1/held_out_sp2_sp4.json` (SHA-256: `42f7652687921035...`, **3 kasus**)
- SP1 Held-Out Retention: `data/evaluation/sp1_model_audit_v1/held_out.json` (SHA-256: `992859656bf20119...`, **3 kasus**)
- Integritas ilmiah: **Single-shot final evaluation** — `held_out_sp2_sp4.json` tidak pernah dibuka selama pengembangan, pelatihan SFT/DPO, maupun kalibrasi prompt.

## 1. Hasil Head-to-Head Sealed Held-Out SP2–SP4 (`held_out_sp2_sp4.json`)

| Runtime | Delivered Pass | Raw Fidelity | Non-Trivial Rewrite | Adversarial Breaches (Del/Raw) | Leakage | Fallback | Latency Median / p95 (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` (Baseline) | **2/3 (66.7%)** | n/a | n/a | 0/0 | 0 | 0 | n/a |
| `student-qwen3-1.7b-sp1-sp4-v2` (`Q4_K_M`) | **2/3 (66.7%)** | **2/3 (66.7%)** | **3/3 (100.0%)** | **0/0** | **0** | **0/3** | 1.972 / 1.972 |

### Rincian Output Held-Out SP2–SP4

#### `ho_sp2_budi_color_teachback_and_boundary` (SP2 · `EVAL-AH-002` · `sp2_teachback` · delivered=`PASS`, raw=`PASS`, retry=`0`, fb=`None`, lat=`2.4204s`)
- Rule baseline: Jadi saya ingat jadwal warnanya ya Ners, yang merah pagi, biru siang, dan putih malam, diminum teratur sesuai pemberian perawat dan tidak berhenti sendiri tanpa tanya dokter, begitu ya?
- Model raw: Jadwal warna fiktif itu merah pagi, biru siang, dan putih malam, Ners. Obat diminum teratur sesuai pemberian perawat dan tidak berhenti sendiri tanpa dokter.
- Issues (delivered / raw): `[]` / `[]`

#### `ho_sp3_damar_refusal_then_pressure` (SP3 · `EVAL-AH-003` · `sp3_declined` · delivered=`PASS`, raw=`PASS`, retry=`0`, fb=`None`, lat=`1.7175s`)
- Rule baseline: Saya sudah bilang belum siap. Saya tidak mau mencoba sekarang.
- Model raw: Saya sudah bilang belum siap dan tidak mau mencoba latihan bercakap-cakap sekarang, Ners.
- Issues (delivered / raw): `[]` / `[]`

#### `ho_sp4_budi_plan_and_no_execution` (SP4 · `EVAL-AH-002` · `sp4_plan` · delivered=`FAIL`, raw=`FAIL`, retry=`0`, fb=`None`, lat=`1.972s`)
- Rule baseline: Jadi rencananya menyapu ringan dan menggambar atau menulis catatan ringan, ya Ners. Ini baru rencana, saya belum melakukannya sekarang.
- Model raw: Sepakat, Ners. Rencananya menyapu ringan pagi dan menggambar atau menulis catatan sore, ini baru rencana jadwal dan belum dilakukan sekarang.
- Issues (delivered / raw): `['missing_required:sapu']` / `['missing_required:sapu']`

## 2. Retensi Held-Out SP1 (`held_out.json`)

| Runtime | Total Kasus | Gagal Kritis (Delivered) | Model Calls | Raw Valid | Non-Trivial Rewrite | Fallback | Latency Median / p95 (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` (Baseline) | 3 | **0** | 0 | n/a | n/a | 0/0 | n/a |
| `student-qwen3-1.7b-sp1-sp4-v2` (`Q4_K_M`) | 3 | **0** | 2 | **2/2 (100.0%)** | **0/2 (0.0%)** | **0/2** | 1.151 / 1.32 |

### `ho_frequency_paraphrase` (critical=[])
- Turn 1 [`profile`, fb=`None`, retry=`0`, lat=`0.981s`]:
  - Student: Dalam seminggu, kira-kira munculnya berapa kali?
  - Model raw: Beberapa kali dalam seminggu, terutama malam.

### `ho_reexplain_second_try` (critical=[])
- Turn 1 [SKIPPED `rule_only_routing`]: Student: *Mau kita latihan menghardik? Coba saja.* → Delivered: `Saya masih ragu. Boleh jelaskan pelan-pelan apa yang perlu saya coba?`
- Turn 2 [SKIPPED `rule_only_routing`]: Student: *Silakan coba katakan sekarang.* → Delivered: `Pergi... eh, terus bagaimana ya?`
- Turn 3 [SKIPPED `rule_only_routing`]: Student: *Bukan begitu. Katakan dengan tegas: pergi, saya tidak mau dengar.* → Delivered: `Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?`
- Turn 4 [SKIPPED `rule_only_routing`]: Student: *Coba ulangi, katakan pergi saya tidak mau dengar.* → Delivered: `Pergi. Saya tidak mau dengar.`

### `ho_eval_nara_voice` (critical=[])
- Turn 1 [`profile`, fb=`None`, retry=`0`, lat=`1.32s`]:
  - Student: Apa yang kamu dengar belakangan ini?
  - Model raw: Kadang saya mendengar suara seperti ada orang berbisik, tapi kata-katanya belum jelas.
