export type TtsCharacter = "preceptor" | "patient";

const DEFAULT_MODEL_ID = "eleven_flash_v2_5";
// Sarah (hangat, jelas, stabil -> Ns. Rina) & Brian (tenang, hangat -> Ardi)
const DEFAULT_PRECEPTOR_VOICE_ID = "EXAVITQu4vr4xnSDxMaL";
const DEFAULT_PATIENT_VOICE_ID = "nPczCjzI2devNBz1zQrb";
const MAX_TEXT_LENGTH = 600;
const MAX_CACHE_ENTRIES = 100;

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
  const preceptorVoiceId = (
    process.env.ELEVENLABS_VOICE_PRECEPTOR || DEFAULT_PRECEPTOR_VOICE_ID
  ).trim();
  const patientVoiceId = (
    process.env.ELEVENLABS_VOICE_PATIENT || DEFAULT_PATIENT_VOICE_ID
  ).trim();

  const looksLikeKeyId = Boolean(
    apiKey && !apiKey.startsWith("sk_") && /^[a-f0-9]{32,}$/i.test(apiKey),
  );

  return {
    apiKey,
    modelId,
    preceptorVoiceId,
    patientVoiceId,
    looksLikeKeyId,
  };
}

export function getElevenLabsStatus() {
  const cfg = readConfig();
  return {
    configured: Boolean(cfg.apiKey) && !cfg.looksLikeKeyId,
    keyFormatWarning: cfg.looksLikeKeyId
      ? "ELEVENLABS_API_KEY terlihat seperti Key ID. Gunakan secret API key yang diawali 'sk_'."
      : null,
    modelId: cfg.modelId,
    voices: {
      preceptor: cfg.preceptorVoiceId,
      patient: cfg.patientVoiceId,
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

  if (detailStatus === "api_key_id_used_as_api_key") {
    return {
      statusCode: 400,
      code: detailStatus,
      message:
        "Kunci yang dipakai adalah API Key ID. Gunakan secret key ElevenLabs yang diawali 'sk_'.",
    };
  }
  if (
    detailStatus === "invalid_api_key" ||
    httpStatus === 401 ||
    httpStatus === 403
  ) {
    return {
      statusCode: 401,
      code: detailStatus || "unauthorized",
      message:
        "API key ElevenLabs ditolak atau tidak memiliki izin text-to-speech.",
    };
  }
  if (detailStatus === "quota_exceeded" || httpStatus === 429) {
    return {
      statusCode: 429,
      code: detailStatus || "quota_exceeded",
      message: "Kuota atau batas permintaan ElevenLabs sedang habis.",
    };
  }
  if (detailStatus === "voice_not_found") {
    return {
      statusCode: 404,
      code: detailStatus,
      message: "ID suara ElevenLabs tidak ditemukan di akun Anda.",
    };
  }

  return {
    statusCode: httpStatus >= 400 && httpStatus < 600 ? httpStatus : 502,
    code: detailStatus || "elevenlabs_upstream_error",
    message: detailMessage
      ? `ElevenLabs gagal menghasilkan suara: ${detailMessage}`
      : `ElevenLabs gagal menghasilkan suara (HTTP ${httpStatus}).`,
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
    params.character === "patient" ? cfg.patientVoiceId : cfg.preceptorVoiceId;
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
    params.character === "patient"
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
