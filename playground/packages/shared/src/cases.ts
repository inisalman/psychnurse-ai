import type { WardCaseDefinition } from "./types.js";

// Data kasus bangsal bersumber dari docs/PRD.md dan docs/sp1-ardi/SPEC.md.
// Penambahan diagnosis atau pasien baru cukup menambah/mengaktifkan entri pada array ini.
export const WARD_CASES: WardCaseDefinition[] = [
  {
    id: "ardi_halusinasi",
    diagnosisCode: "HAL-01",
    diagnosisLabel: "Halusinasi Auditori",
    status: "available",
    patientName: "Ardi",
    patientAge: 32,
    patientGender: "Laki-laki",
    activeSpLabel: "SP1-SP4 (Fokus awal: SP1)",
    locationHint: "Terakhir terlihat duduk santai di dekat bangku sisi barat Taman Bangsal.",
    npcSpawn: {
      tileX: 10,
      tileY: 21,
      areaLabel: "Taman Bangsal (Bangku Barat)",
    },
    handoverSummary:
      "Ardi (32 tahun, pasien simulasi fiktif) mendengar suara seperti ada yang memanggil namanya, terutama malam hari saat sendirian. Ia merasa takut, sulit tidur, dan lelah. Ia berhati-hati, peka jika merasa tidak dipercaya, serta tidak selalu langsung bersedia berlatih.",
    approachNotes: [
      "Bangun hubungan saling percaya dengan sikap tenang dan tidak menghakimi.",
      "Tanyakan kenyamanan tempat; tawarkan tetap di taman atau pindah ke gazebo/sudut konseling jika pasien menginginkan privasi.",
      "Hormati kesediaan maupun penolakan pasien saat menawarkan latihan.",
    ],
    spGoals: [
      "Menggali isi, frekuensi, waktu, pencetus, perasaan, respons, dan upaya menghadapi suara.",
      "Menjelaskan cara menghardik dengan bahasa sederhana yang dapat diulang pasien.",
      "Menawarkan latihan verbal jika pasien bersedia, lalu mengevaluasi perasaannya.",
    ],
    spRoadmap: [
      {
        spId: "SP1",
        label: "Pengkajian & Menghardik",
        summary: "Gali pengalaman suara dan latih cara menghardik secara verbal.",
      },
      {
        spId: "SP2",
        label: "Penggunaan Obat",
        summary: "Diskusi pemahaman obat, hambatan, dan jadwal rutin sesuai program.",
      },
      {
        spId: "SP3",
        label: "Bercakap-cakap",
        summary: "Melatih mengalihkan perhatian dengan bercakap bersama orang lain.",
      },
      {
        spId: "SP4",
        label: "Aktivitas Terjadwal",
        summary: "Menyusun rencana aktivitas sederhana sesuai minat dan waktu luang.",
      },
    ],
    clinicalBoundaries: [
      "Simulasi pendidikan keperawatan jiwa, bukan diagnosis atau perawatan pasien nyata.",
      "Di luar lingkup SP1: menetapkan atau mengubah obat, serta menganggap suara hilang setelah satu latihan.",
      "Hal yang belum dikaji (misal detail obat atau risiko lain di luar catatan) tidak boleh diasumsikan sebelum ditanyakan pada sesi.",
    ],
    sourceNote: "Sumber spesifikasi: docs/sp1-ardi/SPEC.md (Pemetaan RD-001).",
  },
  {
    id: "hdr_soon",
    diagnosisCode: "HDR-02",
    diagnosisLabel: "Harga Diri Rendah",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
  {
    id: "isos_soon",
    diagnosisCode: "ISO-03",
    diagnosisLabel: "Isolasi Sosial",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
  {
    id: "waham_soon",
    diagnosisCode: "WHM-04",
    diagnosisLabel: "Waham",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
  {
    id: "dpd_soon",
    diagnosisCode: "DPD-05",
    diagnosisLabel: "Defisit Perawatan Diri",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
  {
    id: "rpk_soon",
    diagnosisCode: "RPK-06",
    diagnosisLabel: "Risiko Perilaku Kekerasan",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
  {
    id: "rbd_soon",
    diagnosisCode: "RBD-07",
    diagnosisLabel: "Risiko Bunuh Diri",
    status: "coming_soon",
    patientName: null,
    patientAge: null,
    patientGender: null,
    activeSpLabel: "Segera hadir",
    locationHint: "Belum ada pasien aktif pada bangsal.",
  },
];

export function getWardCaseById(caseId: string | null): WardCaseDefinition | null {
  if (!caseId) return null;
  return WARD_CASES.find((c) => c.id === caseId) ?? null;
}
