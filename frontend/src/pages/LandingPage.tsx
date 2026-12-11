import React from "react";
import {
  ArrowRight,
  BookOpen,
  Brain,
  Compass,
  Eye,
  Languages,
  Mic,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

interface Props {
  onStartLearning: () => void;
}

export const LandingPage: React.FC<Props> = ({ onStartLearning }) => {
  const features = [
    {
      icon: <Languages className="h-5 w-5 text-indigo-600" />,
      title: "Learn in Your Language",
      desc: "Switch seamlessly between Kannada, English, Hindi, and Telugu — even mid-sentence with Kanglish, Hinglish, or Tenglish.",
    },
    {
      icon: <Mic className="h-5 w-5 text-teal-600" />,
      title: "Voice-First & Judgment-Free",
      desc: "Ask doubts aloud, interrupt, or repeat any question 10 times. Zero shame, warm encouragement, every step of the way.",
    },
    {
      icon: <Eye className="h-5 w-5 text-sky-600" />,
      title: "Split-Screen Visual Intelligence",
      desc: "Every lesson pairs step-by-step explanations with live physics simulations, D3 calculus graphs, 3D molecules, and algorithm animations.",
    },
    {
      icon: <BookOpen className="h-5 w-5 text-amber-600" />,
      title: "Your Textbooks & Notes",
      desc: "Upload PDFs, question papers, or notes. LEARNMATE AI extracts chapters and stays honestly grounded in your material.",
    },
    {
      icon: <Brain className="h-5 w-5 text-purple-600" />,
      title: "Teach Me Back & Language Bridge",
      desc: "Explain concepts in your own words, then bridge smoothly from regional understanding to confident academic English.",
    },
    {
      icon: <Compass className="h-5 w-5 text-emerald-600" />,
      title: "Knowledge Map & Revision Coach",
      desc: "Spots prerequisite gaps before you get stuck and schedules spaced-repetition reviews around topics you found tricky.",
    },
  ];

  const tracks = [
    { level: "School", subjects: "Mathematics & Science" },
    { level: "Pre-University (PU)", subjects: "Physics, Chemistry & Mathematics" },
    { level: "Degree & Engineering", subjects: "Computer Science, Mathematics & Core" },
    { level: "Medical & Competitive", subjects: "Conceptual Foundations & Exam Prep" },
  ];

  const languages = [
    { name: "Kannada", native: "ಕನ್ನಡ", status: "Active" },
    { name: "English", native: "English (India)", status: "Active" },
    { name: "Hindi", native: "हिन्दी", status: "Active" },
    { name: "Telugu", native: "తెలుగు", status: "Active" },
    { name: "Tamil / Malayalam / Marathi / Bengali", native: "தமிழ் · മലയാളം · मराठी · বাংলা", status: "Extensible" },
  ];

  return (
    <div className="space-y-16 pb-16">
      {/* Hero */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-indigo-950 to-slate-900 px-6 py-14 text-white shadow-xl sm:px-12 sm:py-20">
        <div className="mx-auto max-w-4xl text-center space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full border border-teal-400/30 bg-teal-500/10 px-4 py-1.5 text-xs font-semibold text-teal-300">
            <Sparkles className="h-4 w-4" />
            Multilingual · Voice-First · Visual AI Companion
          </div>
          <h1 className="text-4xl font-extrabold tracking-tight sm:text-6xl">
            LEARN WITHOUT FEAR.
          </h1>
          <p className="text-lg font-medium text-indigo-200 sm:text-xl">
            &ldquo;Your language. Your pace. Your understanding.&rdquo;
          </p>
          <p className="mx-auto max-w-2xl text-sm leading-relaxed text-slate-300 sm:text-base">
            LEARNMATE AI transforms your textbooks, PDFs, and tough concepts into calm, interactive lessons
            with synchronized animations, regional-language voice teaching, and misconception-aware guidance — built for students across India.
          </p>

          <div className="flex flex-wrap items-center justify-center gap-4 pt-2">
            <button
              type="button"
              onClick={onStartLearning}
              className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-teal-400 to-indigo-500 px-7 py-3.5 text-base font-bold text-slate-950 shadow-lg transition hover:brightness-110"
            >
              Start Learning
              <ArrowRight className="h-5 w-5" />
            </button>
          </div>

          <div className="grid grid-cols-2 gap-3 pt-6 sm:grid-cols-4">
            {tracks.map((t) => (
              <div key={t.level} className="rounded-2xl border border-white/10 bg-white/5 p-3 text-left">
                <div className="text-xs font-bold text-teal-300">{t.level}</div>
                <div className="mt-0.5 text-[11px] text-slate-300">{t.subjects}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="space-y-6">
        <div className="text-center space-y-2">
          <h2 className="text-2xl font-extrabold text-slate-900 sm:text-3xl">
            Designed for Real Understanding — Not Memorization
          </h2>
          <p className="text-sm text-slate-600">
            Every system works together so you never feel lost, rushed, or judged.
          </p>
        </div>

        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {features.map((f) => (
            <div
              key={f.title}
              className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-indigo-200 hover:shadow-md"
            >
              <div className="mb-3 inline-flex rounded-xl bg-slate-50 p-2.5 border border-slate-100">
                {f.icon}
              </div>
              <h3 className="text-base font-bold text-slate-900">{f.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-slate-600">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works + Languages */}
      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
          <h3 className="text-lg font-bold text-slate-900">How LEARNMATE AI Works</h3>
          <ol className="space-y-3 text-sm text-slate-700">
            <li className="flex gap-3">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white">1</span>
              <span><strong>Pick Your Language & Track:</strong> Choose Kannada, English, Hindi, or Telugu and your School, PU, or Engineering focus.</span>
            </li>
            <li className="flex gap-3">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white">2</span>
              <span><strong>Upload Notes or Choose a Topic:</strong> Upload a PDF textbook/chapter or dive straight into Physics, Math, Chemistry, or CS.</span>
            </li>
            <li className="flex gap-3">
              <span className="flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-bold text-white">3</span>
              <span><strong>Learn Visually, Teach Back & Master:</strong> Switch explanation styles, ask voice doubts, complete quizzes, and build your English Language Bridge.</span>
            </li>
          </ol>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-bold text-slate-900">Supported Languages</h3>
            <span className="inline-flex items-center gap-1 text-xs font-semibold text-teal-700">
              <ShieldCheck className="h-4 w-4" /> Accent-Respectful
            </span>
          </div>
          <div className="space-y-2.5">
            {languages.map((l) => (
              <div key={l.name} className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5 text-sm">
                <div>
                  <span className="font-semibold text-slate-900">{l.name}</span>
                  <span className="ml-2 text-xs text-slate-500">{l.native}</span>
                </div>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                    l.status === "Active"
                      ? "bg-emerald-100 text-emerald-800"
                      : "bg-slate-200 text-slate-700"
                  }`}
                >
                  {l.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};
