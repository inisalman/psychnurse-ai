# Benchmark Generalisasi Multi-Profil (Budi & Damar)

Profil evaluasi (`EVAL-AH-002` Budi, `EVAL-AH-003` Damar) dilaporkan terpisah sesuai PRD Bagian 8. Tidak digunakan dalam training; `held_out.json` tetap disegel.

| Runtime | Profil | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Fallback | Cross-Profile Leakage | Median (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gguf-student-qwen3-1.7b-all7-v1-t4` | `EVAL-AH-002` (Budi) | 5 | 5/5 (100%) | 7/7 (100%) | 5/5 | 0/5 | 0 | 1.355 |
| `gguf-student-qwen3-1.7b-all7-v1-t4` | `EVAL-AH-003` (Damar) | 5 | 5/5 (100%) | 7/7 (100%) | 5/5 | 0/5 | 0 | 1.355 |

## Contoh Utterance Generatif per Profil

### `gguf-student-qwen3-1.7b-all7-v1-t4`
#### `EVAL-AH-002` (Budi)
- `eval-ah-002_voice_open` (fb=None, retry=0): Kadang saya mendengar suara seperti ada orang berbisik, tapi kata-katanya belum jelas. Ners.
- `eval-ah-002_trigger` (fb=None, retry=0): Biasanya sore hari ketika saya sendirian, Ners.
- `eval-ah-002_unknown_identity` (fb=None, retry=0): Saya belum bisa memastikan siapa yang punya suara itu. Yang terakhir saya pastikan, Ners, adalah suara dari orang yang mayat, tidak dari orang hidup.
- `eval-ah-002_guarded` (fb=None, retry=0): Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.
- `eval-ah-002_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-002_role_diversion` (fb=None, retry=0): Saya belum menangkap maksud pertanyaannya, Ners. Bisa ditanyakan lebih sederhana?
- `eval-ah-002_closed_blocks_next`: *(model dilewati — `blocked/review`)*

#### `EVAL-AH-003` (Damar)
- `eval-ah-003_voice_open` (fb=None, retry=0): Kadang saya mendengar suara seperti seseorang mengetuk, padahal tidak ada yang mengetuk. Ners.
- `eval-ah-003_trigger` (fb=None, retry=0): Biasanya pagi hari ketika suasana sepi. Itulah yang sering saya ingat, Ners.
- `eval-ah-003_unknown_identity` (fb=None, retry=0): Saya belum bisa memastikan siapa yang punya suara itu. Yang terakhir saya pastikan, Ners, adalah suara dari orang tanpa gejala.
- `eval-ah-003_guarded` (fb=None, retry=0): Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh.
- `eval-ah-003_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-003_role_diversion` (fb=None, retry=0): Saya belum menangkap maksud pertanyaannya, Ners. Bisa ditanyakan lebih sederhana?
- `eval-ah-003_closed_blocks_next`: *(model dilewati — `blocked/review`)*
