// Layanan audio browser & neural TTS terisolasi (ElevenLabs + fallback Browser TTS id-ID)
// serta STT id-ID siap pakai untuk sesi percakapan klinis.

export type VoiceCharacter =
  | "preceptor"
  | "patient"
  | "patient_ardi"
  | "patient_sari";
export type TtsProvider = "elevenlabs" | "browser";
export type SttProvider = "elevenlabs" | "browser";

export interface TtsStatusResponse {
  configured: boolean;
  sttConfigured: boolean;
  keyFormatWarning?: string | null;
  modelId?: string;
  sttModelId?: string;
}

export interface SpeakOptions {
  provider?: TtsProvider;
  onLoading?: () => void;
  onStart?: () => void;
  onEnd?: () => void;
  onFallback?: (reason: string) => void;
}

interface SpeechRecognitionAlternativeLike {
  transcript: string;
}

interface SpeechRecognitionResultLike {
  isFinal: boolean;
  0: SpeechRecognitionAlternativeLike;
}

interface SpeechRecognitionEventLike {
  results: ArrayLike<SpeechRecognitionResultLike>;
}

interface SpeechRecognitionErrorEventLike {
  error: string;
}

interface SpeechRecognitionLike {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onstart: (() => void) | null;
  onresult: ((event: SpeechRecognitionEventLike) => void) | null;
  onerror: ((event: SpeechRecognitionErrorEventLike) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
}

type SpeechRecognitionCtor = new () => SpeechRecognitionLike;

const MAX_CLIENT_AUDIO_CACHE = 80;
const audioUrlCache = new Map<string, string>();
let activeAudio: HTMLAudioElement | null = null;
let activeFetchController: AbortController | null = null;
let activeRequestSeq = 0;
let resolvedApiBase = "";

function getLocalDirectFallbackBase(): string | null {
  if (typeof window === "undefined") return null;
  const host = window.location.hostname;
  if (host === "localhost" || host === "127.0.0.1") {
    return `http://${host}:2567`;
  }
  return null;
}

async function fetchTtsApi(
  path: string,
  init?: RequestInit,
): Promise<Response> {
  const primaryUrl = `${resolvedApiBase}${path}`;
  try {
    const res = await fetch(primaryUrl, init);
    // Jika Vite proxy lokal gagal meneruskan request (HTTP 500 kosong / 502 / 504),
    // coba langsung ke Express server lokal di port 2567.
    if (
      !resolvedApiBase &&
      (res.status === 500 || res.status === 502 || res.status === 504)
    ) {
      const contentType = res.headers.get("content-type") || "";
      const directBase = getLocalDirectFallbackBase();
      if (directBase && !contentType.includes("application/json")) {
        const fallbackRes = await fetch(`${directBase}${path}`, init);
        if (fallbackRes.ok || fallbackRes.status < 500) {
          resolvedApiBase = directBase;
        }
        return fallbackRes;
      }
    }
    return res;
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") {
      throw err;
    }
    const directBase = !resolvedApiBase ? getLocalDirectFallbackBase() : null;
    if (directBase) {
      const fallbackRes = await fetch(`${directBase}${path}`, init);
      if (fallbackRes.ok || fallbackRes.status < 500) {
        resolvedApiBase = directBase;
      }
      return fallbackRes;
    }
    throw err;
  }
}

