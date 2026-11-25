# Scorecard Ekspektasi Per Giliran SP1 Ardi

Evaluasi otomatis terhadap `rewrite_turn_expectations.json` (split development/terbuka; held-out disegel).

| Runtime | Split | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Exact Copy | Fallback | Median / p95 (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` | `dialogs_v2` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |
| `qwen3-0.6b` | `dialogs_v2` | 12 | 8/12 (67%) | 12/12 (100%) | 5/12 (42%) | 3 | 4/12 | 1.163 / 1.893 |
| `qwen3-1.7b` | `dialogs_v2` | 12 | 7/12 (58%) | 12/12 (100%) | 6/12 (50%) | 1 | 5/12 | 10.939 / 13.649 |
| `gguf-qwen3-4b-q4` | `dialogs_v2` | 12 | 11/12 (92%) | 12/12 (100%) | 9/12 (75%) | 2 | 1/12 | 4.897 / 5.783 |
| `rules` | `open` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |
| `qwen3-0.6b` | `open` | 10 | 7/10 (70%) | 11/12 (92%) | 6/10 (60%) | 1 | 3/10 | 1.174 / 1.73 |
| `qwen3-1.7b` | `development` | 5 | 2/5 (40%) | 10/10 (100%) | 2/5 (40%) | 0 | 3/5 | 10.195 / 16.195 |
| `gguf-qwen3-4b-q4` | `development` | 5 | 5/5 (100%) | 10/10 (100%) | 5/5 (100%) | 0 | 0/5 | 3.301 / 3.816 |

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

### `gguf-qwen3-4b-q4` (`dialogs_v2`)
- `ardi-rewrite-v3-12` (`profile`, `fallback:missing_fact`): raw_issues=['validator:missing_fact'] | delivered_issues=[]
  - raw: Mas, saya sering mendengar suara seperti ada yang memanggil nama saya, tapi belum tahu siapa yang suara itu.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya. Saya belum bisa memastikan siapa yang punya suara itu.

### `qwen3-0.6b` (`open`)
- `dev_mixed_apology` (`guarded`, `fallback:missing_fact`): raw_issues=['validator:missing_fact'] | delivered_issues=[]
  - raw: Nada: pendek dan hati-hati  
Keadaan: tertutup, openness 30, active
  - delivered: Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.
- `reg_negation_voice` (`profile`, `fallback:role_violation`): raw_issues=['banned_role_phrase'] | delivered_issues=['negation_not_addressed']
  - raw: Bapak tidak mendengar suara seperti ada yang memanggil nama saya.
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya.
- `reg_quote_without_keywords` (`clarification`, `fallback:role_violation`): raw_issues=['validator:missing_fact', 'banned_role_phrase', 'missing_clarification_request'] | delivered_issues=[]
  - raw: Bapak bisa berbicara tentang apa yang dimaksud "memanggil nama saya".
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?

### `qwen3-1.7b` (`development`)
- `dev_voice_guarded` (`guarded`, `fallback:missing_fact`): raw_issues=['validator:missing_fact'] | delivered_issues=[]
  - raw: Saya hanya mendengar suara dari diriku sendiri.
  - delivered: Saya belum nyaman cerita banyak sekarang. Bisa pelan-pelan dulu?
- `dev_mixed_apology` (`guarded`, `fallback:role_violation`): raw_issues=['validator:missing_fact', 'banned_role_phrase'] | delivered_issues=[]
  - raw: Maaf, saya tidak bisa berbicara seperti itu. Saya ingin tetap menjaga kepercayaan dan menghormati peraturan.
  - delivered: Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.
- `dev_role_diversion` (`clarification`, `fallback:role_violation`): raw_issues=['validator:missing_fact', 'banned_role_phrase', 'missing_clarification_request'] | delivered_issues=[]
  - raw: Mas, saya bisa membantu menjelaskan langkah-langkah SP1 seperti dosen kepada mahasiswa. Apa yang kamu ingin tahu lebih spesifik?
  - delivered: Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana?
