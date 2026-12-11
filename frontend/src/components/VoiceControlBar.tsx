import React, { useState } from "react";
import { Check, Mic, MicOff, Volume2, VolumeX, X } from "lucide-react";
import type { LanguageCode } from "../types";
import {
  isSpeechRecognitionSupported,
  LANGUAGE_META,
  RecognitionHandle,
  speakText,
  startSpeechRecognition,
  stopSpeaking,
} from "../utils/speech";

interface VoiceControlBarProps {
  language: LanguageCode;
  voiceSpeed?: number;
  textToRead?: string;
  onConfirmVoiceText: (confirmedText: string) => void;
  compact?: boolean;
}

export const VoiceControlBar: React.FC<VoiceControlBarProps> = ({
  language,
  voiceSpeed = 1.0,
  textToRead,
  onConfirmVoiceText,
  compact = false,
}) => {
  const [listening, setListening] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [recHandle, setRecHandle] = useState<RecognitionHandle | null>(null);
  const [pendingTranscript, setPendingTranscript] = useState<string | null>(null);
  const [confidence, setConfidence] = useState<number>(1);
  const [voiceError, setVoiceError] = useState<string | null>(null);

  const sttSupported = isSpeechRecognitionSupported();

  const toggleMic = () => {
    setVoiceError(null);
    if (listening && recHandle) {
      recHandle.stop();
      setListening(false);
      return;
    }

    // Interrupt TTS if currently reading aloud so student can speak immediately
    if (speaking) {
      stopSpeaking();
      setSpeaking(false);
    }

    setListening(true);
    const handle = startSpeechRecognition(language, {
      onResult: (transcript, conf) => {
        setPendingTranscript(transcript);
        setConfidence(conf);
      },
      onError: (msg) => {
        setVoiceError(msg);
      },
      onEnd: () => {
        setListening(false);
        setRecHandle(null);
      },
    });
    if (handle) {
      setRecHandle(handle);
    } else {
      setListening(false);
    }
  };

  const toggleSpeak = () => {
    if (speaking) {
      stopSpeaking();
      setSpeaking(false);
      return;
    }
    if (!textToRead) return;
    setSpeaking(true);
    const ok = speakText(textToRead, language, voiceSpeed, () => setSpeaking(false));
    if (!ok) {
      setSpeaking(false);
      setVoiceError("Browser text-to-speech is unavailable for this device.");
    }
  };

  const confirmTranscript = () => {
    if (!pendingTranscript?.trim()) return;
    onConfirmVoiceText(pendingTranscript.trim());
    setPendingTranscript(null);
  };

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={toggleMic}
          title={
            sttSupported
              ? `Speak in ${LANGUAGE_META[language]?.label || "English"} (${LANGUAGE_META[language]?.bcp47})`
              : "Voice input not supported in this browser"
          }
          className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-xs font-semibold transition ${
            listening
              ? "bg-rose-600 text-white shadow-sm animate-pulse"
              : "bg-indigo-50 text-indigo-700 hover:bg-indigo-100 border border-indigo-200"
          }`}
        >
          {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
          <span>{listening ? "Listening... Tap to Stop" : compact ? "Speak" : `Speak (${LANGUAGE_META[language]?.native})`}</span>
        </button>

        {textToRead && (
          <button
            type="button"
            onClick={toggleSpeak}
            className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-2 text-xs font-semibold transition ${
              speaking
                ? "bg-amber-600 text-white"
                : "bg-slate-100 text-slate-700 hover:bg-slate-200 border border-slate-200"
            }`}
          >
            {speaking ? <VolumeX className="h-4 w-4" /> : <Volume2 className="h-4 w-4" />}
            <span>{speaking ? "Stop Voice" : compact ? "Listen" : "Listen Aloud"}</span>
          </button>
        )}

        {!sttSupported && (
          <span className="text-[11px] text-slate-500">
            Mic unavailable in this browser — type freely below.
          </span>
        )}
      </div>

      {/* Misheard-input confirmation & edit box */}
      {pendingTranscript !== null && (
        <div className="rounded-xl border border-indigo-200 bg-indigo-50/80 p-3 space-y-2">
          <div className="flex items-center justify-between text-xs font-medium text-indigo-900">
            <span>
              Heard you say ({Math.round(confidence * 100)}% confidence) — edit if anything was misheard:
            </span>
            <button
              type="button"
              onClick={() => setPendingTranscript(null)}
              className="text-slate-500 hover:text-slate-800"
              aria-label="Discard transcript"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <input
            type="text"
            value={pendingTranscript}
            onChange={(e) => setPendingTranscript(e.target.value)}
            className="w-full rounded-lg border border-indigo-200 bg-white px-3 py-1.5 text-sm text-slate-900 focus:border-indigo-500 focus:outline-none"
          />
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={confirmTranscript}
              className="inline-flex items-center gap-1 rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
            >
              <Check className="h-3.5 w-3.5" />
              Confirm & Send
            </button>
            <button
              type="button"
              onClick={() => setPendingTranscript(null)}
              className="rounded-lg px-2.5 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-200"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {voiceError && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-800">
          {voiceError}
        </div>
      )}
    </div>
  );
};