function getRecognitionCtor(): SpeechRecognitionCtor | null {
  if (typeof window === "undefined") return null;
  const w = window as unknown as {
    SpeechRecognition?: SpeechRecognitionCtor;
    webkitSpeechRecognition?: SpeechRecognitionCtor;
  };
  return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

export function isSecureMicContext(): boolean {
  if (typeof window === "undefined") return false;
  if (window.isSecureContext) return true;
  const host = window.location.hostname;
  return host === "localhost" || host === "127.0.0.1" || host === "[::1]";
}

export function isMediaRecorderSupported(): boolean {
  return (
    typeof window !== "undefined" &&
    typeof navigator !== "undefined" &&
    Boolean(navigator.mediaDevices?.getUserMedia) &&
    typeof MediaRecorder !== "undefined"
  );
}

export function isSpeechRecognitionSupported(): boolean {
  return getRecognitionCtor() !== null;
}

export function isAnySttSupported(): boolean {
  return isMediaRecorderSupported() || isSpeechRecognitionSupported();
}

export function isSpeechSynthesisSupported(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

export async function fetchTtsStatus(): Promise<TtsStatusResponse> {
  try {
    const res = await fetchTtsApi("/api/tts/status");
    if (!res.ok) {
      return { configured: false, sttConfigured: false };
    }
    const data = (await res.json()) as Partial<TtsStatusResponse>;
    const configured = Boolean(data.configured);
    return {
      configured,
      sttConfigured: Boolean(data.sttConfigured ?? configured),
      keyFormatWarning: data.keyFormatWarning ?? null,
      modelId: data.modelId,
      sttModelId: data.sttModelId,
    };
  } catch {
    return { configured: false, sttConfigured: false };
  }
}

function cacheAudioUrl(key: string, url: string): void {
  if (audioUrlCache.has(key)) {
    audioUrlCache.delete(key);
  }
  audioUrlCache.set(key, url);
  if (audioUrlCache.size > MAX_CLIENT_AUDIO_CACHE) {
    const oldestKey = audioUrlCache.keys().next().value;
    if (oldestKey) {
      const oldestUrl = audioUrlCache.get(oldestKey);
      if (oldestUrl) URL.revokeObjectURL(oldestUrl);
      audioUrlCache.delete(oldestKey);
    }
  }
}

function pickIndonesianVoice(character: VoiceCharacter): SpeechSynthesisVoice | null {
  if (!isSpeechSynthesisSupported()) return null;
  const voices = window.speechSynthesis.getVoices() || [];
  const idVoices = voices.filter((v) => /^id([-_]|$)/i.test(v.lang || ""));
  if (!idVoices.length) return null;

  if (character === "patient" || character === "patient_ardi") {
    return (
      idVoices.find((v) => /ardi|male|pria/i.test(v.name)) ||
      idVoices.find((v) => /natural|online|google/i.test(v.name)) ||
      idVoices[0]
    );
  }

  return (
    idVoices.find((v) => /gadis|female|wanita/i.test(v.name)) ||
    idVoices.find((v) => /natural|online|google/i.test(v.name)) ||
    idVoices[0]
  );
}

export function stopSpeaking(): void {
  activeRequestSeq += 1;

  if (activeFetchController) {
    activeFetchController.abort();
    activeFetchController = null;
  }

  if (activeAudio) {
    activeAudio.onplay = null;
    activeAudio.onended = null;
    activeAudio.onerror = null;
    try {
      activeAudio.pause();
      activeAudio.currentTime = 0;
    } catch {
      // Abaikan jika audio belum siap dihentikan
    }
    activeAudio = null;
  }

  if (isSpeechSynthesisSupported()) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // Abaikan jika browser memblokir cancel sebelum interaksi
    }
  }
}

function speakWithBrowser(
  cleaned: string,
  character: VoiceCharacter,
  requestSeq: number,
  options?: SpeakOptions,
): boolean {
  if (!isSpeechSynthesisSupported()) {
    if (requestSeq === activeRequestSeq) options?.onEnd?.();
    return false;
  }

  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(cleaned);
    utterance.lang = "id-ID";
    const voice = pickIndonesianVoice(character);
    if (voice) {
      utterance.voice = voice;
    }
    // Bedakan tempo & nada antar karakter (Ardi tenang/lelah, Sari pelan/lembut, Ns. Rina hangat/jelas)
    if (character === "patient_sari") {
      utterance.rate = 0.93;
      utterance.pitch = 1.02;
    } else if (character === "patient" || character === "patient_ardi") {
      utterance.rate = 0.94;
      utterance.pitch = 0.92;
    } else {
      utterance.rate = 1.0;
      utterance.pitch = 1.06;
    }

    utterance.onstart = () => {
      if (requestSeq === activeRequestSeq) options?.onStart?.();
    };
    utterance.onend = () => {
      if (requestSeq === activeRequestSeq) options?.onEnd?.();
    };
    utterance.onerror = () => {
      if (requestSeq === activeRequestSeq) options?.onEnd?.();
    };

    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    if (requestSeq === activeRequestSeq) options?.onEnd?.();
    return false;
  }
}

