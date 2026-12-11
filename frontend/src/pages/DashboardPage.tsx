import React, { useEffect, useState } from "react";
import {
  ArrowRight,
  BookOpen,
  CalendarClock,
  FolderPlus,
  Play,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { api } from "../api";
import type { DashboardData, ExplanationMode, LanguageCode } from "../types";
import type { AppPage } from "../components/Navbar";

interface Props {
  onNavigate: (page: AppPage) => void;
  onStartTopic: (topic: string, subject: string, mode?: ExplanationMode, lang?: LanguageCode) => void;
  onOpenLesson: (lessonId: number) => void;
}

const QUICK_STARTERS = [
  { topic: "Newton's Second Law", subject: "Physics", track: "School / PU" },
  { topic: "Derivatives & Tangent Slope", subject: "Mathematics", track: "PU / Engineering" },
  { topic: "Ohm's Law & Circuits", subject: "Physics", track: "School / PU" },
  { topic: "Sorting Algorithms", subject: "Computer Science", track: "Degree / Engg" },
  { topic: "Molecular Bonding (H₂O & CO₂)", subject: "Chemistry", track: "School / PU" },
  { topic: "Neural Networks Forward Pass", subject: "Computer Science", track: "Engineering" },
];

export const DashboardPage: React.FC<Props> = ({
  onNavigate,
  onStartTopic,
  onOpenLesson,
}) => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [customTopic, setCustomTopic] = useState("");
  const [customSubject, setCustomSubject] = useState("Physics");

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.getDashboard();
      setData(res);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading || !data) {
    return (
      <div className="flex h-64 items-center justify-center text-sm text-slate-500">
        Loading your learning companion...
      </div>
    );
  }

  const handleQuickAsk = (e: React.FormEvent) => {
    e.preventDefault();
    if (!customTopic.trim()) return;
    onStartTopic(customTopic.trim(), customSubject);
  };

  const handleMarkRevised = async (id: number) => {
    await api.completeRevision(id);
    load();
  };

  return (
    <div className="space-y-8">
      {/* Encouraging Header */}
      <section className="rounded-3xl bg-gradient-to-r from-indigo-600 via-indigo-700 to-teal-600 p-6 text-white shadow-md sm:p-8">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-2">
            <div className="inline-flex items-center gap-1.5 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold">
              <Sparkles className="h-3.5 w-3.5" />
              {data.student.academic_level} · {data.student.educational_stream}
            </div>
            <h1 className="text-2xl font-extrabold sm:text-3xl">
              Let&apos;s understand this together, {data.student.name}.
            </h1>
            <p className="text-sm text-indigo-100">
              You&apos;re making steady progress. Ask unlimited questions in your preferred language — there is no rush here.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <button
              type="button"
              onClick={() => onNavigate("materials")}
              className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-xs font-bold text-indigo-700 shadow-sm hover:bg-indigo-50"
            >
              <FolderPlus className="h-4 w-4" />
              Upload Study Material
            </button>
            <button
              type="button"
              onClick={() => onNavigate("workspace")}
              className="inline-flex items-center gap-2 rounded-xl border border-white/30 bg-white/10 px-4 py-2.5 text-xs font-bold text-white hover:bg-white/20"
            >
              <Play className="h-4 w-4" />
              Open AI Workspace
            </button>
          </div>
        </div>

        {/* Authentic Stats */}
        <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-2xl bg-white/10 p-3.5">
            <div className="text-xs text-indigo-100">Topics Studied</div>
            <div className="mt-1 text-2xl font-extrabold">{data.total_topics_studied}</div>
          </div>
          <div className="rounded-2xl bg-white/10 p-3.5">
            <div className="text-xs text-indigo-100">Completed Lessons</div>
            <div className="mt-1 text-2xl font-extrabold">{data.completed_lessons}</div>
          </div>
          <div className="rounded-2xl bg-white/10 p-3.5">
            <div className="text-xs text-indigo-100">Uploaded Materials</div>
            <div className="mt-1 text-2xl font-extrabold">{data.total_materials}</div>
          </div>
          <div className="rounded-2xl bg-white/10 p-3.5">
            <div className="text-xs text-indigo-100">Concept Mastery Avg</div>
            <div className="mt-1 text-2xl font-extrabold">{data.average_mastery}%</div>
          </div>
        </div>
      </section>

      {/* Ask AI Directly */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <h2 className="text-base font-bold text-slate-900">Ask AI & Launch Interactive Lesson</h2>
        <p className="text-xs text-slate-500">
          Enter any topic from School, PU, or Engineering — or pick a visual starter below.
        </p>
        <form onSubmit={handleQuickAsk} className="mt-3 flex flex-col gap-3 sm:flex-row">
          <select
            value={customSubject}
            onChange={(e) => setCustomSubject(e.target.value)}
            className="rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-sm font-medium"
          >
            <option>Physics</option>
            <option>Mathematics</option>
            <option>Chemistry</option>
            <option>Computer Science</option>
            <option>Science</option>
          </select>
          <input
            type="text"
            value={customTopic}
            onChange={(e) => setCustomTopic(e.target.value)}
            placeholder="What would you like to understand today? e.g., Newton's Second Law"
            className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:border-indigo-500 focus:outline-none"
          />
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-bold text-white hover:bg-indigo-700"
          >
            Teach Me
            <ArrowRight className="h-4 w-4" />
          </button>
        </form>

        <div className="mt-4 grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {QUICK_STARTERS.map((item) => (
            <button
              key={item.topic}
              type="button"
              onClick={() => onStartTopic(item.topic, item.subject)}
              className="flex items-center justify-between rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-left transition hover:border-indigo-300 hover:bg-indigo-50/60"
            >
              <div>
                <div className="text-xs font-bold text-slate-900">{item.topic}</div>
                <div className="text-[11px] text-slate-500">
                  {item.subject} · {item.track}
                </div>
              </div>
              <ArrowRight className="h-4 w-4 text-indigo-500" />
            </button>
          ))}
        </div>
      </section>

      {/* Two-Column Activity & Revision Coach */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Recent Lessons */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
              <BookOpen className="h-4 w-4 text-indigo-600" />
              Continue Learning
            </h2>
          </div>

          {data.recent_lessons.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
              No lessons started yet. Pick a topic above or upload a PDF in Materials to start your first visual lesson!
            </div>
          ) : (
            <div className="space-y-2.5">
              {data.recent_lessons.map((les) => (
                <button
                  key={les.id}
                  type="button"
                  onClick={() => onOpenLesson(les.id)}
                  className="flex w-full items-center justify-between rounded-xl border border-slate-200 px-4 py-3 text-left hover:border-indigo-300 hover:bg-indigo-50/40"
                >
                  <div>
                    <div className="text-sm font-bold text-slate-900">{les.title}</div>
                    <div className="text-xs text-slate-500">
                      {les.subject} · Mode: {les.explanation_mode} · Lang: {les.language.toUpperCase()}
                    </div>
                  </div>
                  <span className="text-xs font-semibold text-indigo-600">Resume →</span>
                </button>
              ))}
            </div>
          )}
        </section>

        {/* Personal Revision Coach & Topics Needing Care */}
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
              <CalendarClock className="h-4 w-4 text-teal-600" />
              Personal Revision Coach
            </h2>
            <button
              type="button"
              onClick={() => onNavigate("analytics")}
              className="text-xs font-semibold text-indigo-600 hover:underline"
            >
              Full Analytics →
            </button>
          </div>

          {data.due_revisions.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
              Complete a lesson quiz or Teach Me Back activity and your spaced-repetition coach will recommend what to revise next.
            </div>
          ) : (
            <div className="space-y-2.5">
              {data.due_revisions.map((rev) => (
                <div key={rev.id} className="rounded-xl border border-amber-200 bg-amber-50/60 p-3.5 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-bold text-slate-900">
                      {rev.topic} <span className="text-xs font-normal text-slate-500">({rev.subject})</span>
                    </span>
                    <span className="rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-bold uppercase text-amber-800">
                      {rev.status}
                    </span>
                  </div>
                  <p className="text-xs text-slate-700">{rev.reason}</p>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() =>
                        onStartTopic(
                          rev.topic,
                          rev.subject,
                          (rev.recommended_approach as ExplanationMode) || "real_world"
                        )
                      }
                      className="rounded-lg bg-indigo-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-indigo-700"
                    >
                      Revise with {rev.recommended_approach.replace("_", " ")} example
                    </button>
                    <button
                      type="button"
                      onClick={() => handleMarkRevised(rev.id)}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                    >
                      Mark Revised
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Recommended Next */}
          {data.recommended_next_topics.length > 0 && (
            <div className="pt-2 border-t border-slate-100">
              <div className="mb-2 flex items-center gap-1.5 text-xs font-bold text-slate-700">
                <TrendingUp className="h-3.5 w-3.5 text-emerald-600" />
                Recommended Next on Your Knowledge Map
              </div>
              <div className="flex flex-wrap gap-2">
                {data.recommended_next_topics.map((rec) => (
                  <button
                    key={rec.topic}
                    type="button"
                    onClick={() => onStartTopic(rec.topic, rec.subject)}
                    className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:text-indigo-700"
                  >
                    {rec.topic} ({rec.subject})
                  </button>
                ))}
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
};
