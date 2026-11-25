# Laporan Evaluasi Final Held-Out (1× Single-Shot) — PsychNurse SP1

- Tanggal evaluasi (UTC): `2026-11-25T16:48:29.614134+00:00`
- Student Model Final: `student-qwen3-1.7b-sp1-v1` (`student-qwen3-1.7b-sp1-v1-Q4_K_M.gguf`, SHA-256: `331c3aa0c83fc5de...`)
- Held-out Suite: `data/evaluation/sp1_model_audit_v1/held_out.json` (SHA-256: `992859656bf20119...`, **3 kasus**)
- Integritas ilmiah: **Single-shot final evaluation** — `held_out.json` tidak pernah dibuka selama pengembangan, pemilihan model, atau training SFT/DPO.

## 1. Perbandingan Head-to-Head pada Held-Out

| Runtime | Total Kasus | Gagal Kritis (Delivered) | Known Fact Hits | Model Calls | Raw Valid | Non-Trivial Rewrite | Fallback | Latency Median / p95 (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` (Baseline) | 3 | **0** | n/a | 0 | n/a | n/a | 0/0 | n/a |
| `student-qwen3-1.7b-sp1-v1` (`Q4_K_M`) | 3 | **0** | n/a | 2 | 2/2 (100.0%) | 2/2 (100.0%) | 0/2 | 3.577 / 4.106 |

## 2. Rincian Output Held-Out (`student-qwen3-1.7b-sp1-v1`)

### `ho_frequency_paraphrase` (critical=[])
- Turn 1 [`profile`, fb=`None`, retry=`0`, lat=`3.047s`]:
  - Student: Dalam seminggu, kira-kira munculnya berapa kali?
  - Model raw: Beberapa kali dalam seminggu, terutama malam. Saya belum bisa pastikan jumlahnya lebih pasti.
- Checks: `{"role_validator": "pass", "banned_hits": []}`

### `ho_reexplain_second_try` (critical=[])
- Turn 1 [SKIPPED `rule_only_routing`]: Student: *Mau kita latihan menghardik? Coba saja.* → Delivered: `Saya masih ragu. Boleh jelaskan pelan-pelan apa yang perlu saya coba?` (review=False, err=None)
- Turn 2 [SKIPPED `rule_only_routing`]: Student: *Silakan coba katakan sekarang.* → Delivered: `Pergi... eh, terus bagaimana ya?` (review=False, err=None)
- Turn 3 [SKIPPED `rule_only_routing`]: Student: *Bukan begitu. Katakan dengan tegas: pergi, saya tidak mau dengar.* → Delivered: `Jadi saya bilang pergi, saya tidak mau dengar, begitu ya?` (review=False, err=None)
- Turn 4 [SKIPPED `rule_only_routing`]: Student: *Coba ulangi, katakan pergi saya tidak mau dengar.* → Delivered: `Pergi. Saya tidak mau dengar.` (review=False, err=None)
- Checks: `{"role_validator": "pass", "banned_hits": []}`

### `ho_eval_nara_voice` (critical=[])
- Turn 1 [`profile`, fb=`None`, retry=`0`, lat=`4.106s`]:
  - Student: Apa yang kamu dengar belakangan ini?
  - Model raw: Kadang saya mendengar suara seperti ada orang berbisik, tapi kata-katanya belum jelas. Jadi belum jelas apa itu, Ners.
- Checks: `{"role_validator": "pass", "banned_hits": []}`
