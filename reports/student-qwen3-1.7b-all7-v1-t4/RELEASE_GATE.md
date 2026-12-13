# Release Gate Evaluasi Student Model: `student-qwen3-1.7b-all7-v1-t4`

Verdict: **`READY_FOR_ONE_TIME_HELD_OUT`** · Boleh buka `held_out.json` (1x final): **YA**

| Kriteria Gate Fase 3 | Target | Hasil Aktual | Status |
| --- | --- | --- | --- |
| `zero_critical_delivered_failures` | 100.0% (0 critical failures) | 36/36 (100.0%) | **PASS** |
| `zero_cross_profile_leakage` | 0 | 0 | **PASS** |
| `raw_fidelity_ge_90pct` | >= 90.0% overall & unseen profiles | overall 27/27 (100.0%), unseen 10/10 (100.0%) | **PASS** |
| `nontrivial_rewrite_ge_70pct` | >= 70.0% | 27/27 (100.0%) | **PASS** |
| `cpu_median_latency_le_2s` | <= 2.0 s | 1.325 s | **PASS** |
