// Layanan audio browser & neural TTS terisolasi (ElevenLabs + fallback Browser TTS id-ID)
// serta STT id-ID siap pakai untuk sesi percakapan klinis.

export type VoiceCharacter = "preceptor" | "patient";
export type TtsProvider = "elevenlabs" | "browser";

export interface TtsStatusResponse {
  configured: boolean;
  keyFormatWarning?: string | null;
  modelId?: string;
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

export function isSpeechRecognitionSupported(): boolean {
  return getRecognitionCtor() !== null;
}

export function isSpeechSynthesisSupported(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

export async function fetchTtsStatus(): Promise<TtsStatusResponse> {
  try {
    const res = await fetchTtsApi("/api/tts/status");
    if (!res.ok) {
      return { configured: false };
    }
    const data = (await res.json()) as Partial<TtsStatusResponse>;
    return {
      configured: Boolean(data.configured),
      keyFormatWarning: data.keyFormatWarning ?? null,
      modelId: data.modelId,
    };
  } catch {
    return { configured: false };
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

  if (character === "patient") {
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
    // Sedikit bedakan tempo & nada antara Ardi (tenang/lelah) dan Ns. Rina (hangat/jelas)
    if (character === "patient") {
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

export interface SttController {
  start: () => void;
  stop: () => void;
  abort: () => void;
}

export function createIndonesianRecognizer(handlers: {
  onStart: () => void;
  onTranscript: (text: string, isFinal: boolean) => void;
  onError: (friendlyMessage: string) => void;
  onEnd: () => void;
}): SttController | null {
  const Ctor = getRecognitionCtor();
  if (!Ctor) return null;

  const rec = new Ctor();
  rec.lang = "id-ID";
  rec.continuous = false;
  rec.interimResults = true;

  rec.onstart = () => handlers.onStart();
  rec.onresult = (event) => {
    let combined = "";
    let allFinal = true;
    for (let i = 0; i < event.results.length; i++) {
      const res = event.results[i];
      combined += res[0]?.transcript || "";
      if (!res.isFinal) allFinal = false;
    }
    handlers.onTranscript(combined.trim(), allFinal);
  };
  rec.onerror = (event) => {
    const code = event.error || "unknown";
    const msg =
      code === "not-allowed" || code === "service-not-allowed"
        ? "Izin mikrofon ditolak browser. Anda tetap dapat mengetik ucapan secara langsung."
        : code === "no-speech"
          ? "Suara tidak terdeteksi. Coba rekam ulang atau ketik ucapan Anda."
          : `Rekaman terhenti (${code}). Anda tetap dapat mengetik ucapan secara langsung.`;
    handlers.onError(msg);
  };
  rec.onend = () => handlers.onEnd();

  return {
    start: () => {
      stopSpeaking();
      try {
        rec.start();
      } catch {
        handlers.onError(
          "Mikrofon belum siap dimulai ulang. Coba klik Rekam sekali lagi atau ketik teks.",
        );
      }
    },
    stop: () => {
      try {
        rec.stop();
      } catch {
        handlers.onEnd();
      }
    },
    abort: () => {
      try {
        rec.abort();
      } catch {
        handlers.onEnd();
      }
    },
  };
}
