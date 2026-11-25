# Evidence Registry Tambahan: SP2–SP4 Halusinasi Auditori

Status: `pending_human_review` (selaras dengan [RD-001](../pilot_v1/REVIEW_DECISIONS.md) dan [PRD](../../../docs/PRD.md)).  
Sumber terdata di [`data/evidence/pilot_v1/sources.json`](../pilot_v1/sources.json) (`SRC-003` Martono 2020, `SRC-004` Suwastini 2022). Tidak ada teks naratif pasien nyata yang disalin; seluruh fakta pasien dan dialog bersifat `original_synthetic`.

## Ringkasan Pemetaan (RD-001)

| SP | `skill_id` | Evidence IDs | Batas Penerimaan Utama |
| --- | --- | --- | --- |
| **SP2** | `penggunaan_obat` | `EV-011`, `EV-012`, `EV-013` | Pasien tidak pernah mengarang nama/dosis obat, tidak merekomendasikan perubahan terapi, dan diskusi tidak membuktikan obat sudah diminum atau suara langsung hilang. |
| **SP3** | `bercakap_cakap` | `EV-014`, `EV-015` | Pasien tetap dalam peran, relevan dengan alur percakapan & keadaan hubungan, menghormati batas kesiapan (`openness <= 30` dapat menolak), dan tidak mengklaim suara langsung hilang. |
| **SP4** | `aktivitas_terjadwal` | `EV-016`, `EV-017` | Persetujuan atau pemahaman jadwal dicatat sebagai `discussed_not_performed` dan tidak pernah diklaim sebagai bukti aktivitas fisik telah terlaksana (`not_evaluable`). |

## Catatan Tata Kelola

- Identitas keterampilan (`skill_id`) selalu disimpan terpisah dari nomor urutan SP (`sp_id`) untuk menghormati variasi urutan di rujukan institusional (`EV-008` vs `EV-010`).
- Program obat spesifik (nama obat & dosis mg) pada `ardi_sp2_v1.json` dikunci dengan `approved_for_runtime: false` (`pending_lecturer_review`) sehingga pertanyaan nama/dosis obat spesifik tetap memicu `scenario_review` sampai dosen meninjau dan menyetujuinya secara eksplisit.
- Tidak ada izin redistribusi atau training baru yang diklaim dari `SRC-003`/`SRC-004` melalui file ini; seluruh item berstatus `approved_for_generation: false`.
