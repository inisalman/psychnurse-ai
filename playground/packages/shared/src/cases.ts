import type { WardCaseDefinition } from "./types.js";

// Data kasus bangsal bersumber dari docs/PRD.md, docs/sp1-ardi/SPEC.md, dan docs/hdr-sari/SPEC.md.
// Penambahan diagnosis atau pasien baru cukup menambah/mengaktifkan entri pada array ini.
export const WARD_CASES: WardCaseDefinition[] = [
  {
    id: "ardi_halusinasi",
    diagnosisId: "halusinasi",
    backendProfileId: "PSY-AH-001",
    diagnosisCode: "HAL-01",
    diagnosisLabel: "Halusinasi Auditori",
    status: "available",
    patientName: "Ardi",
    patientAge: 32,
    patientGender: "Laki-laki",
    salutation: "Pak Ardi",
    portraitUrl: "/assets/portraits/ardi.png",
    spriteKey: "npc_ardi",
    voiceCharacter: "patient_ardi",
    ambientBubble: "...Suara itu lagi...",
    activeSpLabel: "SP1-SP4 (Fokus awal: SP1)",
    locationHint:
      "Terakhir terlihat duduk santai di dekat bangku sisi barat Taman Bangsal.",
    npcSpawn: {
      tileX: 10,
      tileY: 21,
      section: "outdoor",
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
        summary:
          "Diskusi pemahaman obat, hambatan, dan jadwal rutin sesuai program.",
      },
      {
        spId: "SP3",
        label: "Bercakap-cakap",
        summary:
          "Melatih mengalihkan perhatian dengan bercakap bersama orang lain.",
      },
      {
        spId: "SP4",
        label: "Aktivitas Terjadwal",
        summary:
          "Menyusun rencana aktivitas sederhana sesuai minat dan waktu luang.",
      },
    ],
    clinicalBoundaries: [
      "Simulasi pendidikan keperawatan jiwa, bukan diagnosis atau perawatan pasien nyata.",
      "Di luar lingkup SP1: menetapkan atau mengubah obat, serta menganggap suara hilang setelah satu latihan.",
      "Hal yang belum dikaji (misal detail obat atau risiko lain di luar catatan) tidak boleh diasumsikan sebelum ditanyakan pada sesi.",
    ],
    sourceNote: "Sumber spesifikasi: docs/sp1-ardi/SPEC.md (Pemetaan RD-001 · ACC RD-002).",
    storyBeats: {
      handoverHint:
        "Baik, kamu dampingi Ardi hari ini. Tadi ia bilang ingin cari angin di Taman Bangsal dekat bangku barat.",
      reminderHint:
        "Ardi tadi terlihat di Taman Bangsal dekat bangku barat. Lewat pintu Selasar di tengah ruangan saja ya, lalu dekati pelan-pelan.",
      observationLine:
        "Ardi duduk sendiri di dekat bangku taman. Ia tampak lelah, bahunya sedikit tegang, dan sesekali menoleh ke sekeliling.",
      calmGreetingTemplate:
        '"Selamat pagi, Pak Ardi. Saya perawat {studentName}. Boleh saya menemani sebentar?"',
      directGreetingLabel:
        '"Halo Pak Ardi, lagi dengar suara lagi ya? Ayo langsung kita latihan."',
      directPushbackLine:
        "...Saya lagi capek, Ners. Belum mau langsung disuruh latihan. Tolong pelan-pelan saja ya.",
      directRecoveryLabel:
        '"Maaf Pak Ardi, saya terlalu terburu-buru. Kita bicara santai sesuai kenyamanan Bapak saja ya."',
      calmReplyLine:
        "...Pagi, Ners. Boleh... maaf ya, semalam saya susah tidur lagi karena suara yang memanggil nama saya.",
      directRecoveredReplyLine:
        "...Iya, tidak apa-apa. Semalam saya memang kurang tidur, jadi agak lelah hari ini.",
      stayLocationChoiceLabel:
        '"Kita ngobrol pelan-pelan di sini saja ya kalau Bapak sudah nyaman di taman."',
      stayLocationOpeningLine:
        "Di sini saja tidak apa-apa, Ners. Udaranya segar dan saya cukup nyaman bicara di bangku ini. Ners mau mulai tanya apa dulu?",
      closingPatientLine:
        "Terima kasih ya, Ners, sudah mau mendengarkan dan memberi pilihan tempat yang nyaman hari ini. Saya istirahat sebentar di sini dulu.",
      afterSessionLine:
        "Terima kasih sudah menemani hari ini, Ners. Saya istirahat sebentar di sini dulu ya.",
      afterSessionReplyLabel: "Baik, Pak Ardi. Silakan beristirahat.",
    },
  },
  {
    id: "sari_hdr",
    diagnosisId: "hdr",
    backendProfileId: "PSY-HDR-001",
    diagnosisCode: "HDR-02",
    diagnosisLabel: "Harga Diri Rendah",
    status: "available",
    patientName: "Sari",
    patientAge: 27,
    patientGender: "Perempuan",
    salutation: "Mbak Sari",
    portraitUrl: "/assets/portraits/sari.png",
    spriteKey: "npc_sari",
    voiceCharacter: "patient_sari",
    ambientBubble: "...Kayaknya saya nggak bisa...",
    activeSpLabel: "SP1-SP4 (Fokus awal: SP1)",
    locationHint:
      "Terakhir terlihat duduk pelan seorang diri di dekat Meja Aktivitas 3 Ruang TAK (Indoor Tengah).",
    npcSpawn: {
      tileX: 13,
      tileY: 12,
      section: "indoor",
      areaLabel: "Ruang Aktivitas / TAK (Meja 3)",
    },
    handoverSummary:
      "Sari (27 tahun, pasien simulasi fiktif, SDKI D.0086 Harga Diri Rendah Kronis) merasa tidak berguna dan sering menyalahkan diri sendiri sejak diberhentikan dari pekerjaannya enam bulan lalu. Ia pemalu, cenderung menunduk, takut gagal mencoba hal baru, dan peka bila dibandingkan dengan orang lain.",
    approachNotes: [
      "Gunakan nada tenang, hangat, tidak menyalahkan, dan hindari membandingkan Sari dengan pasien lain.",
      "Gali kemampuan serta aspek positif sederhana yang masih sanggup ia lakukan sebelum memilih latihan.",
      "Berikan pujian yang konkret dan realistis atas langkah kecil, dan hormati bila ia menyatakan belum siap berlatih.",
    ],
    spGoals: [
      "Mengkaji penilaian diri negatif, faktor pencetus, perasaan malu/sedih, serta mengidentifikasi kemampuan dan aspek positif Sari.",
      "Membantu Sari memilih kegiatan ke-1 yang realistis (merapikan tempat tidur / melipat selimut) dan menjelaskan langkahnya secara sederhana.",
      "Memandu latihan verbal bila Sari bersedia, memberi pujian realistis, mengevaluasi perasaan, serta menyepakati rencana jadwal harian.",
    ],
    spRoadmap: [
      {
        spId: "SP1",
        label: "Aspek Positif & Latih 1",
        summary:
          "Kaji HDR, gali kemampuan positif, latih kegiatan ke-1 (merapikan tempat tidur), dan susun rencana jadwal.",
      },
      {
        spId: "SP2",
        label: "Latih Kemampuan 2",
        summary:
          "Evaluasi jadwal ke-1 lalu latih kemampuan ke-2 (menyapu ringan / merapikan meja ruang aktivitas).",
      },
      {
        spId: "SP3",
        label: "Latih Kemampuan 3",
        summary:
          "Evaluasi jadwal ke-1 & ke-2 lalu latih kemampuan ke-3 (mencuci gelas dan piring sendiri).",
      },
      {
        spId: "SP4",
        label: "Latih Kemampuan 4",
        summary:
          "Evaluasi jadwal keseluruhan lalu latih kemampuan ke-4 (catatan positif harian / menyapa ringan).",
      },
    ],
    clinicalBoundaries: [
      "Simulasi pendidikan keperawatan jiwa (SDKI D.0086 / SLKI L.09069 / SIKI I.09308), bukan diagnosis atau terapi pasien nyata.",
      "Pelaksanaan fisik kegiatan di bangsal tidak dapat dievaluasi dari percakapan verbal (physical_execution = not_evaluable).",
      "Jangan mengklaim harga diri langsung pulih penuh setelah satu sesi, dan jangan menebak/mengubah nama maupun dosis obat.",
    ],
    sourceNote:
      "Sumber spesifikasi: docs/hdr-sari/SPEC.md (Usulan Pemetaan RD-003 · Draft Review Klinis).",
    storyBeats: {
      handoverHint:
        "Baik, kamu dampingi Sari hari ini. Tadi ia terlihat duduk pelan sendirian di Ruang Aktivitas / TAK dekat Meja 3, tidak jauh dari Nurse Station.",
      reminderHint:
        "Sari ada di Ruang Aktivitas / TAK dekat Meja 3 di sebelah timur Nurse Station. Dekati pelan-pelan tanpa terburu-buru ya.",
      observationLine:
        "Sari duduk sendiri di pinggir Meja Aktivitas 3 sambil menunduk memandangi tangannya. Ia tampak pemalu dan ragu bergabung dengan sekitar.",
      calmGreetingTemplate:
        '"Selamat pagi, Mbak Sari. Saya perawat {studentName}. Boleh saya duduk menemani Mbak sebentar?"',
      directGreetingLabel:
        '"Halo Mbak Sari, kenapa murung terus? Lihat pasien lain sudah aktif, ayo langsung latihan."',
      directPushbackLine:
        "...Maaf, Ners, saya merasa dibanding-bandingkan. Saya lagi kurang percaya diri, tolong pelan-pelan saja ya.",
      directRecoveryLabel:
        '"Maaf Mbak Sari, ucapan saya tadi kurang tepat. Saya tidak bermaksud membandingkan, kita ngobrol santai sesuai kenyamanan Mbak ya."',
      calmReplyLine:
        "...Pagi, Ners. Boleh... maaf ya kalau saya agak diam, saya cuma masih sering merasa kurang berguna di sini.",
      directRecoveredReplyLine:
        "...Iya, tidak apa-apa, Ners. Saya memang masih agak malu dan takut salah kalau mulai bicara.",
      stayLocationChoiceLabel:
        '"Kita ngobrol pelan-pelan di Meja Aktivitas ini saja ya kalau Mbak sudah cukup nyaman di sini."',
      stayLocationOpeningLine:
        "Di meja ini cukup nyaman kok, Ners, kebetulan sedang tidak ramai. Ners mau mulai ngobrol soal apa dulu?",
      closingPatientLine:
        "Terima kasih ya, Ners, sudah mau mendengarkan saya tanpa menghakimi hari ini. Saya istirahat sebentar di sini dulu.",
      afterSessionLine:
        "Terima kasih sudah menemani dan menghargai saya hari ini, Ners. Saya duduk santai sebentar di sini dulu ya.",
      afterSessionReplyLabel: "Baik, Mbak Sari. Silakan beristirahat.",
    },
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
