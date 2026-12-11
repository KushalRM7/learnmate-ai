import React, { useEffect, useState } from "react";
import { CheckCircle2, LogOut, Mic, Save } from "lucide-react";
import { api, clearStoredToken } from "../api";
import type { ExplanationMode, LanguageCode, StudentProfile } from "../types";

interface Props {
  student: StudentProfile;
  onUpdated: (profile: StudentProfile) => void;
  onSwitchStudent: () => void;
}

export const SettingsPage: React.FC<Props> = ({
  student,
  onUpdated,
  onSwitchStudent,
}) => {
  const [name, setName] = useState(student.name);
  const [level, setLevel] = useState(student.academic_level);
  const [stream, setStream] = useState(student.educational_stream);
  const [language, setLanguage] = useState<LanguageCode>(student.preferred_language);
  const [style, setStyle] = useState<ExplanationMode>(student.explanation_style);
  const [voiceEnabled, setVoiceEnabled] = useState(student.voice_enabled);
  const [voiceSpeed, setVoiceSpeed] = useState(student.voice_speed);
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [speechNotice, setSpeechNotice] = useState<string>("");

  useEffect(() => {
    api.speechCapabilities().then((r) => setSpeechNotice(r.speech.honest_capability_notice)).catch(() => {});
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg(null);
    try {
      const updated = await api.updateMe({
        name,
        academic_level: level,
        educational_stream: stream,
        preferred_language: language,
        explanation_style: style,
        voice_enabled: voiceEnabled,
        voice_speed: voiceSpeed,
      });
      onUpdated(updated);
      setSavedMsg("Your preferences were saved!");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-5">
        <div className="flex items-center justify-between border-b border-slate-100 pb-4">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">Learning & Voice Settings</h1>
            <p className="text-xs text-slate-500">Adjust your language, voice pace, and academic track anytime.</p>
          </div>
          <button
            type="button"
            onClick={() => {
              clearStoredToken();
              onSwitchStudent();
            }}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <LogOut className="h-3.5 w-3.5" />
            New / Switch Student
          </button>
        </div>

        <form onSubmit={handleSave} className="space-y-4">
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-bold text-slate-600">Student Name</label>
              <input
                type="text"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-600">Academic Level</label>
              <select
                value={level}
                onChange={(e) => setLevel(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option>School</option>
                <option>PU</option>
                <option>Undergraduate</option>
                <option>Postgraduate</option>
                <option>Engineering</option>
                <option>Medical</option>
                <option>Competitive Exams</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-slate-600">Educational Stream</label>
            <input
              type="text"
              value={stream}
              onChange={(e) => setStream(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm"
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-bold text-slate-600">Preferred Language</label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value as LanguageCode)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="kn">Kannada (ಕನ್ನಡ)</option>
                <option value="en">English (India)</option>
                <option value="hi">Hindi (हिन्दी)</option>
                <option value="te">Telugu (తెలుగు)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-600">Default Explanation Style</label>
              <select
                value={style}
                onChange={(e) => setStyle(e.target.value as ExplanationMode)}
                className="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="simple">Simple Explanation</option>
                <option value="detailed">Detailed Step-by-Step</option>
                <option value="real_world">Real-World Examples</option>
                <option value="technical">Technical Academic</option>
                <option value="exam_prep">Exam Preparation</option>
                <option value="mathematical">Mathematical & Derivations</option>
              </select>
            </div>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3">
            <label className="flex items-center justify-between text-sm font-semibold text-slate-800">
              <span className="flex items-center gap-2">
                <Mic className="h-4 w-4 text-indigo-600" />
                Voice Interaction Enabled
              </span>
              <input
                type="checkbox"
                checked={voiceEnabled}
                onChange={(e) => setVoiceEnabled(e.target.checked)}
                className="h-4 w-4 accent-indigo-600"
              />
            </label>
            <label className="block text-xs font-semibold text-slate-700">
              AI Voice Reading Speed: {voiceSpeed.toFixed(1)}×
              <input
                type="range"
                min="0.7"
                max="1.4"
                step="0.1"
                value={voiceSpeed}
                onChange={(e) => setVoiceSpeed(Number(e.target.value))}
                className="mt-1 w-full accent-indigo-600"
              />
            </label>
            {speechNotice && <p className="text-[11px] text-slate-500">{speechNotice}</p>}
          </div>

          {savedMsg && (
            <div className="flex items-center gap-2 rounded-xl border border-emerald-200 bg-emerald-50 px-3.5 py-2 text-xs font-semibold text-emerald-800">
              <CheckCircle2 className="h-4 w-4" />
              {savedMsg}
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-bold text-white hover:bg-indigo-700"
          >
            <Save className="h-4 w-4" />
            {saving ? "Saving..." : "Save Settings"}
          </button>
        </form>
      </div>
    </div>
  );
};
