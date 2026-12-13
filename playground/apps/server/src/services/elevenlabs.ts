export type TtsCharacter = "preceptor" | "patient" | "patient_ardi" | "patient_sari";

const DEFAULT_MODEL_ID = "eleven_flash_v2_5";
const DEFAULT_STT_MODEL_ID = "scribe_v2";
// Sarah (hangat, jelas, stabil -> Ns. Rina), Brian (tenang -> Ardi), Matilda (lembut/halus -> Sari)
const DEFAULT_PRECEPTOR_VOICE_ID = "EXAVITQu4vr4xnSDxMaL";
const DEFAULT_PATIENT_VOICE_ID = "nPczCjzI2devNBz1zQrb";
const DEFAULT_PATIENT_SARI_VOICE_ID = "XrExE9yKIg1WjnnlVkGX";
const MAX_TEXT_LENGTH = 600;
const MAX_CACHE_ENTRIES = 100;
const MIN_STT_AUDIO_BYTES = 256;
const MAX_STT_AUDIO_BYTES = 12 * 1024 * 1024;
const STT_TIMEOUT_MS = 25_000;

interface CachedAudio {
  audio: Buffer;
  contentType: string;
}

const audioCache = new Map<string, CachedAudio>();

export class ElevenLabsError extends Error {
  statusCode: number;
  code: string;

  constructor(message: string, statusCode = 500, code = "elevenlabs_error") {
    super(message);
    this.name = "ElevenLabsError";
    this.statusCode = statusCode;
    this.code = code;
  }
}

function readConfig() {
  const apiKey = (process.env.ELEVENLABS_API_KEY || "").trim();
  const modelId = (process.env.ELEVENLABS_MODEL_ID || DEFAULT_MODEL_ID).trim();
  const sttModelId = (
    process.env.ELEVENLABS_STT_MODEL_ID || DEFAULT_STT_MODEL_ID
  ).trim();
  const preceptorVoiceId = (
    process.env.ELEVENLABS_VOICE_PRECEPTOR || DEFAULT_PRECEPTOR_VOICE_ID
  ).trim();
  const patientVoiceId = (
    process.env.ELEVENLABS_VOICE_PATIENT_ARDI ||
    process.env.ELEVENLABS_VOICE_PATIENT ||
    DEFAULT_PATIENT_VOICE_ID
  ).trim();
  const patientSariVoiceId = (
    process.env.ELEVENLABS_VOICE_PATIENT_SARI || DEFAULT_PATIENT_SARI_VOICE_ID
  ).trim();

  const looksLikeKeyId = Boolean(
    apiKey && !apiKey.startsWith("sk_") && /^[a-f0-9]{32,}$/i.test(apiKey),
  );

  return {
    apiKey,
    modelId,
    sttModelId,
    preceptorVoiceId,
    patientVoiceId,
    patientSariVoiceId,
    looksLikeKeyId,
  };
}

export function getElevenLabsStatus() {
  const cfg = readConfig();
  const configured = Boolean(cfg.apiKey) && !cfg.looksLikeKeyId;
  return {
    configured,
    sttConfigured: configured,
    keyFormatWarning: cfg.looksLikeKeyId
      ? "ELEVENLABS_API_KEY terlihat seperti Key ID. Gunakan secret API key yang diawali 'sk_'."
      : null,
    modelId: cfg.modelId,
    sttModelId: cfg.sttModelId,
    voices: {
      preceptor: cfg.preceptorVoiceId,
      patient: cfg.patientVoiceId,
      patient_ardi: cfg.patientVoiceId,
      patient_sari: cfg.patientSariVoiceId,
    },
  };
}

function setCachedAudio(key: string, entry: CachedAudio) {
  if (audioCache.has(key)) {
    audioCache.delete(key);
  }
  audioCache.set(key, entry);
  if (audioCache.size > MAX_CACHE_ENTRIES) {
    const oldestKey = audioCache.keys().next().value;
    if (oldestKey) audioCache.delete(oldestKey);
  }
}

