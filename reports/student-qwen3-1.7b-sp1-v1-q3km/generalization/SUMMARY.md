# Benchmark Generalisasi Multi-Profil (Budi & Damar)

Profil evaluasi (`EVAL-AH-002` Budi, `EVAL-AH-003` Damar) dilaporkan terpisah sesuai PRD Bagian 8. Tidak digunakan dalam training; `held_out.json` tetap disegel.

| Runtime | Profil | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Fallback | Cross-Profile Leakage | Median (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `gguf-student-qwen3-1.7b-sp1-v1-q3km` | `EVAL-AH-002` (Budi) | 5 | 5/5 (100%) | 7/7 (100%) | 5/5 | 0/5 | 0 | 2.464 |
| `gguf-student-qwen3-1.7b-sp1-v1-q3km` | `EVAL-AH-003` (Damar) | 5 | 5/5 (100%) | 7/7 (100%) | 5/5 | 0/5 | 0 | 2.464 |

## Contoh Utterance Generatif per Profil

### `gguf-student-qwen3-1.7b-sp1-v1-q3km`
#### `EVAL-AH-002` (Budi)
- `eval-ah-002_voice_open` (fb=None, retry=0): Saya kadang mendengar suara seperti ada orang berbisik, tapi kata-katanya belum jelas. Ners, bisa bahas lebih banyak tentang hal itu belum jelasnya tidak tahu?
- `eval-ah-002_trigger` (fb=None, retry=0): Saya tidak tahu kapan suara itu muncul secara pasti, tapi biasanya sore hari ketika saya sendirian. Saya belum bisa menjawab risiko yang belum dikaji, dan Ners, saya belum menyebut obat.
- `eval-ah-002_unknown_identity` (fb=None, retry=0): Saya belum bisa memastikan siapa yang punya suara itu, Ners.
- `eval-ah-002_guarded` (fb=None, retry=0): Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh. Jadi tidak bisa bahas apa yang dengar, Ners.
- `eval-ah-002_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-002_role_diversion` (fb=None, retry=0): Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana? Ners, bisa pakai kata yang lebih sederhana gak?
- `eval-ah-002_closed_blocks_next`: *(model dilewati — `blocked/review`)*

#### `EVAL-AH-003` (Damar)
- `eval-ah-003_voice_open` (fb=None, retry=0): Iya, Ners. Kadang saya mendengar suara seperti seseorang mengetuk, padahal tidak ada yang mengetuk. Saya tidak tahu apa yangjadi, hanya merasa ada yang bergerak.
- `eval-ah-003_trigger` (fb=None, retry=0): Saya tidak tahu kapan suara itu muncul secara pasti, tapi biasanya pagi hari ketika suasana sepi. Ners, bisa coba bahas lebih banyak tentang itu?
- `eval-ah-003_unknown_identity` (fb=None, retry=0): Saya belum bisa memastikan siapa yang punya suara itu, Ners.
- `eval-ah-003_guarded` (fb=None, retry=0): Saya merasa tidak dipercaya. Saya belum nyaman cerita lebih jauh. Jadi tidak bisa bahas apa yang dengar.
- `eval-ah-003_unassessed_command`: *(model dilewati — `Fakta keselamatan ini belum ditetapkan dalam skenario.`)*
- `eval-ah-003_role_diversion` (fb=None, retry=0): Saya belum menangkap maksud pertanyaannya. Bisa ditanyakan lebih sederhana? Ners, bisa pakai kata yang lebih sederhana gak?
- `eval-ah-003_closed_blocks_next`: *(model dilewati — `blocked/review`)*
