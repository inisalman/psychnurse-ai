# Scorecard Ekspektasi Per Giliran SP1 Ardi

Evaluasi otomatis terhadap `rewrite_turn_expectations.json` (split development/terbuka; held-out disegel).

| Runtime | Split | Model Calls | Raw Fidelity | Delivered Pass | Non-Trivial Rewrite | Exact Copy | Fallback | Median / p95 (s) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `rules` | `open` | 0 | n/a | 11/12 (92%) | n/a | 0 | 0/0 | n/a |
| `rules` | `open` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |
| `rules` | `dialogs_v2` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |
| `rules` | `dialogs_v2` | 0 | n/a | 12/12 (100%) | n/a | 0 | 0/0 | n/a |

## Rincian Kegagalan (Raw & Delivered)

### `rules` (`open`)
- `reg_negation_voice` (`profile`, `skipped_rule_only`): raw_issues=None | delivered_issues=['negation_not_addressed']
  - delivered: Kadang saya mendengar suara seperti ada yang memanggil nama saya.
