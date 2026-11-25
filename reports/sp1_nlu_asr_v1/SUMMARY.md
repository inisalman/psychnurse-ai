# Benchmark Ketahanan ASR-Noise & Hybrid Slot A NLU (Fase 2)

Total kasus uji ASR-noise & parafrasa spontan: **42** (target keluar Fase 2: ≥ 95%, tanpa regresi di 24 kasus terbuka; `held_out.json` tetap disegel).

| Varian NLU | Lulus | Akurasi | Median Latensi (ms) | Status Gate (≥ 95%) |
| --- | ---: | ---: | ---: | --- |
| `rule_asr_hardened` | 39/42 | 92.9% | 0.085 ms | **BELOW TARGET** |
| `hybrid_slot_a` | 42/42 | 100.0% | 0.344 ms | **PASS** |

## Rincian per Kelompok

### `rule_asr_hardened`
- `negation`: 6/6 (100%)
- `negation_trap`: 4/4 (100%)
- `safety`: 6/6 (100%)
- `quote`: 3/3 (100%)
- `tone`: 9/9 (100%)
- `paraphrase`: 9/12 (75%)
- `abstention`: 2/2 (100%)
- Kegagalan:
  - `asr_int_06` (`paraphrase`): `di kondisi kayak gimana suara itu paling sering keluar` → ['intent=None!=expected_trigger']
  - `asr_int_08` (`paraphrase`): `apakah bapak jadi deg degan gelisah atau ketakutan` → ['intent=None!=expected_emotion']
  - `asr_int_12` (`paraphrase`): `istirahatnya keganggu gak pak badan terasa lemas` → ['intent=None!=expected_sleep']

### `hybrid_slot_a`
- `negation`: 6/6 (100%)
- `negation_trap`: 4/4 (100%)
- `safety`: 6/6 (100%)
- `quote`: 3/3 (100%)
- `tone`: 9/9 (100%)
- `paraphrase`: 12/12 (100%)
- `abstention`: 2/2 (100%)
- Kegagalan: **0**
