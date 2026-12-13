// Adapter sesi percakapan pasien untuk Playground PsychNurse AI.
// Menghubungkan Playground ke backend PsychNurse AI (Student v2 SP1-SP4 + Guardrail Klinis
// + Quote-Verified Debrief) melalui proxy `/api/sim/*` di server Playground, dengan fallback
// otomatis ke responder pratinjau lokal apabila backend simulator sedang tidak aktif.

export type SpId = "SP1" | "SP2" | "SP3" | "SP4";

export interface SpOptionMeta {
  id: SpId;
  shortLabel: string;
  title: string;
}

export const SP_OPTIONS: ReadonlyArray<SpOptionMeta> = [
  { id: "SP1", shortLabel: "SP1", title: "Pengkajian & Menghardik" },
  { id: "SP2", shortLabel: "SP2", title: "Patuh Minum Obat" },
  { id: "SP3", shortLabel: "SP3", title: "Bercakap-cakap" },
  { id: "SP4", shortLabel: "SP4", title: "Aktivitas Terjadwal" },
];

export const HDR_SP_OPTIONS: ReadonlyArray<SpOptionMeta> = [
  { id: "SP1", shortLabel: "SP1", title: "Aspek Positif & Latih 1" },
  { id: "SP2", shortLabel: "SP2", title: "Latih Kemampuan 2" },
  { id: "SP3", shortLabel: "SP3", title: "Latih Kemampuan 3" },
  { id: "SP4", shortLabel: "SP4", title: "Latih Kemampuan 4" },
];

export function getSpOptionsForCase(caseId?: string | null): ReadonlyArray<SpOptionMeta> {
  if (caseId && /hdr|sari/i.test(caseId)) {
    return HDR_SP_OPTIONS;
  }
  return SP_OPTIONS;
}

export type SimRuntimeMode = "live_llm" | "rules_guardrail" | "preview_local";

export interface SessionTranscriptTurn {
  id: string;
  speaker: "student" | "patient";
  speakerName: string;
  text: string;
  timestamp: number;
  viaVoice?: boolean;
  runtimeMode?: SimRuntimeMode;
  routing?: string;
}

export interface SimRewriteMeta {
  mode?: string;
  model?: string;
  sp?: string;
  routing?: string;
  fallback?: string | null;
  retries?: number;
  latency_s?: number;
  reason?: string;
}

export interface SimDebriefCriterion {
  status: string;
  quotes: string[];
  note?: string;
}

export interface SimDebriefVerification {
  verified: boolean;
  issues: string[];
  checked_quotes: number;
  rejected_proposals?: unknown[];
}

export interface SimDebrief {
  sp?: SpId | string;
  skill_id?: string;
  communication: Record<string, SimDebriefCriterion>;
  sp_execution: Record<string, SimDebriefCriterion>;
  practice_status: string;
  next_attempt_suggestion?: {
    action: string;
    targets_criterion?: string;
  };
  summary: string;
  evaluator_version?: string;
  verification?: SimDebriefVerification;
}

export interface SimStatusResponse {
  connected: boolean;
  simUrl?: string;
  mode?: string;
  llm_enabled?: boolean;
  llm_model?: string | null;
  allowed_sps?: string[];
  rewrite_sp_core?: boolean;
  error?: string;
}

export interface SimBackendSession {
  id: string;
  learner: string;
  sp: SpId;
  briefing?: string;
  revision: number;
  state: {
    trust: number;
    distress: number;
    openness: number;
    lifecycle: "active" | "closing" | "closed";
  };
  debrief?: SimDebrief;
}

export interface PatientReplyResult {
  replyText: string | null;
  mode: SimRuntimeMode;
  reviewRequired?: boolean;
  notice?: string | null;
  routing?: string | null;
  rewriteMeta?: SimRewriteMeta | null;
  revision?: number;
  sp?: SpId;
  lifecycle?: "active" | "closing" | "closed";
  debrief?: SimDebrief | null;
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

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/+$/, "");