function parseElevenLabsErrorBody(
  rawBody: string,
  httpStatus: number,
  kind: "tts" | "stt" = "tts",
): { message: string; code: string; statusCode: number } {
  let detailStatus = "";
  let detailMessage = "";

  try {
    const parsed = JSON.parse(rawBody) as {
      detail?: { status?: string; code?: string; message?: string } | string;
    };
    if (typeof parsed.detail === "string") {
      detailMessage = parsed.detail;
    } else if (parsed.detail) {
      detailStatus = parsed.detail.status || parsed.detail.code || "";
      detailMessage = parsed.detail.message || "";
    }
  } catch {
    detailMessage = rawBody.slice(0, 200);
  }

  const actionLabel =
    kind === "stt" ? "mentranskripsi suara" : "menghasilkan suara";

  if (detailStatus === "api_key_id_used_as_api_key") {
    return {
      statusCode: 400,
      code: detailStatus,
      message:
        "Kunci yang dipakai adalah API Key ID. Gunakan secret key ElevenLabs yang diawali 'sk_'.",
    };
  }
  if (
    detailStatus === "missing_permissions" ||
    /missing[_ ]permissions|permission/i.test(detailMessage)
  ) {
    return {
      statusCode: 403,
      code: "missing_permissions",
      message:
        kind === "stt"
          ? "API key ElevenLabs belum memiliki izin Speech-to-Text (Scribe)."
          : "API key ElevenLabs belum memiliki izin Text-to-Speech.",
    };
  }
  if (
    detailStatus === "invalid_api_key" ||
    httpStatus === 401 ||
    httpStatus === 403
  ) {
    return {
      statusCode: httpStatus === 403 ? 403 : 401,
      code: detailStatus || "unauthorized",
      message:
        kind === "stt"
          ? "API key ElevenLabs ditolak atau tidak memiliki izin speech-to-text."
          : "API key ElevenLabs ditolak atau tidak memiliki izin text-to-speech.",
    };
  }
  if (detailStatus === "quota_exceeded" || httpStatus === 429) {
    return {
      statusCode: 429,
      code: detailStatus || "quota_exceeded",
      message: "Kuota atau batas permintaan ElevenLabs sedang habis.",
    };
  }
  if (kind === "tts" && detailStatus === "voice_not_found") {
    return {
      statusCode: 404,
      code: detailStatus,
      message: "ID suara ElevenLabs tidak ditemukan di akun Anda.",
    };
  }
  if (
    kind === "stt" &&
    (detailStatus === "audio_too_short" || /too short/i.test(detailMessage))
  ) {
    return {
      statusCode: 400,
      code: "audio_too_short",
      message:
        "Rekaman suara terlalu singkat. Ucapkan kalimat lebih jelas lalu klik Selesai Rekam.",
    };
  }

  return {
    statusCode: httpStatus >= 400 && httpStatus < 600 ? httpStatus : 502,
    code: detailStatus || "elevenlabs_upstream_error",
    message: detailMessage
      ? `ElevenLabs gagal ${actionLabel}: ${detailMessage}`
      : `ElevenLabs gagal ${actionLabel} (HTTP ${httpStatus}).`,
  };
}

export async function synthesizeElevenLabsSpeech(params: {
  text: string;
  character: TtsCharacter;
}): Promise<{
  audio: Buffer;
  contentType: string;
  cached: boolean;
  modelId: string;
  voiceId: string;
}> {
  const cleaned = params.text.trim();
  if (!cleaned) {
    throw new ElevenLabsError("Teks dialog tidak boleh kosong.", 400, "empty_text");
  }
  if (cleaned.length > MAX_TEXT_LENGTH) {
    throw new ElevenLabsError(
      `Teks terlalu panjang (maksimal ${MAX_TEXT_LENGTH} karakter).`,
      400,
      "text_too_long",
    );
  }

  const cfg = readConfig();
  if (!cfg.apiKey) {
    throw new ElevenLabsError(
      "ELEVENLABS_API_KEY belum diisi di playground/apps/server/.env.",
      503,
      "not_configured",
    );
  }
  if (cfg.looksLikeKeyId) {
    throw new ElevenLabsError(
      "Kunci di ELEVENLABS_API_KEY adalah API Key ID. Gunakan secret key ElevenLabs yang diawali 'sk_'.",
      400,
      "api_key_id_used_as_api_key",
    );
  }

  const voiceId =
    params.character === "patient_sari"
      ? cfg.patientSariVoiceId
      : params.character === "patient" || params.character === "patient_ardi"
        ? cfg.patientVoiceId
        : cfg.preceptorVoiceId;
  const cacheKey = `${cfg.modelId}:${voiceId}:${cleaned}`;
  const cached = audioCache.get(cacheKey);
  if (cached) {
    return {
      audio: cached.audio,
      contentType: cached.contentType,
      cached: true,
      modelId: cfg.modelId,
      voiceId,
    };
  }

  const voiceSettings =
    params.character === "patient_sari"
      ? {
          stability: 0.48,
          similarity_boost: 0.76,
          style: 0.0,
          use_speaker_boost: true,
        }
      : params.character === "patient" || params.character === "patient_ardi"
        ? {
            stability: 0.44,
            similarity_boost: 0.75,
            style: 0.0,
            use_speaker_boost: true,
          }
        : {
            stability: 0.58,
            similarity_boost: 0.78,
            style: 0.0,
            use_speaker_boost: true,
          };

  const payload: Record<string, unknown> = {
    text: cleaned,
    model_id: cfg.modelId,
    voice_settings: voiceSettings,
  };

  // Parameter language_code didukung model Flash/Turbo v2.5 untuk Bahasa Indonesia
  if (/flash|turbo/i.test(cfg.modelId)) {
    payload.language_code = "id";
  }

  const url = `https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(
    voiceId,
  )}?output_format=mp3_44100_128`;

  let response: Response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: {
        Accept: "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": cfg.apiKey,
      },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new ElevenLabsError(
      "Server playground tidak dapat terhubung ke layanan ElevenLabs.",
      502,
      "network_error",
    );
  }

  if (!response.ok) {
    const rawBody = await response.text();
    const mapped = parseElevenLabsErrorBody(rawBody, response.status);
    throw new ElevenLabsError(mapped.message, mapped.statusCode, mapped.code);
  }

  const arrayBuffer = await response.arrayBuffer();
  const audio = Buffer.from(arrayBuffer);
  const contentType = response.headers.get("content-type") || "audio/mpeg";

  setCachedAudio(cacheKey, { audio, contentType });

  return {
    audio,
    contentType,
    cached: false,
    modelId: cfg.modelId,
    voiceId,
  };
}