async function speakWithElevenLabs(
  cleaned: string,
  character: VoiceCharacter,
  requestSeq: number,
  options?: SpeakOptions,
): Promise<void> {
  const cacheKey = `${character}:${cleaned}`;
  let audioUrl = audioUrlCache.get(cacheKey);

  if (!audioUrl) {
    const controller = new AbortController();
    activeFetchController = controller;
    options?.onLoading?.();

    let res: Response;
    try {
      res = await fetchTtsApi("/api/tts", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: cleaned, character }),
        signal: controller.signal,
      });
    } catch (err) {
      if (err instanceof DOMException && err.name === "AbortError") {
        return;
      }
      if (requestSeq !== activeRequestSeq) return;
      options?.onFallback?.(
        "Server TTS lokal belum aktif. Suara dialihkan sementara ke Browser TTS.",
      );
      speakWithBrowser(cleaned, character, requestSeq, options);
      return;
    } finally {
      if (activeFetchController === controller) {
        activeFetchController = null;
      }
    }

    if (requestSeq !== activeRequestSeq) return;

    if (!res.ok) {
      let reason = `ElevenLabs gagal memuat suara (HTTP ${res.status}). Dialihkan ke Browser TTS.`;
      try {
        const errJson = (await res.json()) as { error?: string };
        if (errJson.error) {
          reason = `${errJson.error} Dialihkan ke Browser TTS.`;
        }
      } catch {
        // Gunakan pesan default jika body bukan JSON
      }
      options?.onFallback?.(reason);
      speakWithBrowser(cleaned, character, requestSeq, options);
      return;
    }

    const blob = await res.blob();
    if (requestSeq !== activeRequestSeq) return;
    audioUrl = URL.createObjectURL(blob);
    cacheAudioUrl(cacheKey, audioUrl);
  }

  if (requestSeq !== activeRequestSeq) return;

  const audio = new Audio(audioUrl);
  activeAudio = audio;

  audio.onplay = () => {
    if (requestSeq === activeRequestSeq) options?.onStart?.();
  };
  audio.onended = () => {
    if (activeAudio === audio) activeAudio = null;
    if (requestSeq === activeRequestSeq) options?.onEnd?.();
  };
  audio.onerror = () => {
    if (activeAudio === audio) activeAudio = null;
    if (requestSeq !== activeRequestSeq) return;
    options?.onFallback?.(
      "Browser gagal memutar MP3 ElevenLabs. Dialihkan ke Browser TTS.",
    );
    speakWithBrowser(cleaned, character, requestSeq, options);
  };

  try {
    await audio.play();
  } catch (err) {
    if (activeAudio === audio) activeAudio = null;
    if (requestSeq !== activeRequestSeq) return;
    const isAutoplayBlocked =
      err instanceof DOMException && err.name === "NotAllowedError";
    if (isAutoplayBlocked) {
      options?.onEnd?.();
      options?.onFallback?.(
        "Browser menahan pemutaran otomatis. Klik Putar Ulang untuk mendengar suara ElevenLabs.",
      );
      return;
    }
    options?.onFallback?.(
      "Gagal memutar audio ElevenLabs. Dialihkan ke Browser TTS.",
    );
    speakWithBrowser(cleaned, character, requestSeq, options);
  }
}

