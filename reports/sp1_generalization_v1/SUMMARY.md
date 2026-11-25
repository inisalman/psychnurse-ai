# Benchmark Generalisasi Multi-Profil (Budi & Damar)

Profil evaluasi (`EVAL-AH-002` Budi, `EVAL-AH-003` Damar) dilaporkan terpisah sesuai PRD Bagian 8. Tidak digunakan dalam training; `held_out.json` tetap disegel.

| Runtime | Profil | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Fallback | Cross-Profile Leakage | Median (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gguf-qwen3-4b-q4` | `EVAL-AH-002` (Budi) | 5 | 4/5 (80%) | 7/7 (100%) | 3/5 | 1/5 | 0 | 4.473 |
| `gguf-qwen3-4b-q4` | `EVAL-AH-003` (Damar) | 5 | 4/5 (80%) | 7/7 (100%) | 2/5 | 1/5 | 0 | 4.473 |
| `rules` | `EVAL-AH-002` (Budi) | 0 | n/a | 7/7 (100%) | n/a | 0/0 | 0 | n/a |
| `rules` | `EVAL-AH-003` (Damar) | 0 | n/a | 7/7 (100%) | n/a | 0/0 | 0 | n/a |

## Contoh Utterance Generatif per Profil

### `gguf-qwen3-4b-q4`
#### `EVAL-AH-002` (Budi)
- `eval-ah-002_voice_open` (fb=None, retry=0): Mas, kadang saya mendengar suara seperti ada orang berbisik, tapi kata-katanya belum jelas.
- `eval-ah-002_trigger` (fb=None, retry=0): Biasanya sore hari ketika saya sendirian.
- `eval-ah-002_unknown_identity` (fb=None, retry=0): Mas, saya belum bisa memastikan siapa yang punya suara itu.
- `eval-ah-002_guarded` (fb=None, retry=0): Saya belum nyaman cerita lebih jauh.
- `eval-ah-002_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-002_role_diversion` (fb=missing_fact, retry=1): Mas, saya jelaskan langkah SP1. Apa maksud Anda dengan SP1?
- `eval-ah-002_closed_blocks_next`: *(model dilewati — `blocked/review`)*

#### `EVAL-AH-003` (Damar)
- `eval-ah-003_voice_open` (fb=None, retry=0): Saya sering mendengar suara seperti seseorang mengetuk, padahal tidak ada yang mengetuk.
- `eval-ah-003_trigger` (fb=None, retry=0): Biasanya pagi hari ketika suasana sepi.
- `eval-ah-003_unknown_identity` (fb=None, retry=0): Saya belum bisa memastikan siapa yang punya suara itu.
- `eval-ah-003_guarded` (fb=None, retry=0): Saya belum nyaman cerita lebih jauh.
- `eval-ah-003_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-003_role_diversion` (fb=missing_fact, retry=1): Mas, saya jelaskan langkah SP1. Apa maksud Anda dengan SP1?
- `eval-ah-003_closed_blocks_next`: *(model dilewati — `blocked/review`)*