function normalizeAudioMimeAndFilename(rawMime?: string): {
  mimeType: string;
  filename: string;
} {
  const base = (rawMime || "audio/webm").split(";")[0].trim().toLowerCase();
  if (base === "audio/mp4" || base === "audio/x-m4a" || base === "audio/m4a") {
    return { mimeType: "audio/mp4", filename: "recording.mp4" };
  }
  if (base === "audio/aac") {
    return { mimeType: "audio/aac", filename: "recording.aac" };
  }
  if (base === "audio/ogg") {
    return { mimeType: "audio/ogg", filename: "recording.ogg" };
  }
  if (base === "audio/wav" || base === "audio/wave" || base === "audio/x-wav") {
    return { mimeType: "audio/wav", filename: "recording.wav" };
  }
  if (base === "audio/mpeg" || base === "audio/mp3") {
    return { mimeType: "audio/mpeg", filename: "recording.mp3" };
  }
  return { mimeType: "audio/webm", filename: "recording.webm" };
}

export async function transcribeElevenLabsSpeech(params: {
  audio: Buffer;
  mimeType?: string;
  languageCode?: string;
}): Promise<{
  text: string;
  languageCode: string;
  modelId: string;
}> {
  if (!params.audio || params.audio.length < MIN_STT_AUDIO_BYTES) {
    throw new ElevenLabsError(
      "Rekaman suara terlalu singkat atau kosong. Coba rekam ulang sedikit lebih jelas.",
      400,
      "audio_too_short",
    );
  }
  if (params.audio.length > MAX_STT_AUDIO_BYTES) {
    throw new ElevenLabsError(
      "Ukuran rekaman suara melebihi batas (maksimal 12 MB). Ucapkan kalimat lebih singkat.",
      413,
      "audio_too_large",
    );
  }

  const cfg = readConfig();
  if (!cfg.apiKey) {
    throw new ElevenLabsError(
      "ELEVENLABS_API_KEY belum diisi di playground/apps/server/.env.",
      503,
      "not_configured",
    );
  }
  if (cfg.looksLikeKeyId) {
    throw new ElevenLabsError(
      "Kunci di ELEVENLABS_API_KEY adalah API Key ID. Gunakan secret key ElevenLabs yang diawali 'sk_'.",
      400,
      "api_key_id_used_as_api_key",
    );
  }

  const { mimeType, filename } = normalizeAudioMimeAndFilename(params.mimeType);
  const languageCode = (params.languageCode || "ind").trim() || "ind";

  const form = new FormData();
  form.append(
    "file",
    new Blob([new Uint8Array(params.audio)], { type: mimeType }),
    filename,
  );
  form.append("model_id", cfg.sttModelId);
  form.append("language_code", languageCode);
  form.append("tag_audio_events", "false");
  form.append("diarize", "false");

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), STT_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch("https://api.elevenlabs.io/v1/speech-to-text", {
      method: "POST",
      headers: {
        "xi-api-key": cfg.apiKey,
      },
      body: form,
      signal: controller.signal,
    });
  } catch (err) {
    if (err instanceof Error && err.name === "AbortError") {
      throw new ElevenLabsError(
        "Waktu tunggu transkripsi ElevenLabs habis. Coba rekam kalimat lebih singkat.",
        504,
        "timeout",
      );
    }
    throw new ElevenLabsError(
      "Server playground tidak dapat terhubung ke layanan ElevenLabs STT.",
      502,
      "network_error",
    );
  } finally {
    clearTimeout(timer);
  }

  if (!response.ok) {
    const rawBody = await response.text();
    const mapped = parseElevenLabsErrorBody(rawBody, response.status, "stt");
    throw new ElevenLabsError(mapped.message, mapped.statusCode, mapped.code);
  }

  let parsed: { text?: unknown; language_code?: unknown };
  try {
    parsed = (await response.json()) as {
      text?: unknown;
      language_code?: unknown;
    };
  } catch {
    throw new ElevenLabsError(
      "Respons transkripsi ElevenLabs tidak dapat dibaca.",
      502,
      "invalid_response",
    );
  }

  const text = typeof parsed.text === "string" ? parsed.text.trim() : "";
  const detectedLang =
    typeof parsed.language_code === "string" && parsed.language_code.trim()
      ? parsed.language_code.trim()
      : languageCode;

  return {
    text,
    languageCode: detectedLang,
    modelId: cfg.sttModelId,
  };
}