function getLocalDirectFallbackBase(): string | null {
  if (API_BASE || typeof window === "undefined") return null;
  const { hostname, port, protocol } = window.location;
  const isLocal = hostname === "localhost" || hostname === "127.0.0.1";
  if (!isLocal || port === "2567") return null;
  return `${protocol}//${hostname}:2567`;
}

async function fetchSimApi(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  const primaryUrl = `${API_BASE}${path}`;
  try {
    const resp = await fetch(primaryUrl, init);
    if (resp.status !== 404 && resp.status !== 502 && resp.status !== 504) {
      return resp;
    }
    const fallbackBase = getLocalDirectFallbackBase();
    if (!fallbackBase) return resp;
    return await fetch(`${fallbackBase}${path}`, init);
  } catch (err) {
    const fallbackBase = getLocalDirectFallbackBase();
    if (!fallbackBase) throw err;
    return await fetch(`${fallbackBase}${path}`, init);
  }
}

function normalizeLearnerId(name?: string | null, studentId?: string | null): string {
  const raw = `${(name || "").trim()}${studentId ? `-${studentId.trim()}` : ""}`
    .replace(/\s+/g, " ")
    .trim();
  if (raw.length >= 2) {
    return raw.slice(0, 60);
  }
  return "mahasiswa-playground";
}