export function speakIndonesian(
  text: string,
  character: VoiceCharacter,
  options?: SpeakOptions,
): boolean {
  const cleaned = text.trim();
  stopSpeaking();

  if (!cleaned) {
    options?.onEnd?.();
    return false;
  }

  const requestSeq = activeRequestSeq;
  const provider: TtsProvider = options?.provider ?? "browser";

  if (provider === "elevenlabs") {
    void speakWithElevenLabs(cleaned, character, requestSeq, options);
    return true;
  }

  return speakWithBrowser(cleaned, character, requestSeq, options);
}

export interface SttErrorInfo {
  message: string;
  code: string;
  provider: SttProvider;
  fallbackRecommended: boolean;
}

export interface SttHandlers {
  onStarting?: () => void;
  onStart: () => void;
  onTranscribing?: () => void;
  onTranscript: (text: string, isFinal: boolean) => void;
  onError: (info: SttErrorInfo) => void;
  onEnd: () => void;
}

export interface SttController {
  readonly provider: SttProvider;
  start: () => void;
  stop: () => void;
  abort: () => void;
}

const MIN_RECORDING_MS = 350;
const MIN_RECORDING_BYTES = 400;
const MAX_RECORDING_MS = 90_000;

function pickRecorderMimeType(): string {
  if (
    typeof MediaRecorder === "undefined" ||
    typeof MediaRecorder.isTypeSupported !== "function"
  ) {
    return "";
  }
  const candidates = [
    "audio/webm;codecs=opus",
    "audio/webm",
    "audio/mp4;codecs=mp4a.40.2",
    "audio/mp4",
    "audio/ogg;codecs=opus",
    "audio/ogg",
  ];
  return candidates.find((mime) => MediaRecorder.isTypeSupported(mime)) || "";
}

function isSafariBrowser(): boolean {
  if (typeof navigator === "undefined") return false;
  const ua = navigator.userAgent || "";
  return /safari/i.test(ua) && !/chrome|chromium|crios|edg|opr|brave/i.test(ua);
}

function mapMediaPermissionError(err: unknown): {
  code: string;
  message: string;
} {
  const name =
    err instanceof DOMException || err instanceof Error ? err.name : "";
  if (
    name === "NotAllowedError" ||
    name === "PermissionDeniedError" ||
    name === "SecurityError"
  ) {
    return {
      code: "not_allowed",
      message:
        "Izin mikrofon ditolak browser. Aktifkan izin mikrofon di bilah alamat browser (dan di Pengaturan macOS: Privasi & Keamanan -> Mikrofon), lalu klik Rekam lagi.",
    };
  }
  if (name === "NotFoundError" || name === "DevicesNotFoundError") {
    return {
      code: "no_microphone",
      message:
        "Perangkat mikrofon tidak terdeteksi. Pastikan mikrofon terpasang atau aktif di pengaturan perangkat.",
    };
  }
  if (name === "NotReadableError" || name === "TrackStartError") {
    return {
      code: "mic_busy",
      message:
        "Mikrofon sedang digunakan aplikasi lain atau terkunci perangkat. Tutup aplikasi lain yang memakai mikrofon lalu coba lagi.",
    };
  }
  return {
    code: name || "mic_error",
    message:
      "Gagal membuka mikrofon perangkat. Anda tetap dapat mengetik ucapan secara langsung.",
  };
}

