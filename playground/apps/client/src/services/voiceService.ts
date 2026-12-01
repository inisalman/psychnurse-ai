// Layanan audio browser terisolasi (TTS & STT id-ID) dengan arsitektur siap-swap
// ke neural TTS / Whisper backend di tahap integrasi penuh.

export type VoiceCharacter = "preceptor" | "patient";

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
  if (!isSpeechSynthesisSupported()) return;
  try {
    window.speechSynthesis.cancel();
  } catch {
    // Abaikan jika browser memblokir cancel sebelum interaksi
  }
}

export function speakIndonesian(
  text: string,
  character: VoiceCharacter,
  callbacks?: { onStart?: () => void; onEnd?: () => void },
): boolean {
  const cleaned = text.trim();
  if (!cleaned || !isSpeechSynthesisSupported()) {
    callbacks?.onEnd?.();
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

    utterance.onstart = () => callbacks?.onStart?.();
    utterance.onend = () => callbacks?.onEnd?.();
    utterance.onerror = () => callbacks?.onEnd?.();

    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    callbacks?.onEnd?.();
    return false;
  }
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
