// Kontrak adapter sesi percakapan pasien (siap dihubungkan ke endpoint LLM PsychNurse).
// Saat ini menyediakan responder pratinjau lokal berbasis fakta docs/sp1-ardi/SPEC.md
// agar alur UI percakapan 2 arah (Mahasiswa <-> Pasien) + Voice dapat diuji penuh.

export interface SessionTranscriptTurn {
  id: string;
  speaker: "student" | "patient";
  speakerName: string;
  text: string;
  timestamp: number;
  viaVoice?: boolean;
}

export interface PatientReplyResult {
  replyText: string;
  mode: "preview_local" | "live_llm";
}

export interface PatientSessionAdapter {
  readonly modeLabel: string;
  sendStudentTurn(params: {
    caseId: string;
    locationLabel: string;
    studentName: string;
    studentText: string;
    history: SessionTranscriptTurn[];
  }): Promise<PatientReplyResult>;
}

function buildArdiPreviewReply(studentText: string, locationLabel: string): string {
  const t = studentText.toLowerCase();

  if (/(halusinasi|suara|dengar|isi|bilang apa|ngomong apa)/.test(t)) {
    return "Suaranya seperti ada yang memanggil nama saya, Sus. Biasanya muncul malam hari waktu saya sendirian, jadinya saya takut dan susah tidur.";
  }

  if (/(kapan|sering|frekuensi|berapa kali|waktu|pencetus|muncul)/.test(t)) {
    return "Beberapa kali dalam seminggu, paling sering pas malam hari kalau kamar sudah sepi dan saya sendirian.";
  }

  if (/(perasaan|rasanya|takut|sedih|cemas|lelah|capek|tidur)/.test(t)) {
    return "Saya takut dan capek sekali, Sus. Karena kepikiran suara itu terus, tidur saya terganggu terus semalam.";
  }

  if (/(biasanya|ngapain|respons|cara|mengatasi|tutup telinga|diam)/.test(t)) {
    return "Biasanya saya cuma diam atau tutup telinga sambil coba tidur, tapi belum terlalu membantu, Sus.";
  }

  if (/(hardik|menghardik|pergi|usir|latihan|coba|ucapkan)/.test(t)) {
    return "Oh, jadi kalau suaranya muncul saya bisa tutup telinga sambil bilang pergi, saya tidak mau dengar karena itu tidak nyata ya, Sus? Boleh, saya mau coba pelan-pelan.";
  }

  if (/(terima kasih|pamit|cukup|tutup|istirahat|sampai jumpa|selesai)/.test(t)) {
    return "Terima kasih ya, Sus, sudah mau mendengarkan saya pelan-pelan di sini. Saya merasa sedikit lebih lega sekarang.";
  }

  if (/(obat|dosis|resep)/.test(t)) {
    return "Soal obat saya belum hafal nama dan dosis pastinya, Sus. Tadi saya lebih kepikiran soal suara yang suka muncul malam hari.";
  }

  if (/(nyaman|tempat|gazebo|konseling|taman|duduk)/.test(t)) {
    return `Di ${locationLabel} ini cukup nyaman buat saya, Sus. Saya bisa cerita pelan-pelan di sini.`;
  }

  return "Iya, Sus... saya dengar. Maaf kalau saya agak pelan jawabnya, saya masih agak lelah karena semalam kurang tidur. Boleh ditanya pelan-pelan saja.";
}

export const previewArdiAdapter: PatientSessionAdapter = {
  modeLabel: "Pratinjau Alur Voice (Siap Hubungkan ke LLM)",
  async sendStudentTurn({ studentText, locationLabel }) {
    // Jeda singkat alami untuk menyimulasikan waktu pikir respons LLM
    await new Promise((resolve) => window.setTimeout(resolve, 650));
    return {
      replyText: buildArdiPreviewReply(studentText, locationLabel),
      mode: "preview_local",
    };
  },
};