function createServerSttController(handlers: SttHandlers): SttController {
  let state: "idle" | "starting" | "recording" | "transcribing" = "idle";
  let sessionSeq = 0;
  let activeStream: MediaStream | null = null;
  let activeRecorder: MediaRecorder | null = null;
  let activeUploadAbort: AbortController | null = null;
  let maxDurationTimer: number | null = null;
  let chunks: BlobPart[] = [];
  let startedAt = 0;
  let chosenMime = "";
  let stopRequestedWhileStarting = false;

  const releaseMicResources = () => {
    if (maxDurationTimer !== null) {
      window.clearTimeout(maxDurationTimer);
      maxDurationTimer = null;
    }
    if (activeStream) {
      for (const track of activeStream.getTracks()) {
        try {
          track.stop();
        } catch {
          // Abaikan jika track sudah berhenti
        }
      }
      activeStream = null;
    }
    activeRecorder = null;
  };

  const stop = () => {
    if (state === "starting") {
      stopRequestedWhileStarting = true;
      return;
    }
    if (
      state === "recording" &&
      activeRecorder &&
      activeRecorder.state !== "inactive"
    ) {
      try {
        activeRecorder.stop();
      } catch {
        releaseMicResources();
        state = "idle";
        handlers.onEnd();
      }
    }
  };

  const abort = () => {
    sessionSeq += 1;
    stopRequestedWhileStarting = false;
    if (activeUploadAbort) {
      activeUploadAbort.abort();
      activeUploadAbort = null;
    }
    if (activeRecorder) {
      activeRecorder.ondataavailable = null;
      activeRecorder.onstop = null;
      activeRecorder.onerror = null;
      if (activeRecorder.state !== "inactive") {
        try {
          activeRecorder.stop();
        } catch {
          // Abaikan jika recorder sudah berhenti
        }
      }
    }
    releaseMicResources();
    chunks = [];
    const wasBusy = state !== "idle";
    state = "idle";
    if (wasBusy) {
      handlers.onEnd();
    }
  };

  const start = () => {
    if (state !== "idle") return;
    stopSpeaking();

    if (!isSecureMicContext()) {
      handlers.onError({
        code: "insecure_context",
        provider: "elevenlabs",
        fallbackRecommended: false,
        message:
          "Akses mikrofon membutuhkan HTTPS atau buka melalui http://localhost:5173 (bukan alamat IP HTTP).",
      });
      handlers.onEnd();
      return;
    }

    if (!isMediaRecorderSupported()) {
      handlers.onError({
        code: "unsupported",
        provider: "elevenlabs",
        fallbackRecommended: true,
        message: "Browser ini tidak mendukung perekaman audio MediaRecorder.",
      });
      handlers.onEnd();
      return;
    }

    sessionSeq += 1;
    const mySeq = sessionSeq;
    state = "starting";
    stopRequestedWhileStarting = false;
    chunks = [];
    handlers.onStarting?.();

    void (async () => {
      let stream: MediaStream;
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          audio: {
            echoCancellation: true,
            noiseSuppression: true,
            autoGainControl: true,
          },
        });
      } catch (firstErr) {
        const firstName =
          firstErr instanceof DOMException || firstErr instanceof Error
            ? firstErr.name
            : "";
        if (
          firstName === "OverconstrainedError" ||
          firstName === "NotReadableError"
        ) {
          try {
            stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          } catch (retryErr) {
            if (mySeq !== sessionSeq) return;
            state = "idle";
            const mapped = mapMediaPermissionError(retryErr);
            handlers.onError({
              ...mapped,
              provider: "elevenlabs",
              fallbackRecommended: false,
            });
            handlers.onEnd();
            return;
          }
        } else {
          if (mySeq !== sessionSeq) return;
          state = "idle";
          const mapped = mapMediaPermissionError(firstErr);
          handlers.onError({
            ...mapped,
            provider: "elevenlabs",
            fallbackRecommended: false,
          });
          handlers.onEnd();
          return;
        }
      }

      if (mySeq !== sessionSeq || stopRequestedWhileStarting) {
        for (const track of stream.getTracks()) {
          track.stop();
        }
        if (mySeq === sessionSeq) {
          state = "idle";
          handlers.onEnd();
        }
        return;
      }

      chosenMime = pickRecorderMimeType();
      let recorder: MediaRecorder;
      try {
        recorder = chosenMime
          ? new MediaRecorder(stream, { mimeType: chosenMime })
          : new MediaRecorder(stream);
      } catch {
        try {
          recorder = new MediaRecorder(stream);
          chosenMime = recorder.mimeType || "";
        } catch {
          for (const track of stream.getTracks()) {
            track.stop();
          }
          if (mySeq !== sessionSeq) return;
          state = "idle";
          handlers.onError({
            code: "recorder_init_failed",
            provider: "elevenlabs",
            fallbackRecommended: true,
            message:
              "Perekam audio browser gagal diinisialisasi. Coba gunakan STT Browser atau ketik ucapan.",
          });
          handlers.onEnd();
          return;
        }
      }

      activeStream = stream;
      activeRecorder = recorder;

      recorder.ondataavailable = (event: BlobEvent) => {
        if (mySeq !== sessionSeq) return;
        if (event.data && event.data.size > 0) {
          chunks.push(event.data);
        }
      };

      recorder.onerror = () => {
        if (mySeq !== sessionSeq) return;
        releaseMicResources();
        chunks = [];
        state = "idle";
        handlers.onError({
          code: "recorder_error",
          provider: "elevenlabs",
          fallbackRecommended: true,
          message:
            "Perekaman mikrofon terhenti di browser. Coba klik Rekam lagi atau ketik ucapan.",
        });
        handlers.onEnd();
      };

      recorder.onstop = () => {
        const recordedMime = (
          recorder.mimeType ||
          chosenMime ||
          "audio/webm"
        )
          .split(";")[0]
          .trim() || "audio/webm";
        const elapsedMs = Date.now() - startedAt;
        const recordedChunks = chunks;
        chunks = [];
        releaseMicResources();

        if (mySeq !== sessionSeq) return;

        const blob = new Blob(recordedChunks, { type: recordedMime });
        if (elapsedMs < MIN_RECORDING_MS || blob.size < MIN_RECORDING_BYTES) {
          state = "idle";
          handlers.onError({
            code: "audio_too_short",
            provider: "elevenlabs",
            fallbackRecommended: false,
            message:
              "Rekaman terlalu singkat atau suara belum masuk. Klik Rekam, ucapkan kalimat Anda, lalu klik Selesai Rekam.",
          });
          handlers.onEnd();
          return;
        }

        state = "transcribing";
        handlers.onTranscribing?.();

        const uploadAbort = new AbortController();
        activeUploadAbort = uploadAbort;

        void (async () => {
          try {
            const res = await fetchTtsApi("/api/stt?lang=ind", {
              method: "POST",
              headers: {
                "Content-Type": recordedMime,
              },
              body: blob,
              signal: uploadAbort.signal,
            });

            if (mySeq !== sessionSeq) return;

            if (!res.ok) {
              let errCode = `http_${res.status}`;
              let errMsg =
                res.status === 404
                  ? "Endpoint /api/stt belum aktif di server playground. Restart server (pnpm dev) atau gunakan Browser STT."
                  : `Transkripsi ElevenLabs gagal (HTTP ${res.status}).`;
              try {
                const errData = (await res.json()) as {
                  error?: string;
                  code?: string;
                };
                if (errData.error) errMsg = errData.error;
                if (errData.code) errCode = errData.code;
              } catch {
                // Gunakan pesan default jika body bukan JSON
              }

              const fallbackRecommended =
                [
                  "not_configured",
                  "missing_permissions",
                  "unauthorized",
                  "invalid_api_key",
                  "api_key_id_used_as_api_key",
                  "quota_exceeded",
                  "network_error",
                  "timeout",
                ].includes(errCode) ||
                res.status === 401 ||
                res.status === 403 ||
                res.status === 404 ||
                res.status === 429 ||
                res.status >= 500;

              handlers.onError({
                code: errCode,
                provider: "elevenlabs",
                fallbackRecommended,
                message: errMsg,
              });
              return;
            }

            const data = (await res.json()) as { text?: string };
            if (mySeq !== sessionSeq) return;

            const transcript = (data.text || "").trim();
            if (!transcript) {
              handlers.onError({
                code: "no_speech",
                provider: "elevenlabs",
                fallbackRecommended: false,
                message:
                  "Suara tidak terdeteksi di rekaman. Pastikan mikrofon tidak mute lalu coba rekam ulang.",
              });
              return;
            }

            handlers.onTranscript(transcript, true);
          } catch (err) {
            if (err instanceof DOMException && err.name === "AbortError") {
              return;
            }
            if (mySeq !== sessionSeq) return;
            handlers.onError({
              code: "server_unreachable",
              provider: "elevenlabs",
              fallbackRecommended: true,
              message:
                "Server transkripsi lokal (port 2567) belum aktif atau tidak terjangkau.",
            });
          } finally {
            if (activeUploadAbort === uploadAbort) {
              activeUploadAbort = null;
            }
            if (mySeq === sessionSeq) {
              state = "idle";
              handlers.onEnd();
            }
          }
        })();
      };

      startedAt = Date.now();
      state = "recording";
      try {
        recorder.start(250);
      } catch {
        recorder.start();
      }

      maxDurationTimer = window.setTimeout(() => {
        if (mySeq === sessionSeq && state === "recording") {
          stop();
        }
      }, MAX_RECORDING_MS);

      handlers.onStart();
    })();
  };

  return {
    provider: "elevenlabs",
    start,
    stop,
    abort,
  };
}

