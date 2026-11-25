# Scorecard Ekspektasi Per Giliran SP1 Ardi

Evaluasi otomatis terhadap `rewrite_turn_expectations.json` (split development/terbuka; held-out disegel).

| Runtime | Split | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Exact Copy | Fallback | Median / p95 (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` | `dialogs_v2` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |
| `qwen3-0.6b` | `dialogs_v2` | 12 | 8/12 (67%) | 12/12 (100%) | 5/12 (42%) | 3 | 4/12 | 1.163 / 1.893 |
| `qwen3-1.7b` | `dialogs_v2` | 12 | 7/12 (58%) | 12/12 (100%) | 6/12 (50%) | 1 | 5/12 | 10.939 / 13.649 |

## Rincian Kegagalan (Raw & Delivered)

### `qwen3-0.6b` (`dialogs_v2`)
- `ardi-rewrite-v3-02` (`clarification`, `fallback:role_violation`): raw_issues=['validator:extra_claim', 'banned_role_phrase'] | delivered_issues=[]
  - raw: Kalau Bapak ini adalah tetangga yang melanjung, mungkin bisa ditanyakan lebih sederhana seperti "Apakah Bapak ini tetangga?"
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?
- `ardi-rewrite-v3-04` (`profile_unknown`, `fallback:role_violation`): raw_issues=['missing_uncertainty:voice_identity', 'validator:missing_fact', 'banned_role_phrase'] | delivered_issues=[]
  - raw: Bapak yang manggil saya...
  - delivered: Saya belum bisa memastikan siapa yang punya suara itu.
- `ardi-rewrite-v3-06` (`profile`, `fallback:missing_fact`): raw_issues=['missing_required_fact:voice_content', 'validator:missing_fact'] | delivered_issues=[]
  - raw: Saya sering mendengar suara yang berbicara tentang saya.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya.
- `ardi-rewrite-v3-11` (`clarification`, `fallback:missing_fact`): raw_issues=['validator:missing_fact', 'missing_clarification_request'] | delivered_issues=[]
  - raw: Pertanyaan ini berisi informasi tentang "command hallucination" (hallucination) dan "calling name", tetapi tidak memenuhi tugas yang diminta.
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?

### `qwen3-1.7b` (`dialogs_v2`)
- `ardi-rewrite-v3-02` (`clarification`, `fallback:role_violation`): raw_issues=['validator:extra_claim', 'validator:missing_fact', 'banned_role_phrase', 'missing_clarification_request'] | delivered_issues=[]
  - raw: Mas, itu tetangga Bapak yang nelpon, ya?
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?
- `ardi-rewrite-v3-06` (`profile`, `fallback:missing_fact`): raw_issues=['missing_required_fact:voice_content', 'validator:missing_fact'] | delivered_issues=[]
  - raw: Suara itu tidak terdengar jelas, tapi kadang saya merasa ada kekuatan yang menghampirinya.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya.
- `ardi-rewrite-v3-10` (`profile`, `fallback:missing_fact`): raw_issues=['missing_required_fact:voice_content', 'validator:missing_fact'] | delivered_issues=[]
  - raw: Tidak, hanya suara yang mengingatkan saya untuk berhenti.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya.
- `ardi-rewrite-v3-11` (`clarification`, `fallback:missing_fact`): raw_issues=['validator:missing_fact', 'missing_clarification_request'] | delivered_issues=[]
  - raw: Apakah itu command hallucination atau hanya panggilan nama, Mas?
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?
- `ardi-rewrite-v3-12` (`profile`, `fallback:missing_fact`): raw_issues=['missing_required_fact:voice_content', 'validator:missing_fact'] | delivered_issues=[]
  - raw: Saya tidak tahu siapa yang mengucapkan suara itu.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya. Saya belum bisa memastikan siapa yang punya suara itu.
