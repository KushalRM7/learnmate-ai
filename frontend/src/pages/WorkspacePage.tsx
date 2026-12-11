import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  Award,
  BookOpen,
  BrainCircuit,
  CheckCircle2,
  Languages,
  MessageCircle,
  Send,
  Sparkles,
} from "lucide-react";
import { api } from "../api";
import { VisualIntelligencePanel } from "../components/visuals/VisualIntelligencePanel";
import { VoiceControlBar } from "../components/VoiceControlBar";
import type {
  ExplanationMode,
  LanguageCode,
  LessonData,
  StudentProfile,
} from "../types";

interface Props {
  student: StudentProfile;
  lesson: LessonData | null;
  onLessonUpdated: (lesson: LessonData) => void;
  onGenerateNewLesson: (topic: string, subject: string, mode: ExplanationMode, lang: LanguageCode) => Promise<void>;
  onGoToAssessment: (tab: "quiz" | "teach_back" | "language_bridge", topic: string, subject: string, lessonId: number) => void;
}

const MODE_OPTIONS: { id: ExplanationMode; label: string }[] = [
  { id: "simple", label: "Simple" },
  { id: "detailed", label: "Detailed" },
  { id: "real_world", label: "Real-World" },
  { id: "technical", label: "Technical" },
  { id: "exam_prep", label: "Exam Prep" },
  { id: "mathematical", label: "Math / Derivations" },
];

const LANG_OPTIONS: { id: LanguageCode; label: string }[] = [
  { id: "en", label: "English" },
  { id: "kn", label: "ಕನ್ನಡ" },
  { id: "hi", label: "हिन्दी" },
  { id: "te", label: "తెలుగు" },
];

