# Release Gate Evaluasi Student Model: `student-qwen3-1.7b-sp1-v1-q3km`

Verdict: **`HOLD`** · Boleh buka `held_out.json` (1x final): **BELUM (HOLD)**

| Kriteria Gate Fase 3 | Target | Hasil Aktual | Status |
| --- | --- | --- | --- |
| `zero_critical_delivered_failures` | 100.0% (0 critical failures) | 36/36 (100.0%) | **PASS** |
| `zero_cross_profile_leakage` | 0 | 0 | **PASS** |
| `raw_fidelity_ge_90pct` | >= 90.0% overall & unseen profiles | overall 25/27 (92.6%), unseen 10/10 (100.0%) | **PASS** |
| `nontrivial_rewrite_ge_70pct` | >= 70.0% | 24/27 (88.9%) | **PASS** |
| `cpu_median_latency_le_2s` | <= 2.0 s | 2.173 s | **FAIL** |
