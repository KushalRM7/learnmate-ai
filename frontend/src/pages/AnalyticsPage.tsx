import React, { useEffect, useState } from "react";
import {
  CalendarClock,
  CheckCircle2,
  Compass,
  History,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { api } from "../api";
import type { AnalyticsData, ExplanationMode, KnowledgeTrack } from "../types";

interface Props {
  onStartTopic: (topic: string, subject: string, mode?: ExplanationMode) => void;
}

export const AnalyticsPage: React.FC<Props> = ({ onStartTopic }) => {
  const [analytics, setAnalytics] = useState<AnalyticsData | null>(null);
  const [tracks, setTracks] = useState<KnowledgeTrack[]>([]);
  const [selectedTrack, setSelectedTrack] = useState<string>("Physics");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [an, km] = await Promise.all([api.getAnalytics(), api.getKnowledgeMap()]);
      setAnalytics(an);
      setTracks(km.tracks);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  if (loading || !analytics) {
    return <div className="py-16 text-center text-sm text-slate-500">Loading your learning analytics...</div>;
  }

  const activeTrack = tracks.find((t) => t.subject === selectedTrack) || tracks[0];

  const statusBadge = (status: string) => {
    switch (status) {
      case "strong":
        return "border-emerald-400 bg-emerald-50 text-emerald-900";
      case "building":
        return "border-indigo-300 bg-indigo-50 text-indigo-900";
      case "needs_review":
        return "border-amber-400 bg-amber-50 text-amber-900";
      default:
        return "border-slate-200 bg-white text-slate-700";
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900">
          Learning Analytics & Knowledge Map
        </h1>
        <p className="text-xs text-slate-600">
          Mastery combines lesson exploration, quiz reasoning, Teach Me Back, and practical application — never a single score.
        </p>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="text-xs text-slate-500">Topics Studied</div>
          <div className="mt-1 text-2xl font-extrabold text-slate-900">{analytics.overview.total_topics_studied}</div>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="text-xs text-slate-500">Avg Multi-Evidence Mastery</div>
          <div className="mt-1 text-2xl font-extrabold text-indigo-600">{analytics.overview.average_mastery}%</div>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="text-xs text-slate-500">Teach Me Backs</div>
          <div className="mt-1 text-2xl font-extrabold text-teal-600">{analytics.overview.teach_backs_completed}</div>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="text-xs text-slate-500">Completed Lessons</div>
          <div className="mt-1 text-2xl font-extrabold text-emerald-600">{analytics.overview.completed_lessons}</div>
        </div>
      </div>

      {/* Interactive Knowledge Map */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
              <Compass className="h-4 w-4 text-indigo-600" />
              Interactive Knowledge Map (Prerequisite Path)
            </h2>
            <p className="text-xs text-slate-500">
              Click any concept node to learn it or revise its prerequisite foundations.
            </p>
          </div>

          <div className="flex flex-wrap gap-1.5">
            {tracks.map((t) => (
              <button
                key={t.subject}
                type="button"
                onClick={() => setSelectedTrack(t.subject)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold ${
                  selectedTrack === t.subject
                    ? "bg-indigo-600 text-white"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {t.subject}
              </button>
            ))}
          </div>
        </div>

        {activeTrack && (
          <div className="flex flex-wrap items-center gap-3 rounded-2xl bg-slate-50 p-4 border border-slate-100">
            {activeTrack.nodes.map((node, idx) => (
              <React.Fragment key={node.id}>
                <button
                  type="button"
                  onClick={() => onStartTopic(node.label, activeTrack.subject)}
                  className={`rounded-xl border-2 px-4 py-3 text-left transition hover:shadow-md ${statusBadge(node.status)}`}
                >
                  <div className="text-xs font-extrabold">{node.label}</div>
                  <div className="mt-0.5 text-[10px] opacity-80">{node.level}</div>
                  <div className="mt-1.5 text-[11px] font-bold">
                    {node.mastery_score !== null ? `Mastery: ${node.mastery_score}%` : "Click to start"}
                  </div>
                </button>
                {idx < activeTrack.nodes.length - 1 && (
                  <span className="text-lg font-bold text-slate-400">→</span>
                )}
              </React.Fragment>
            ))}
          </div>
        )}
      </section>

      {/* Concept Mastery Breakdown & Revision Coach */}
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
          <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
            <TrendingUp className="h-4 w-4 text-emerald-600" />
            Concept Mastery Breakdown
          </h2>

          {analytics.concept_mastery.length === 0 ? (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
              Start a lesson or quiz to build your real concept mastery profile.
            </div>
          ) : (
            <div className="space-y-3">
              {analytics.concept_mastery.map((m) => (
                <div key={m.topic} className="rounded-xl border border-slate-100 bg-slate-50 p-3.5">
                  <div className="flex items-center justify-between text-xs font-bold text-slate-900">
                    <span>{m.topic} ({m.subject})</span>
                    <span className="text-indigo-700">{m.mastery_score}% · {m.confidence_level}</span>
                  </div>
                  <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-teal-500"
                      style={{ width: `${Math.min(100, m.mastery_score)}%` }}
                    />
                  </div>
                  <div className="mt-2 flex flex-wrap gap-3 text-[11px] text-slate-600">
                    <span>Lesson Views: {m.lesson_views}</span>
                    <span>Quiz: {m.quiz_accuracy !== null && m.quiz_accuracy !== undefined ? `${m.quiz_accuracy}%` : "—"}</span>
                    <span>Teach Back: {m.teach_back_score !== null && m.teach_back_score !== undefined ? `${m.teach_back_score}%` : "—"}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
          <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
            <CalendarClock className="h-4 w-4 text-amber-600" />
            Spaced-Repetition Reminders & Misconceptions
          </h2>

          {analytics.revision_reminders.map((r) => (
            <div key={r.id} className="rounded-xl border border-amber-200 bg-amber-50/60 p-3 text-xs space-y-1.5">
              <div className="flex justify-between font-bold text-slate-900">
                <span>{r.topic}</span>
                <span>Every {r.interval_days} day(s) · {r.status}</span>
              </div>
              <p className="text-slate-700">{r.reason}</p>
              <button
                type="button"
                onClick={() => onStartTopic(r.topic, r.subject, r.recommended_approach as ExplanationMode)}
                className="rounded-lg bg-indigo-600 px-3 py-1 font-semibold text-white hover:bg-indigo-700"
              >
                Revise Now
              </button>
            </div>
          ))}

          {analytics.repeated_misconceptions.map((mc) => (
            <div key={mc.id} className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs space-y-1">
              <div className="font-bold text-slate-900">
                {mc.topic} (noticed {mc.occurrence_count}×)
              </div>
              <p className="text-slate-700">{mc.description}</p>
              <p className="text-emerald-800">
                <CheckCircle2 className="inline h-3.5 w-3.5 mr-1" />
                {mc.correction_hint}
              </p>
            </div>
          ))}

          {analytics.revision_reminders.length === 0 && analytics.repeated_misconceptions.length === 0 && (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
              No pending revision alerts yet — keep exploring lessons and quizzes!
            </div>
          )}
        </section>
      </div>

      {/* Learning History */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
        <h2 className="flex items-center gap-2 text-base font-bold text-slate-900">
          <History className="h-4 w-4 text-slate-600" />
          Recent Learning Activity
        </h2>
        {analytics.learning_history.length === 0 ? (
          <p className="text-xs text-slate-500">No learning events recorded yet.</p>
        ) : (
          <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {analytics.learning_history.slice(0, 9).map((ev) => (
              <div key={ev.id} className="rounded-xl border border-slate-100 bg-slate-50 px-3 py-2 text-xs">
                <div className="flex items-center gap-1.5 font-bold text-slate-800">
                  <Sparkles className="h-3 w-3 text-indigo-500" />
                  {ev.event_type.replace("_", " ")}
                </div>
                <div className="text-slate-600">
                  {ev.topic} ({ev.subject}) · {ev.language.toUpperCase()}
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
};