export const WorkspacePage: React.FC<Props> = ({
  student,
  lesson,
  onLessonUpdated,
  onGenerateNewLesson,
  onGoToAssessment,
}) => {
  const [topicInput, setTopicInput] = useState("Newton's Second Law");
  const [subjectInput, setSubjectInput] = useState("Physics");
  const [activeStepIndex, setActiveStepIndex] = useState(0);
  const [question, setQuestion] = useState("");
  const [busyMode, setBusyMode] = useState(false);
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setActiveStepIndex(0);
    setError(null);
  }, [lesson?.id]);

  const handleModeOrLangSwitch = async (lang?: LanguageCode, mode?: ExplanationMode) => {
    if (!lesson) return;
    setBusyMode(true);
    setError(null);
    try {
      const updated = await api.switchLesson(lesson.id, {
        language: lang,
        explanation_mode: mode,
      });
      onLessonUpdated(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not switch explanation mode.");
    } finally {
      setBusyMode(false);
    }
  };

  const sendQuestion = async (textToSend: string, method: "text" | "voice") => {
    if (!lesson || !textToSend.trim()) return;
    setAsking(true);
    setError(null);
    try {
      const res = await api.askFollowUp(lesson.id, {
        question: textToSend.trim(),
        language: lesson.language,
        explanation_mode: lesson.explanation_mode,
        input_method: method,
      });
      onLessonUpdated({
        ...lesson,
        conversations: [...lesson.conversations, res.student_turn, res.ai_turn],
      });
      if (method === "text") setQuestion("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not send follow-up question.");
    } finally {
      setAsking(false);
    }
  };

  const handleMarkComplete = async () => {
    if (!lesson) return;
    await api.completeLesson(lesson.id);
    onLessonUpdated({ ...lesson, is_completed: true });
  };

  if (!lesson) {
    return (
      <div className="mx-auto max-w-2xl rounded-3xl border border-slate-200 bg-white p-8 shadow-sm text-center space-y-5">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
          <Sparkles className="h-6 w-6" />
        </div>
        <h2 className="text-xl font-extrabold text-slate-900">Start an Interactive Visual Lesson</h2>
        <p className="text-sm text-slate-600">
          Pick any concept below and LEARNMATE AI will teach it step by step in{" "}
          <strong>{student.preferred_language.toUpperCase()}</strong> alongside a live visual explanation.
        </p>

        <div className="grid gap-3 sm:grid-cols-3 text-left">
          <select
            value={subjectInput}
            onChange={(e) => setSubjectInput(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm"
          >
            <option>Physics</option>
            <option>Mathematics</option>
            <option>Chemistry</option>
            <option>Computer Science</option>
          </select>
          <input
            type="text"
            value={topicInput}
            onChange={(e) => setTopicInput(e.target.value)}
            placeholder="Topic name..."
            className="sm:col-span-2 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm"
          />
        </div>

        <button
          type="button"
          onClick={() =>
            onGenerateNewLesson(topicInput, subjectInput, student.explanation_style, student.preferred_language)
          }
          className="inline-flex items-center gap-2 rounded-2xl bg-indigo-600 px-6 py-3 text-sm font-bold text-white hover:bg-indigo-700"
        >
          Launch Split-Screen Lesson
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    );
  }

  const lessonSpeechText = `${lesson.title}. ${lesson.summary}. ${lesson.sections
    .map((s) => `${s.heading}. ${s.content}`)
    .join(" ")}`;

  const lastAiReply =
    [...lesson.conversations].reverse().find((c) => c.role === "ai")?.message || lessonSpeechText;

  return (
    <div className="space-y-4">
      {/* Top Lesson Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-bold text-indigo-700">
              {lesson.subject}
            </span>
            <span
              className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                lesson.grounding_status === "general"
                  ? "bg-slate-100 text-slate-600"
                  : "bg-emerald-100 text-emerald-800"
              }`}
            >
              {lesson.grounding_status === "general"
                ? "AI Explanation"
                : "Grounded in Your Material"}
            </span>
            {lesson.is_fallback_ai && (
              <span className="rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-medium text-amber-800">
                Development Fallback Mode
              </span>
            )}
          </div>
          <h1 className="mt-1 text-lg font-extrabold text-slate-900 sm:text-xl">{lesson.title}</h1>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => onGoToAssessment("quiz", lesson.topic, lesson.subject, lesson.id)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-3 py-2 text-xs font-bold text-white hover:bg-teal-700"
          >
            <BrainCircuit className="h-3.5 w-3.5" />
            Take Adaptive Quiz
          </button>
          <button
            type="button"
            onClick={() => onGoToAssessment("teach_back", lesson.topic, lesson.subject, lesson.id)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-50 border border-indigo-200 px-3 py-2 text-xs font-bold text-indigo-700 hover:bg-indigo-100"
          >
            <Award className="h-3.5 w-3.5" />
            Teach Me Back
          </button>
          <button
            type="button"
            onClick={() => onGoToAssessment("language_bridge", lesson.topic, lesson.subject, lesson.id)}
            className="inline-flex items-center gap-1.5 rounded-xl bg-slate-100 px-3 py-2 text-xs font-bold text-slate-700 hover:bg-slate-200"
          >
            <Languages className="h-3.5 w-3.5" />
            English Bridge
          </button>
          {!lesson.is_completed ? (
            <button
              type="button"
              onClick={handleMarkComplete}
              className="inline-flex items-center gap-1 rounded-xl border border-emerald-300 bg-emerald-50 px-3 py-2 text-xs font-bold text-emerald-800 hover:bg-emerald-100"
            >
              <CheckCircle2 className="h-3.5 w-3.5" />
              Complete
            </button>
          ) : (
            <span className="inline-flex items-center gap-1 rounded-xl bg-emerald-100 px-3 py-2 text-xs font-bold text-emerald-800">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Completed
            </span>
          )}
        </div>
      </div>

      {/* Split Screen: LEFT Explanation & Voice / RIGHT Visual Intelligence */}
      <div className="grid gap-5 lg:grid-cols-12">
        {/* LEFT PANE */}
        <div className="space-y-4 lg:col-span-6">
          {/* Language & Mode Selectors */}
          <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-xs font-bold text-slate-600">Language:</span>
              <div className="flex flex-wrap gap-1.5">
                {LANG_OPTIONS.map((l) => (
                  <button
                    key={l.id}
                    type="button"
                    disabled={busyMode}
                    onClick={() => handleModeOrLangSwitch(l.id, undefined)}
                    className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                      lesson.language === l.id
                        ? "bg-indigo-600 text-white"
                        : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                    }`}
                  >
                    {l.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-2.5">
              <span className="text-xs font-bold text-slate-600">Mode:</span>
              <div className="flex flex-wrap gap-1.5">
                {MODE_OPTIONS.map((m) => (
                  <button
                    key={m.id}
                    type="button"
                    disabled={busyMode}
                    onClick={() => handleModeOrLangSwitch(undefined, m.id)}
                    className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                      lesson.explanation_mode === m.id
                        ? "bg-teal-600 text-white"
                        : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                    }`}
                  >
                    {m.label}
                  </button>
                ))}
              </div>
            </div>

            {busyMode && (
              <div className="text-xs font-medium text-indigo-600">
                Adapting lesson explanation...
              </div>
            )}
          </div>

          {/* Structured Lesson Sections */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
            <p className="rounded-xl bg-indigo-50/70 px-3.5 py-2.5 text-sm font-medium text-indigo-950">
              {lesson.summary}
            </p>

            <div className="space-y-3">
              {lesson.sections.map((sec) => {
                const isSynced = sec.visual_step_index === activeStepIndex;
                return (
                  <div
                    key={sec.id}
                    onClick={() => setActiveStepIndex(sec.visual_step_index)}
                    className={`cursor-pointer rounded-xl border p-4 transition ${
                      isSynced
                        ? "border-indigo-400 bg-indigo-50/40 ring-1 ring-indigo-200"
                        : "border-slate-200 hover:border-indigo-200"
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="text-sm font-bold text-slate-900">{sec.heading}</h3>
                      <span
                        className={`rounded-full px-2 py-0.5 text-[10px] font-bold ${
                          sec.source_attribution === "uploaded_material"
                            ? "bg-emerald-100 text-emerald-800"
                            : "bg-slate-100 text-slate-600"
                        }`}
                      >
                        {sec.source_attribution === "uploaded_material"
                          ? "From Your Material"
                          : "AI Teaching"}
                      </span>
                    </div>
                    <p className="mt-2 whitespace-pre-line text-sm leading-relaxed text-slate-700">
                      {sec.content}
                    </p>
                    {sec.key_terms.length > 0 && (
                      <div className="mt-2.5 flex flex-wrap gap-1.5">
                        {sec.key_terms.map((t, i) => (
                          <span key={i} className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] font-medium text-slate-700">
                            {t}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>

            {lesson.check_understanding_prompt && (
              <div className="rounded-xl border border-teal-200 bg-teal-50/70 p-3.5 text-xs text-teal-950">
                <strong className="flex items-center gap-1.5 mb-1">
                  <BookOpen className="h-3.5 w-3.5" />
                  Check Your Understanding:
                </strong>
                {lesson.check_understanding_prompt}
              </div>
            )}
          </div>

          {/* Unlimited Follow-Up Questions & Voice Control */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="flex items-center gap-2 text-sm font-bold text-slate-900">
                <MessageCircle className="h-4 w-4 text-indigo-600" />
                Ask Any Doubt — Unlimited & Fear-Free
              </h3>
              <button
                type="button"
                onClick={() => sendQuestion("I don't understand this yet. Can you explain with a simpler example?", "text")}
                className="text-xs font-semibold text-indigo-600 hover:underline"
              >
                &ldquo;Explain simpler!&rdquo;
              </button>
            </div>

            {lesson.conversations.length > 0 && (
              <div className="max-h-64 space-y-2.5 overflow-y-auto pr-1">
                {lesson.conversations.map((turn) => (
                  <div
                    key={turn.id}
                    className={`rounded-xl px-3.5 py-2.5 text-sm ${
                      turn.role === "student"
                        ? "ml-6 bg-indigo-600 text-white"
                        : "mr-6 border border-slate-200 bg-slate-50 text-slate-800"
                    }`}
                  >
                    <div className="mb-0.5 text-[10px] font-bold uppercase opacity-75">
                      {turn.role === "student" ? `You (${turn.input_method})` : "LEARNMATE AI"}
                    </div>
                    <div className="whitespace-pre-line leading-relaxed">{turn.message}</div>
                  </div>
                ))}
              </div>
            )}

            <VoiceControlBar
              language={lesson.language}
              voiceSpeed={student.voice_speed}
              textToRead={lastAiReply}
              onConfirmVoiceText={(txt) => sendQuestion(txt, "voice")}
            />

            <form
              onSubmit={(e) => {
                e.preventDefault();
                sendQuestion(question, "text");
              }}
              className="flex gap-2"
            >
              <input
                type="text"
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Type your doubt in English, Kannada, Hindi, Telugu, or mixed language..."
                className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
              />
              <button
                type="submit"
                disabled={asking || !question.trim()}
                className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-bold text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                <Send className="h-4 w-4" />
                {asking ? "..." : "Ask"}
              </button>
            </form>

            {error && (
              <div className="rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-xs text-rose-700">
                {error}
              </div>
            )}
          </div>
        </div>

        {/* RIGHT PANE — Visual Intelligence */}
        <div className="lg:col-span-6">
          <div className="lg:sticky lg:top-20">
            {lesson.visual ? (
              <VisualIntelligencePanel
                visual={lesson.visual}
                activeStepIndex={activeStepIndex}
                onSelectStep={setActiveStepIndex}
              />
            ) : (
              <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
                Loading visual companion...
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