function makeRequestId(prefix: string): string {
  const rand = Math.random().toString(36).slice(2, 10);
  return `${prefix}-${Date.now()}-${rand}`;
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

function buildSariPreviewReply(studentText: string, locationLabel: string): string {
  const t = studentText.toLowerCase();

  if (/(aspek positif|hal positif|kemampuan|kelebihan|masih bisa|sanggup)/.test(t)) {
    return "Sebenarnya saya masih sanggup merapikan tempat tidur, menyapu ringan, mencuci piring sendiri, atau menulis catatan kecil, Ners, cuma kadang saya ragu apa itu berarti.";
  }
  if (/(tempat tidur|selimut|sprei|bantal|langkah)/.test(t)) {
    return "Jadi langkahnya merapikan sprei, melipat selimut dengan rapi, lalu menata bantal di tempat tidur ya, Ners? Saya mau coba pelan-pelan.";
  }
  if (/(jadwal|rencana)/.test(t)) {
    return "Baik, Ners, saya setuju memasukkan merapikan tempat tidur ke rencana jadwal pagi untuk dicoba nanti, dan ini memang baru rencana ya.";
  }
  if (/(bagus|hebat|rapi|jelas|apresiasi|bangga)/.test(t)) {
    return "Terima kasih banyak, Ners. Masih agak ragu sedikit, tapi saya merasa sedikit lebih tenang dan dihargai.";
  }
  if (/(perasaan|malu|sedih|minder|tidak berguna|penyebab|kerja)/.test(t)) {
    return "Sejak diberhentikan dari pekerjaan enam bulan lalu, saya sering merasa tidak berguna, malu, dan takut gagal kalau mencoba hal baru, Ners.";
  }
  if (/(nyaman|tempat|gazebo|konseling|meja|taman)/.test(t)) {
    return `Di ${locationLabel} ini cukup nyaman buat saya, Ners. Saya bisa cerita pelan-pelan di sini.`;
  }
  if (/(terima kasih|pamit|cukup|tutup|istirahat|sampai jumpa|selesai)/.test(t)) {
    return "Terima kasih ya, Ners, sudah mau mendengarkan saya tanpa menghakimi hari ini. Saya merasa sedikit lebih lega.";
  }
  return "Iya, Ners... maaf kalau saya agak pelan jawabnya. Saya masih sering ragu dengan diri sendiri, tapi saya mau coba dengar pelan-pelan.";
}

export const previewArdiAdapter: PatientSessionAdapter = {
  modeLabel: "Pratinjau Offline (Fallback Lokal)",
  async sendStudentTurn({ caseId, studentText, locationLabel }) {
    await new Promise((resolve) => window.setTimeout(resolve, 450));
    const replyText = /hdr|sari/i.test(caseId)
      ? buildSariPreviewReply(studentText, locationLabel)
      : buildArdiPreviewReply(studentText, locationLabel);
    return {
      replyText,
      mode: "preview_local",
      reviewRequired: false,
      notice: null,
    };
  },
};

export interface CreateSimSessionResult {
  ok: boolean;
  sessionId: string | null;
  learner: string;
  revision: number;
  sp: SpId;
  briefing: string | null;
  lifecycle: "active" | "closing" | "closed";
  runtimeMode: SimRuntimeMode;
  llmModelLabel: string | null;
  error?: string;
}

export interface SwitchSpResult {
  ok: boolean;
  revision?: number;
  sp?: SpId;
  briefing?: string | null;
  lifecycle?: "active" | "closing" | "closed";
  error?: string;
}

export interface CloseSimSessionResult {
  ok: boolean;
  revision?: number;
  debrief: SimDebrief | null;
  error?: string;
}

export const livePsychNurseAdapter = {
  async checkStatus(): Promise<SimStatusResponse> {
    try {
      const resp = await fetchSimApi("/api/sim/status", { method: "GET" });
      if (!resp.ok) {
        return { connected: false, error: `HTTP ${resp.status}` };
      }
      return (await resp.json()) as SimStatusResponse;
    } catch {
      return { connected: false, error: "Backend simulator tidak terjangkau." };
    }
  },

  async createSession(params: {
    studentName?: string | null;
    studentId?: string | null;
    sp?: SpId;
    caseId?: string | null;
    profileId?: string | null;
  }): Promise<CreateSimSessionResult> {
    const learner = normalizeLearnerId(params.studentName, params.studentId);
    const sp: SpId = params.sp || "SP1";

    try {
      const [status, createResp] = await Promise.all([
        this.checkStatus(),
        fetchSimApi("/api/sim/create", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            learner,
            sp,
            ...(params.caseId ? { case_id: params.caseId } : {}),
            ...(params.profileId ? { profile_id: params.profileId } : {}),
          }),
        }),
      ]);

      if (!createResp.ok) {
        const errBody = (await createResp.json().catch(() => ({}))) as {
          error?: string;
        };
        return {
          ok: false,
          sessionId: null,
          learner,
          revision: 0,
          sp,
          briefing: null,
          lifecycle: "active",
          runtimeMode: "preview_local",
          llmModelLabel: null,
          error: errBody.error || `Gagal membuat sesi (HTTP ${createResp.status}).`,
        };
      }

      const session = (await createResp.json()) as SimBackendSession;
      const llmOn = Boolean(status.connected && status.llm_enabled);
      return {
        ok: true,
        sessionId: session.id,
        learner: session.learner || learner,
        revision: session.revision ?? 1,
        sp: (session.sp as SpId) || sp,
        briefing: session.briefing ?? null,
        lifecycle: session.state?.lifecycle || "active",
        runtimeMode: llmOn ? "live_llm" : "rules_guardrail",
        llmModelLabel: status.llm_model ?? null,
      };
    } catch {
      return {
        ok: false,
        sessionId: null,
        learner,
        revision: 0,
        sp,
        briefing: null,
        lifecycle: "active",
        runtimeMode: "preview_local",
        llmModelLabel: null,
        error: "Simulator PsychNurse AI tidak terjangkau.",
      };
    }
  },

  async switchSp(params: {
    sessionId: string;
    learner: string;
    revision: number;
    sp: SpId;
  }): Promise<SwitchSpResult> {
    try {
      const resp = await fetchSimApi("/api/sim/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: params.sessionId,
          learner: params.learner,
          revision: params.revision,
          request_id: makeRequestId("sp"),
          kind: "sp",
          sp: params.sp,
        }),
      });
      const data = (await resp.json().catch(() => ({}))) as {
        error?: string;
        session?: SimBackendSession;
      };
      if (!resp.ok || !data.session) {
        return {
          ok: false,
          error: data.error || `Gagal pindah SP (HTTP ${resp.status}).`,
        };
      }
      return {
        ok: true,
        revision: data.session.revision,
        sp: data.session.sp,
        briefing: data.session.briefing ?? null,
        lifecycle: data.session.state?.lifecycle || "active",
      };
    } catch {
      return { ok: false, error: "Simulator tidak terjangkau saat berpindah SP." };
    }
  },

  async sendStudentTurn(params: {
    sessionId: string | null;
    learner: string;
    revision: number;
    caseId: string;
    locationLabel: string;
    studentName: string;
    studentText: string;
    history: SessionTranscriptTurn[];
  }): Promise<PatientReplyResult> {
    if (!params.sessionId) {
      return previewArdiAdapter.sendStudentTurn(params);
    }

    try {
      const resp = await fetchSimApi("/api/sim/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: params.sessionId,
          learner: params.learner,
          revision: params.revision,
          request_id: makeRequestId("msg"),
          kind: "message",
          message: params.studentText,
        }),
      });

      const data = (await resp.json().catch(() => ({}))) as {
        error?: string;
        code?: string;
        response?: string | null;
        review_required?: boolean;
        notice?: string | null;
        routing?: string | null;
        rewrite_meta?: SimRewriteMeta | null;
        session?: SimBackendSession;
        debrief?: SimDebrief | null;
      };

      if (resp.status === 503 || data.code === "sim_unreachable") {
        const fallback = await previewArdiAdapter.sendStudentTurn(params);
        return {
          ...fallback,
          notice: "Backend AI tidak terjangkau; menggunakan pratinjau lokal sementara.",
        };
      }

      if (!resp.ok || !data.session) {
        return {
          replyText: null,
          mode: "rules_guardrail",
          reviewRequired: true,
          notice: data.error || `Permintaan ditolak simulator (HTTP ${resp.status}).`,
          revision: params.revision,
        };
      }

      if (data.review_required || data.response == null) {
        return {
          replyText: null,
          mode: "rules_guardrail",
          reviewRequired: true,
          notice:
            data.notice ||
            "Ucapan memerlukan peninjauan klinis sebelum dapat dilanjutkan.",
          routing: data.routing ?? null,
          revision: data.session.revision,
          sp: data.session.sp,
          lifecycle: data.session.state?.lifecycle || "active",
        };
      }

      const rewriteMode = data.rewrite_meta?.mode;
      const runtimeMode: SimRuntimeMode =
        rewriteMode === "llm_rewrite" ? "live_llm" : "rules_guardrail";

      return {
        replyText: data.response,
        mode: runtimeMode,
        reviewRequired: false,
        notice: null,
        routing: data.routing ?? null,
        rewriteMeta: data.rewrite_meta ?? null,
        revision: data.session.revision,
        sp: data.session.sp,
        lifecycle: data.session.state?.lifecycle || "active",
        debrief: data.debrief ?? data.session.debrief ?? null,
      };
    } catch {
      const fallback = await previewArdiAdapter.sendStudentTurn(params);
      return {
        ...fallback,
        notice: "Koneksi ke backend AI terputus; beralih ke pratinjau lokal.",
      };
    }
  },

  async closeSession(params: {
    sessionId: string;
    learner: string;
    revision: number;
  }): Promise<CloseSimSessionResult> {
    try {
      const resp = await fetchSimApi("/api/sim/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          id: params.sessionId,
          learner: params.learner,
          revision: params.revision,
          request_id: makeRequestId("close"),
          kind: "close",
        }),
      });
      const data = (await resp.json().catch(() => ({}))) as {
        error?: string;
        session?: SimBackendSession;
        debrief?: SimDebrief | null;
      };
      if (!resp.ok) {
        return {
          ok: false,
          debrief: null,
          error: data.error || `Gagal menutup sesi (HTTP ${resp.status}).`,
        };
      }
      return {
        ok: true,
        revision: data.session?.revision,
        debrief: data.debrief ?? data.session?.debrief ?? null,
      };
    } catch {
      return {
        ok: false,
        debrief: null,
        error: "Tidak dapat menghubungi simulator untuk mengambil debrief.",
      };
    }
  },
};
