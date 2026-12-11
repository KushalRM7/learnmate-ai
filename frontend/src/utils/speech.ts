import type { LanguageCode } from "../types";

export const LANGUAGE_META: Record<
  LanguageCode,
  { code: LanguageCode; label: string; native: string; bcp47: string }
> = {
  en: { code: "en", label: "English", native: "English", bcp47: "en-IN" },
  kn: { code: "kn", label: "Kannada", native: "ಕನ್ನಡ", bcp47: "kn-IN" },
  hi: { code: "hi", label: "Hindi", native: "हिन्दी", bcp47: "hi-IN" },
  te: { code: "te", label: "Telugu", native: "తెలుగు", bcp47: "te-IN" },
};

export function isSpeechRecognitionSupported(): boolean {
  if (typeof window === "undefined") return false;
  const w = window as unknown as Record<string, unknown>;
  return Boolean(w.SpeechRecognition || w.webkitSpeechRecognition);
}

export function isSpeechSynthesisSupported(): boolean {
  return typeof window !== "undefined" && "speechSynthesis" in window;
}

export function speakText(text: string, lang: LanguageCode, rate = 1.0, onEnd?: () => void): boolean {
  if (!isSpeechSynthesisSupported() || !text.trim()) return false;
  try {
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const targetBcp = LANGUAGE_META[lang]?.bcp47 || "en-IN";
    utterance.lang = targetBcp;
    utterance.rate = Math.max(0.6, Math.min(1.5, rate));

    const voices = window.speechSynthesis.getVoices();
    const exact = voices.find((v) => v.lang.toLowerCase() === targetBcp.toLowerCase());
    const prefix = voices.find((v) => v.lang.toLowerCase().startsWith(lang));
    if (exact) utterance.voice = exact;
    else if (prefix) utterance.voice = prefix;

    if (onEnd) {
      utterance.onend = onEnd;
      utterance.onerror = onEnd;
    }
    window.speechSynthesis.speak(utterance);
    return true;
  } catch {
    return false;
  }
}

export function stopSpeaking(): void {
  if (isSpeechSynthesisSupported()) {
    window.speechSynthesis.cancel();
  }
}

export interface RecognitionHandle {
  stop: () => void;
}

export function startSpeechRecognition(
  lang: LanguageCode,
  callbacks: {
    onResult: (transcript: string, confidence: number) => void;
    onError: (message: string) => void;
    onEnd: () => void;
  }
): RecognitionHandle | null {
  if (!isSpeechRecognitionSupported()) {
    callbacks.onError(
      "Voice input is not supported in this browser. Try Chrome/Edge or use text input below."
    );
    return null;
  }

  const w = window as unknown as Record<string, new () => {
    lang: string;
    interimResults: boolean;
    maxAlternatives: number;
    continuous: boolean;
    onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string; confidence: number }>> }) => void) | null;
    onerror: ((e: { error: string }) => void) | null;
    onend: (() => void) | null;
    start: () => void;
    stop: () => void;
  }>;

  const SpeechRec = w.SpeechRecognition || w.webkitSpeechRecognition;
  const recognition = new SpeechRec();
  recognition.lang = LANGUAGE_META[lang]?.bcp47 || "en-IN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  recognition.continuous = false;

  recognition.onresult = (event) => {
    const first = event.results?.[0]?.[0];
    if (first?.transcript) {
      callbacks.onResult(first.transcript, first.confidence ?? 0.8);
    } else {
      callbacks.onError("Could not catch any words. Please try speaking again or type your question.");
    }
  };

  recognition.onerror = (event) => {
    const err = event.error || "unknown";
    if (err === "not-allowed" || err === "service-not-allowed") {
      callbacks.onError("Microphone permission was denied. Allow mic access or type your message anytime.");
    } else if (err === "no-speech") {
      callbacks.onError("No speech detected. Try speaking closer to your mic or type below.");
    } else {
      callbacks.onError(`Voice capture issue (${err}). You can type or retry speaking.`);
    }
  };

  recognition.onend = () => {
    callbacks.onEnd();
  };

  try {
    recognition.start();
    return { stop: () => recognition.stop() };
  } catch {
    callbacks.onError("Unable to start microphone right now.");
    return null;
  }
}
