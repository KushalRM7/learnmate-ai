import React, { useState } from "react";
import { ArrowRight, GraduationCap, Sparkles } from "lucide-react";
import { api } from "../api";
import type { ExplanationMode, LanguageCode, StudentProfile } from "../types";

interface Props {
  onComplete: (profile: StudentProfile) => void;
}

const LEVELS = [
  { label: "School", defaultStream: "Mathematics and Science" },
  { label: "PU", defaultStream: "Physics, Chemistry and Mathematics" },
  { label: "Undergraduate", defaultStream: "Computer Science and Mathematics" },
  { label: "Postgraduate", defaultStream: "Engineering & Research" },
  { label: "Engineering", defaultStream: "Computer Science & Core Engineering" },
  { label: "Medical", defaultStream: "Biology, Chemistry & Physics" },
  { label: "Competitive Exams", defaultStream: "JEE / NEET / GATE / CET" },
];

const SUBJECTS = [
  "Physics",
  "Mathematics",
  "Chemistry",
  "Computer Science",
  "Science",
  "Biology",
];

export const OnboardingPage: React.FC<Props> = ({ onComplete }) => {
  const [name, setName] = useState("");
  const [academicLevel, setAcademicLevel] = useState("PU");
  const [stream, setStream] = useState("Physics, Chemistry and Mathematics");
  const [subjects, setSubjects] = useState<string[]>(["Physics", "Mathematics"]);
  const [language, setLanguage] = useState<LanguageCode>("kn");
  const [style, setStyle] = useState<ExplanationMode>("simple");
  const [voiceEnabled, setVoiceEnabled] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const toggleSubject = (subj: string) => {
    setSubjects((prev) =>
      prev.includes(subj) ? prev.filter((s) => s !== subj) : [...prev, subj]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) {
      setError("Please enter your name so we can personalize your learning space.");
      return;
    }
    setSaving(true);
    setError(null);
    try {
      const profile = await api.onboardStudent({
        name: name.trim(),
        academic_level: academicLevel,
        educational_stream: stream,
        subject_interests: subjects.length ? subjects : ["Physics", "Mathematics"],
        preferred_language: language,
        explanation_style: style,
        voice_enabled: voiceEnabled,
        voice_speed: 1.0,
      });
      onComplete(profile);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save your profile.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl py-6">
      <div className="rounded-3xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
        <div className="flex items-center gap-3 pb-4 border-b border-slate-100">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-indigo-600 text-white">
            <GraduationCap className="h-6 w-6" />
          </div>
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">Welcome to LEARNMATE AI</h1>
            <p className="text-xs text-slate-500">
              Tell us how you learn best — you can change any of these anytime in Settings.
            </p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="mt-6 space-y-5">
          <div>
            <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
              Your Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g., Aarav, Kavya, Rohan"
              className="mt-1.5 w-full rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
            />
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
                Academic Level
              </label>
              <select
                value={academicLevel}
                onChange={(e) => {
                  const lvl = e.target.value;
                  setAcademicLevel(lvl);
                  const found = LEVELS.find((l) => l.label === lvl);
                  if (found) setStream(found.defaultStream);
                }}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              >
                {LEVELS.map((l) => (
                  <option key={l.label} value={l.label}>
                    {l.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
                Educational Stream
              </label>
              <input
                type="text"
                value={stream}
                onChange={(e) => setStream(e.target.value)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 px-3 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
              Preferred Learning Language
            </label>
            <div className="mt-2 grid grid-cols-2 gap-2.5 sm:grid-cols-4">
              {[
                { code: "kn" as const, label: "Kannada", sub: "ಕನ್ನಡ" },
                { code: "en" as const, label: "English", sub: "English (IN)" },
                { code: "hi" as const, label: "Hindi", sub: "हिन्दी" },
                { code: "te" as const, label: "Telugu", sub: "తెలుగు" },
              ].map((l) => (
                <button
                  key={l.code}
                  type="button"
                  onClick={() => setLanguage(l.code)}
                  className={`rounded-xl border p-3 text-left transition ${
                    language === l.code
                      ? "border-indigo-600 bg-indigo-50 ring-2 ring-indigo-200"
                      : "border-slate-200 hover:bg-slate-50"
                  }`}
                >
                  <div className="text-sm font-bold text-slate-900">{l.label}</div>
                  <div className="text-xs text-slate-500">{l.sub}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
              Subject Interests
            </label>
            <div className="mt-2 flex flex-wrap gap-2">
              {SUBJECTS.map((subj) => {
                const selected = subjects.includes(subj);
                return (
                  <button
                    key={subj}
                    type="button"
                    onClick={() => toggleSubject(subj)}
                    className={`rounded-full px-3.5 py-1.5 text-xs font-semibold transition ${
                      selected
                        ? "bg-teal-600 text-white"
                        : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                    }`}
                  >
                    {subj}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-xs font-bold uppercase tracking-wide text-slate-600">
                Starting Explanation Style
              </label>
              <select
                value={style}
                onChange={(e) => setStyle(e.target.value as ExplanationMode)}
                className="mt-1.5 w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              >
                <option value="simple">Simple (Beginner Friendly)</option>
                <option value="detailed">Detailed Step-by-Step</option>
                <option value="real_world">Real-World Examples</option>
                <option value="mathematical">Mathematical & Derivations</option>
                <option value="technical">Technical Academic</option>
                <option value="exam_prep">Exam Preparation</option>
              </select>
            </div>

            <div className="flex items-end">
              <label className="flex w-full cursor-pointer items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-sm">
                <span className="font-medium text-slate-700">Voice Interaction Enabled</span>
                <input
                  type="checkbox"
                  checked={voiceEnabled}
                  onChange={(e) => setVoiceEnabled(e.target.checked)}
                  className="h-4 w-4 accent-indigo-600"
                />
              </label>
            </div>
          </div>

          {error && (
            <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs text-rose-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="flex w-full items-center justify-center gap-2 rounded-2xl bg-indigo-600 px-6 py-3.5 text-sm font-bold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
          >
            <Sparkles className="h-4 w-4" />
            {saving ? "Creating Your Learning Space..." : "Enter My Learning Space"}
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>
      </div>
    </div>
  );
};
