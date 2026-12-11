import React, { useEffect, useState } from "react";
import {
  AlertTriangle,
  Award,
  BrainCircuit,
  CheckCircle2,
  Languages,
  Send,
  Sparkles,
} from "lucide-react";
import { api } from "../api";
import { VoiceControlBar } from "../components/VoiceControlBar";
import type {
  AnswerEvaluation,
  AssessmentData,
  LanguageBridgeEval,
  LanguageBridgePrompt,
  LanguageCode,
  StudentProfile,
  TeachBackResult,
} from "../types";

interface Props {
  student: StudentProfile;
  initialContext?: {
    tab: "quiz" | "teach_back" | "language_bridge";
    topic: string;
    subject: string;
    lessonId?: number | null;
  } | null;
  onReteachTopic: (topic: string, subject: string) => void;
}

export const AssessmentsPage: React.FC<Props> = ({
  student,
  initialContext,
  onReteachTopic,
}) => {
  const [tab, setTab] = useState<"quiz" | "teach_back" | "language_bridge">(
    initialContext?.tab || "quiz"
  );
  const [topic, setTopic] = useState(initialContext?.topic || "Newton's Second Law");
  const [subject, setSubject] = useState(initialContext?.subject || "Physics");
  const [lessonId] = useState<number | null>(initialContext?.lessonId ?? null);

  // Quiz state
  const [quiz, setQuiz] = useState<AssessmentData | null>(null);
  const [answers, setAnswers] = useState<Record<number, string>>({});
  const [evaluations, setEvaluations] = useState<Record<number, AnswerEvaluation>>({});
  const [loadingQuiz, setLoadingQuiz] = useState(false);

  // Teach Me Back state
  const [teachText, setTeachText] = useState("");
  const [teachResult, setTeachResult] = useState<TeachBackResult | null>(null);
  const [loadingTeach, setLoadingTeach] = useState(false);

  // Language Bridge state
  const [bridgeSourceLang, setBridgeSourceLang] = useState<LanguageCode>(
    student.preferred_language === "en" ? "kn" : student.preferred_language
  );
  const [bridgePrompt, setBridgePrompt] = useState<LanguageBridgePrompt | null>(null);
  const [bridgeInput, setBridgeInput] = useState("");
  const [bridgeEval, setBridgeEval] = useState<LanguageBridgeEval | null>(null);
  const [loadingBridge, setLoadingBridge] = useState(false);

  useEffect(() => {
    if (initialContext) {
      setTab(initialContext.tab);
      setTopic(initialContext.topic);
      setSubject(initialContext.subject);
    }
  }, [initialContext]);

  const handleGenerateQuiz = async () => {
    setLoadingQuiz(true);
    setEvaluations({});
    setAnswers({});
    try {
      const res = await api.createQuiz({
        lesson_id: lessonId,
        topic,
        subject,
        language: student.preferred_language,
        num_questions: 4,
      });
      setQuiz(res);
    } finally {
      setLoadingQuiz(false);
    }
  };

  const handleSubmitAnswer = async (qId: number, responseText: string, method: "text" | "voice") => {
    if (!quiz || !responseText.trim()) return;
    const ev = await api.submitAnswer(quiz.id, {
      question_id: qId,
      student_response: responseText.trim(),
      input_method: method,
      language: student.preferred_language,
    });
    setEvaluations((prev) => ({ ...prev, [qId]: ev }));
    setQuiz((prev) =>
      prev ? { ...prev, score_percent: ev.assessment_score_percent ?? prev.score_percent } : prev
    );
  };

  const handleTeachBackSubmit = async (textToEval: string, method: "text" | "voice") => {
    if (!textToEval.trim()) return;
    setLoadingTeach(true);
    try {
      const res = await api.submitTeachBack({
        lesson_id: lessonId,
        topic,
        subject,
        language: student.preferred_language,
        student_explanation: textToEval.trim(),
        input_method: method,
      });
      setTeachResult(res);
    } finally {
      setLoadingTeach(false);
    }
  };

  const handleStartBridge = async () => {
    setLoadingBridge(true);
    setBridgeEval(null);
    try {
      const p = await api.startLanguageBridge({
        topic,
        subject,
        source_language: bridgeSourceLang,
      });
      setBridgePrompt(p);
    } finally {
      setLoadingBridge(false);
    }
  };

  const handleEvaluateBridge = async (textToEval: string, method: "text" | "voice") => {
    if (!textToEval.trim()) return;
    setLoadingBridge(true);
    try {
      const res = await api.evaluateLanguageBridge({
        topic,
        subject,
        source_language: bridgeSourceLang,
        student_english_explanation: textToEval.trim(),
        input_method: method,
      });
      setBridgeEval(res);
    } finally {
      setLoadingBridge(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header & Topic Picker */}
      <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-2xl font-extrabold text-slate-900">
              Understanding Lab: Quiz, Teach Back & Language Bridge
            </h1>
            <p className="text-xs text-slate-600">
              We never judge your subject knowledge by your English grammar. Every mistake is just a clue to help you understand deeper.
            </p>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-3">
          <select
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option>Physics</option>
            <option>Mathematics</option>
            <option>Chemistry</option>
            <option>Computer Science</option>
            <option>Science</option>
          </select>
          <input
            type="text"
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Concept / Topic..."
            className="sm:col-span-2 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
          />
        </div>

        <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-3">
          {[
            { id: "quiz" as const, label: "Adaptive Quiz", icon: <BrainCircuit className="h-4 w-4" /> },
            { id: "teach_back" as const, label: "Teach Me Back", icon: <Award className="h-4 w-4" /> },
            { id: "language_bridge" as const, label: "Language Bridge (Regional → English)", icon: <Languages className="h-4 w-4" /> },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`inline-flex items-center gap-1.5 rounded-xl px-4 py-2 text-xs font-bold transition ${
                tab === t.id
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {t.icon}
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* TAB 1: ADAPTIVE QUIZ */}
      {tab === "quiz" && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
            <div className="text-sm text-slate-700">
              Generate conceptual, application, and MCQ questions for <strong>{topic}</strong>.
              {quiz?.score_percent !== null && quiz?.score_percent !== undefined && (
                <span className="ml-3 rounded-full bg-indigo-100 px-3 py-0.5 text-xs font-bold text-indigo-800">
                  Current Conceptual Score: {quiz.score_percent}%
                </span>
              )}
            </div>
            <button
              type="button"
              onClick={handleGenerateQuiz}
              disabled={loadingQuiz}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white hover:bg-indigo-700"
            >
              <Sparkles className="h-4 w-4" />
              {loadingQuiz ? "Generating..." : quiz ? "New Quiz" : "Start Adaptive Quiz"}
            </button>
          </div>

          {quiz && (
            <div className="space-y-4">
              {quiz.questions.map((q, idx) => {
                const ev = evaluations[q.id];
                return (
                  <div key={q.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold uppercase tracking-wide text-indigo-600">
                        Question {idx + 1} · {q.question_type.replace("_", " ")} · {q.difficulty}
                      </span>
                      {q.grounded_in_material && (
                        <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-[10px] font-bold text-emerald-800">
                          From Uploaded Material
                        </span>
                      )}
                    </div>
                    <p className="text-sm font-semibold text-slate-900">{q.prompt}</p>

                    {q.options.length > 0 ? (
                      <div className="grid gap-2 sm:grid-cols-2">
                        {q.options.map((opt) => (
                          <button
                            key={opt}
                            type="button"
                            disabled={Boolean(ev)}
                            onClick={() => {
                              setAnswers((p) => ({ ...p, [q.id]: opt }));
                              handleSubmitAnswer(q.id, opt, "text");
                            }}
                            className={`rounded-xl border px-3.5 py-2.5 text-left text-xs font-semibold transition ${
                              answers[q.id] === opt
                                ? "border-indigo-600 bg-indigo-50 text-indigo-900"
                                : "border-slate-200 hover:bg-slate-50"
                            }`}
                          >
                            {opt}
                          </button>
                        ))}
                      </div>
                    ) : (
                      <div className="space-y-2">
                        <VoiceControlBar
                          language={student.preferred_language}
                          voiceSpeed={student.voice_speed}
                          onConfirmVoiceText={(txt) => {
                            setAnswers((p) => ({ ...p, [q.id]: txt }));
                            handleSubmitAnswer(q.id, txt, "voice");
                          }}
                          compact
                        />
                        <div className="flex gap-2">
                          <input
                            type="text"
                            disabled={Boolean(ev)}
                            value={answers[q.id] || ""}
                            onChange={(e) => setAnswers((p) => ({ ...p, [q.id]: e.target.value }))}
                            placeholder="Explain your answer in your own words..."
                            className="flex-1 rounded-xl border border-slate-300 px-3.5 py-2 text-sm"
                          />
                          <button
                            type="button"
                            disabled={Boolean(ev) || !(answers[q.id] || "").trim()}
                            onClick={() => handleSubmitAnswer(q.id, answers[q.id] || "", "text")}
                            className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white hover:bg-indigo-700 disabled:opacity-50"
                          >
                            <Send className="h-3.5 w-3.5" />
                            Check
                          </button>
                        </div>
                      </div>
                    )}

                    {ev && (
                      <div
                        className={`rounded-xl border p-4 text-xs space-y-2 ${
                          ev.is_correct
                            ? "border-emerald-200 bg-emerald-50 text-emerald-950"
                            : "border-amber-200 bg-amber-50 text-amber-950"
                        }`}
                      >
                        <div className="flex items-center gap-2 font-bold">
                          {ev.is_correct ? (
                            <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                          ) : (
                            <AlertTriangle className="h-4 w-4 text-amber-600" />
                          )}
                          <span>
                            {ev.is_correct ? "Great Understanding!" : "Let's clarify this together"} · Conceptual Score: {ev.conceptual_score}%
                          </span>
                        </div>
                        <p>{ev.feedback}</p>
                        {ev.detected_misconception && (
                          <div className="rounded-lg bg-white/70 p-2.5 border border-amber-200">
                            <strong>Detected Misconception:</strong> {ev.detected_misconception}
                          </div>
                        )}
                        {ev.recommended_prerequisite && (
                          <div className="rounded-lg bg-white/70 p-2.5 border border-indigo-200 text-indigo-900">
                            <strong>Knowledge Map Tip:</strong> {ev.recommended_prerequisite}
                          </div>
                        )}
                        {!ev.is_correct && (
                          <button
                            type="button"
                            onClick={() => onReteachTopic(topic, subject)}
                            className="rounded-lg bg-indigo-600 px-3 py-1.5 font-semibold text-white hover:bg-indigo-700"
                          >
                            Explain This Concept Another Way →
                          </button>
                        )}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* TAB 2: TEACH ME BACK */}
      {tab === "teach_back" && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
          <div>
            <h2 className="text-lg font-bold text-slate-900">
              Can you explain &ldquo;{topic}&rdquo; in your own words?
            </h2>
            <p className="text-xs text-slate-600">
              Pretend you are teaching a friend! Speak or type naturally — your subject understanding is evaluated separately from English grammar.
            </p>
          </div>

          <VoiceControlBar
            language={student.preferred_language}
            voiceSpeed={student.voice_speed}
            onConfirmVoiceText={(txt) => {
              setTeachText(txt);
              handleTeachBackSubmit(txt, "voice");
            }}
          />

          <textarea
            rows={4}
            value={teachText}
            onChange={(e) => setTeachText(e.target.value)}
            placeholder={`Explain ${topic} in your own words (include an example if you can!)...`}
            className="w-full rounded-xl border border-slate-300 p-3.5 text-sm focus:border-indigo-500 focus:outline-none"
          />

          <button
            type="button"
            disabled={loadingTeach || teachText.trim().length < 3}
            onClick={() => handleTeachBackSubmit(teachText, "text")}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-bold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            <Award className="h-4 w-4" />
            {loadingTeach ? "Evaluating Your Explanation..." : "Submit My Explanation"}
          </button>

          {teachResult && (
            <div className="mt-4 rounded-2xl border border-indigo-200 bg-indigo-50/50 p-5 space-y-3 text-sm">
              <div className="flex flex-wrap gap-3">
                <div className="rounded-xl bg-white px-4 py-2 border border-indigo-100">
                  <div className="text-[11px] text-slate-500">Subject Understanding</div>
                  <div className="text-xl font-extrabold text-indigo-700">
                    {teachResult.understanding_score}%
                  </div>
                </div>
                {teachResult.english_fluency_score !== null && teachResult.english_fluency_score !== undefined && (
                  <div className="rounded-xl bg-white px-4 py-2 border border-slate-200">
                    <div className="text-[11px] text-slate-500">English Fluency (Separate)</div>
                    <div className="text-xl font-extrabold text-teal-700">
                      {teachResult.english_fluency_score}%
                    </div>
                  </div>
                )}
              </div>

              <p className="font-medium text-slate-800">{teachResult.supportive_feedback}</p>
              <div className="grid gap-3 sm:grid-cols-2 text-xs">
                <div className="rounded-xl bg-white p-3 border border-emerald-200">
                  <strong className="text-emerald-800">Concepts You Covered:</strong>
                  <ul className="mt-1 list-disc pl-4 text-slate-700">
                    {teachResult.concepts_covered.map((c, i) => (
                      <li key={i}>{c}</li>
                    ))}
                  </ul>
                </div>
                <div className="rounded-xl bg-white p-3 border border-amber-200">
                  <strong className="text-amber-800">Ideas to Add Next Time:</strong>
                  <ul className="mt-1 list-disc pl-4 text-slate-700">
                    {(teachResult.missing_concepts.length ? teachResult.missing_concepts : ["None missing — great coverage!"]).map(
                      (c, i) => (
                        <li key={i}>{c}</li>
                      )
                    )}
                  </ul>
                </div>
              </div>
              <p className="text-xs text-slate-700">
                <strong>Logical Flow:</strong> {teachResult.logical_flow_feedback}
              </p>
              <p className="text-xs text-slate-700">
                <strong>Example Application:</strong> {teachResult.application_feedback}
              </p>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: LANGUAGE BRIDGE */}
      {tab === "language_bridge" && (
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-lg font-bold text-slate-900">
                Language Bridge: Regional Understanding → Academic English
              </h2>
              <p className="text-xs text-slate-600">
                First understand comfortably in your mother tongue, then practice expressing the exact same idea in academic English.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <select
                value={bridgeSourceLang}
                onChange={(e) => setBridgeSourceLang(e.target.value as LanguageCode)}
                className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs font-semibold"
              >
                <option value="kn">From Kannada (ಕನ್ನಡ)</option>
                <option value="hi">From Hindi (हिन्दी)</option>
                <option value="te">From Telugu (తెలుగు)</option>
              </select>
              <button
                type="button"
                onClick={handleStartBridge}
                disabled={loadingBridge}
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-bold text-white hover:bg-indigo-700"
              >
                Load Vocabulary Bridge
              </button>
            </div>
          </div>

          {bridgePrompt && (
            <div className="space-y-4 pt-2">
              <p className="rounded-xl bg-teal-50 px-4 py-3 text-sm text-teal-950">
                {bridgePrompt.intro_message}
              </p>

              <div className="grid gap-3 sm:grid-cols-2">
                {bridgePrompt.key_terms.map((term, idx) => (
                  <div key={idx} className="rounded-xl border border-slate-200 bg-slate-50 p-3.5">
                    <div className="text-xs font-bold text-indigo-700">{term.regional}</div>
                    <div className="text-sm font-extrabold text-slate-900">→ {term.english}</div>
                    <p className="mt-1 text-xs text-slate-600">{term.meaning}</p>
                  </div>
                ))}
              </div>

              <div className="rounded-xl border border-slate-200 p-4 space-y-2">
                <div className="text-xs font-bold uppercase text-slate-500">Helpful English Sentence Structures</div>
                <ul className="space-y-1 text-xs text-slate-700 list-disc pl-4">
                  {bridgePrompt.sentence_frames.map((f, i) => (
                    <li key={i}>{f}</li>
                  ))}
                </ul>
              </div>

              <div className="space-y-2">
                <label className="block text-xs font-bold text-slate-700">{bridgePrompt.practice_prompt}</label>
                <VoiceControlBar
                  language="en"
                  voiceSpeed={student.voice_speed}
                  onConfirmVoiceText={(txt) => {
                    setBridgeInput(txt);
                    handleEvaluateBridge(txt, "voice");
                  }}
                />
                <textarea
                  rows={3}
                  value={bridgeInput}
                  onChange={(e) => setBridgeInput(e.target.value)}
                  placeholder="Try explaining this concept in academic English..."
                  className="w-full rounded-xl border border-slate-300 p-3 text-sm"
                />
                <button
                  type="button"
                  disabled={loadingBridge || bridgeInput.trim().length < 3}
                  onClick={() => handleEvaluateBridge(bridgeInput, "text")}
                  className="rounded-xl bg-teal-600 px-5 py-2 text-xs font-bold text-white hover:bg-teal-700 disabled:opacity-50"
                >
                  Evaluate My English Explanation
                </button>
              </div>

              {bridgeEval && (
                <div className="rounded-2xl border border-teal-200 bg-teal-50/50 p-5 space-y-3 text-sm">
                  <div className="flex flex-wrap gap-3">
                    <div className="rounded-xl bg-white px-4 py-2 border border-indigo-200">
                      <div className="text-[11px] text-slate-500">Subject Understanding</div>
                      <div className="text-xl font-extrabold text-indigo-700">
                        {bridgeEval.subject_understanding_score}%
                      </div>
                    </div>
                    <div className="rounded-xl bg-white px-4 py-2 border border-teal-200">
                      <div className="text-[11px] text-slate-500">Academic English Communication</div>
                      <div className="text-xl font-extrabold text-teal-700">
                        {bridgeEval.english_communication_score}%
                      </div>
                    </div>
                  </div>
                  <p className="text-xs text-slate-800">
                    <strong>Subject Feedback:</strong> {bridgeEval.subject_feedback}
                  </p>
                  <p className="text-xs text-slate-800">
                    <strong>English Feedback:</strong> {bridgeEval.english_feedback}
                  </p>
                  <div className="rounded-xl bg-white p-3 border border-slate-200 text-xs">
                    <strong>Polished Academic Example:</strong> {bridgeEval.polished_academic_example}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