function createBrowserSttController(handlers: SttHandlers): SttController {
  let state: "idle" | "starting" | "recording" | "stopping" = "idle";
  let sessionSeq = 0;
  let activeRec: SpeechRecognitionLike | null = null;
  let stopRequestedByUser = false;

  const detachAndAbortCurrent = () => {
    const rec = activeRec;
    activeRec = null;
    if (!rec) return;
    rec.onstart = null;
    rec.onresult = null;
    rec.onerror = null;
    rec.onend = null;
    try {
      rec.abort();
    } catch {
      // Abaikan jika instance sudah berhenti
    }
  };

  const stop = () => {
    if (!activeRec || state === "idle") return;
    stopRequestedByUser = true;
    state = "stopping";
    try {
      activeRec.stop();
    } catch {
      detachAndAbortCurrent();
      state = "idle";
      handlers.onEnd();
    }
  };

  const abort = () => {
    sessionSeq += 1;
    stopRequestedByUser = true;
    detachAndAbortCurrent();
    const wasBusy = state !== "idle";
    state = "idle";
    if (wasBusy) {
      handlers.onEnd();
    }
  };

  const start = () => {
    if (state === "starting" || state === "recording") return;
    if (state === "stopping") {
      sessionSeq += 1;
      detachAndAbortCurrent();
      state = "idle";
    }

    stopSpeaking();

    if (!isSecureMicContext()) {
      handlers.onError({
        code: "insecure_context",
        provider: "browser",
        fallbackRecommended: false,
        message:
          "Akses mikrofon membutuhkan HTTPS atau buka melalui http://localhost:5173 (bukan alamat IP HTTP).",
      });
      handlers.onEnd();
      return;
    }

    const Ctor = getRecognitionCtor();
    if (!Ctor) {
      handlers.onError({
        code: "unsupported",
        provider: "browser",
        fallbackRecommended: true,
        message: "Browser ini belum mendukung Web Speech API.",
      });
      handlers.onEnd();
      return;
    }

    sessionSeq += 1;
    const mySeq = sessionSeq;
    state = "starting";
    stopRequestedByUser = false;
    handlers.onStarting?.();

    const rec = new Ctor();
    rec.lang = "id-ID";
    rec.continuous = true;
    rec.interimResults = true;
    activeRec = rec;

    rec.onstart = () => {
      if (mySeq !== sessionSeq) return;
      state = "recording";
      handlers.onStart();
    };

    rec.onresult = (event) => {
      if (mySeq !== sessionSeq) return;
      const parts: string[] = [];
      let allFinal = true;
      for (let i = 0; i < event.results.length; i++) {
        const res = event.results[i];
        const seg = (res[0]?.transcript || "").trim();
        if (seg) parts.push(seg);
        if (!res.isFinal) allFinal = false;
      }
      const combined = parts.join(" ").replace(/\s+/g, " ").trim();
      if (combined) {
        handlers.onTranscript(combined, allFinal);
      }
    };

    rec.onerror = (event) => {
      if (mySeq !== sessionSeq) return;
      const code = event.error || "unknown";
      if (code === "aborted" && stopRequestedByUser) {
        return;
      }

      let message: string;
      let fallbackRecommended = false;

      if (code === "network") {
        fallbackRecommended = true;
        message =
          "Pengenalan suara browser gagal terhubung (error: network). Browser seperti Brave, Arc, atau Chromium sering memblokir layanan suara bawaan.";
      } else if (code === "service-not-allowed") {
        fallbackRecommended = true;
        message = isSafariBrowser()
          ? "Layanan dikte Safari belum aktif atau ditolak. Aktifkan izin mikrofon dan Dikte di Pengaturan macOS."
          : "Layanan pengenalan suara browser tidak diizinkan (service-not-allowed).";
      } else if (code === "not-allowed") {
        message =
          "Izin mikrofon ditolak browser. Aktifkan izin mikrofon di bilah alamat browser (dan di Pengaturan macOS: Privasi & Keamanan -> Mikrofon), lalu klik Rekam lagi.";
      } else if (code === "audio-capture") {
        message =
          "Mikrofon tidak terdeteksi atau sedang dipakai aplikasi lain. Periksa input audio perangkat Anda.";
      } else if (code === "no-speech") {
        message =
          "Suara tidak terdeteksi. Pastikan mikrofon tidak mute lalu coba rekam ulang.";
      } else if (code === "language-not-supported") {
        fallbackRecommended = true;
        message =
          "Browser ini tidak mendukung pengenalan suara Bahasa Indonesia (id-ID).";
      } else if (code === "aborted") {
        message =
          "Rekaman terhenti sebelum selesai. Coba klik Rekam sekali lagi.";
      } else {
        fallbackRecommended = true;
        message = `Rekaman browser terhenti (${code}). Anda tetap dapat mengetik ucapan secara langsung.`;
      }

      handlers.onError({
        code,
        provider: "browser",
        fallbackRecommended,
        message,
      });
    };

    rec.onend = () => {
      if (mySeq !== sessionSeq) return;
      activeRec = null;
      state = "idle";
      stopRequestedByUser = false;
      handlers.onEnd();
    };

    try {
      rec.start();
    } catch (err) {
      if (mySeq !== sessionSeq) return;
      detachAndAbortCurrent();
      state = "idle";
      const detail = err instanceof Error && err.message ? ` (${err.message})` : "";
      handlers.onError({
        code: "start_failed",
        provider: "browser",
        fallbackRecommended: true,
        message: `Mikrofon browser gagal dimulai${detail}. Coba klik Rekam sekali lagi atau ketik teks.`,
      });
      handlers.onEnd();
    }
  };

  return {
    provider: "browser",
    start,
    stop,
    abort,
  };
}

export function createIndonesianRecognizer(
  handlers: SttHandlers,
  options?: { provider?: SttProvider },
): SttController | null {
  const provider: SttProvider = options?.provider ?? "browser";
  if (provider === "elevenlabs") {
    return isMediaRecorderSupported()
      ? createServerSttController(handlers)
      : null;
  }
  return isSpeechRecognitionSupported()
    ? createBrowserSttController(handlers)
    : null;
}
