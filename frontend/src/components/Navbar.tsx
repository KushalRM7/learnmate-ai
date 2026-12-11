import React from "react";
import {
  BarChart3,
  BookOpen,
  BrainCircuit,
  FolderOpen,
  GraduationCap,
  Home,
  Settings,
  Sparkles,
} from "lucide-react";
import type { StudentProfile } from "../types";
import { LANGUAGE_META } from "../utils/speech";

export type AppPage =
  | "landing"
  | "onboarding"
  | "dashboard"
  | "workspace"
  | "materials"
  | "assessments"
  | "analytics"
  | "settings";

interface NavbarProps {
  currentPage: AppPage;
  onNavigate: (page: AppPage) => void;
  student: StudentProfile | null;
  isFallbackAi?: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({
  currentPage,
  onNavigate,
  student,
  isFallbackAi,
}) => {
  const navItems: { id: AppPage; label: string; icon: React.ReactNode }[] = [
    { id: "dashboard", label: "Dashboard", icon: <Home className="h-4 w-4" /> },
    { id: "workspace", label: "AI Workspace", icon: <Sparkles className="h-4 w-4" /> },
    { id: "materials", label: "Materials", icon: <FolderOpen className="h-4 w-4" /> },
    { id: "assessments", label: "Quiz & Teach Back", icon: <BrainCircuit className="h-4 w-4" /> },
    { id: "analytics", label: "Analytics & Map", icon: <BarChart3 className="h-4 w-4" /> },
    { id: "settings", label: "Settings", icon: <Settings className="h-4 w-4" /> },
  ];

  return (
    <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <button
          type="button"
          onClick={() => onNavigate(student ? "dashboard" : "landing")}
          className="flex items-center gap-2.5 text-left"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-teal-500 text-white shadow-sm">
            <GraduationCap className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-base font-extrabold tracking-tight text-slate-900">
                LEARNMATE AI
              </span>
              <span className="hidden rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-bold tracking-wide text-teal-700 sm:inline-block">
                LEARN WITHOUT FEAR
              </span>
            </div>
            <p className="hidden text-[11px] text-slate-500 md:block">
              Your language. Your pace. Your understanding.
            </p>
          </div>
        </button>

        {student ? (
          <nav className="flex items-center gap-1 overflow-x-auto">
            {navItems.map((item) => {
              const active = currentPage === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => onNavigate(item.id)}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold whitespace-nowrap transition ${
                    active
                      ? "bg-indigo-600 text-white shadow-sm"
                      : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
                  }`}
                >
                  {item.icon}
                  <span className="hidden lg:inline">{item.label}</span>
                </button>
              );
            })}
          </nav>
        ) : (
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => onNavigate("onboarding")}
              className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-indigo-700"
            >
              <BookOpen className="h-4 w-4" />
              Start Learning
            </button>
          </div>
        )}

        {student && (
          <div className="hidden items-center gap-2 xl:flex">
            {isFallbackAi && (
              <span
                title="Running with offline academic fallback. Add GEMINI_API_KEY in .env for live Gemini AI."
                className="rounded-full border border-amber-200 bg-amber-50 px-2.5 py-1 text-[11px] font-medium text-amber-800"
              >
                Dev Fallback AI
              </span>
            )}
            <div className="rounded-full border border-slate-200 bg-slate-50 px-3 py-1 text-xs font-medium text-slate-700">
              {student.name} · {LANGUAGE_META[student.preferred_language]?.native || "English"}
            </div>
          </div>
        )}
      </div>
    </header>
  );
};
