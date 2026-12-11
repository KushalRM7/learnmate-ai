import React, { useEffect, useState } from "react";
import { api, clearStoredToken, getStoredToken } from "./api";
import { AppPage, Navbar } from "./components/Navbar";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { AssessmentsPage } from "./pages/AssessmentsPage";
import { DashboardPage } from "./pages/DashboardPage";
import { LandingPage } from "./pages/LandingPage";
import { MaterialsPage } from "./pages/MaterialsPage";
import { OnboardingPage } from "./pages/OnboardingPage";
import { SettingsPage } from "./pages/SettingsPage";
import { WorkspacePage } from "./pages/WorkspacePage";
import type {
  ExplanationMode,
  LanguageCode,
  LessonData,
  StudentProfile,
} from "./types";

export function App() {
  const [page, setPage] = useState<AppPage>("landing");
  const [student, setStudent] = useState<StudentProfile | null>(null);
  const [activeLesson, setActiveLesson] = useState<LessonData | null>(null);
  const [assessmentCtx, setAssessmentCtx] = useState<{
    tab: "quiz" | "teach_back" | "language_bridge";
    topic: string;
    subject: string;
    lessonId?: number | null;
  } | null>(null);
  const [isFallbackAi, setIsFallbackAi] = useState<boolean>(false);
  const [backendOffline, setBackendOffline] = useState<boolean>(false);
  const [booting, setBooting] = useState(true);
  const [busyMessage, setBusyMessage] = useState<string | null>(null);

  const checkHealth = async () => {
    try {
      const health = await api.health();
      setIsFallbackAi(health.is_fallback_ai);
      setBackendOffline(false);
    } catch {
      setBackendOffline(true);
    }
  };

  useEffect(() => {
    const init = async () => {
      await checkHealth();

      const token = getStoredToken();
      if (token) {
        try {
          const me = await api.getMe();
          setStudent(me);
          setPage("dashboard");
        } catch {
          clearStoredToken();
        }
      }
      setBooting(false);
    };
    init();
  }, []);

  const launchTopicLesson = async (
    topic: string,
    subject: string,
    mode?: ExplanationMode,
    lang?: LanguageCode,
    materialId?: number,
    chapterId?: string
  ) => {
    if (!student) {
      setPage("onboarding");
      return;
    }
    setBusyMessage(`Preparing "${topic}" lesson & visuals...`);
    try {
      const lesson = await api.generateLesson({
        topic,
        subject,
        language: lang || student.preferred_language,
        explanation_mode: mode || student.explanation_style,
        material_id: materialId,
        chapter_id: chapterId,
      });
      setActiveLesson(lesson);
      setPage("workspace");
    } finally {
      setBusyMessage(null);
    }
  };

  const openExistingLesson = async (lessonId: number) => {
    setBusyMessage("Resuming lesson...");
    try {
      const lesson = await api.getLesson(lessonId);
      setActiveLesson(lesson);
      setPage("workspace");
    } finally {
      setBusyMessage(null);
    }
  };

  if (booting) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50 text-sm text-slate-600">
        Starting LEARNMATE AI...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <Navbar
        currentPage={page}
        onNavigate={(p) => setPage(p)}
        student={student}
        isFallbackAi={isFallbackAi}
      />

      {backendOffline && (
        <div className="border-b border-amber-200 bg-amber-50 px-4 py-2.5 text-center text-xs text-amber-900">
          <strong>Backend server is not reachable on port 8000.</strong> Start both servers with{" "}
          <code className="rounded bg-amber-100 px-1.5 py-0.5 font-mono">.\start_dev.bat</code> (or run{" "}
          <code className="rounded bg-amber-100 px-1.5 py-0.5 font-mono">uvicorn app.main:app --port 8000</code> in{" "}
          <code className="rounded bg-amber-100 px-1.5 py-0.5 font-mono">backend/</code>).{" "}
          <button
            type="button"
            onClick={checkHealth}
            className="ml-2 rounded-md bg-amber-700 px-2 py-0.5 font-semibold text-white hover:bg-amber-800"
          >
            Retry
          </button>
        </div>
      )}

      {busyMessage && (
        <div className="bg-indigo-600 px-4 py-2 text-center text-xs font-semibold text-white">
          {busyMessage}
        </div>
      )}

      <main className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        {page === "landing" && (
          <LandingPage
            onStartLearning={() => setPage(student ? "dashboard" : "onboarding")}
          />
        )}

        {page === "onboarding" && (
          <OnboardingPage
            onComplete={(profile) => {
              setStudent(profile);
              setPage("dashboard");
            }}
          />
        )}

        {page === "dashboard" && student && (
          <DashboardPage
            onNavigate={setPage}
            onStartTopic={(topic, subject, mode, lang) =>
              launchTopicLesson(topic, subject, mode, lang)
            }
            onOpenLesson={openExistingLesson}
          />
        )}

        {page === "workspace" && student && (
          <WorkspacePage
            student={student}
            lesson={activeLesson}
            onLessonUpdated={setActiveLesson}
            onGenerateNewLesson={async (topic, subject, mode, lang) => {
              await launchTopicLesson(topic, subject, mode, lang);
            }}
            onGoToAssessment={(tab, topic, subject, lessonId) => {
              setAssessmentCtx({ tab, topic, subject, lessonId });
              setPage("assessments");
            }}
          />
        )}

        {page === "materials" && student && (
          <MaterialsPage
            onTeachChapter={(materialId, chapterId, topic, subject) =>
              launchTopicLesson(topic, subject, undefined, undefined, materialId, chapterId)
            }
          />
        )}

        {page === "assessments" && student && (
          <AssessmentsPage
            student={student}
            initialContext={assessmentCtx}
            onReteachTopic={(topic, subject) =>
              launchTopicLesson(topic, subject, "real_world")
            }
          />
        )}

        {page === "analytics" && student && (
          <AnalyticsPage
            onStartTopic={(topic, subject, mode) =>
              launchTopicLesson(topic, subject, mode)
            }
          />
        )}

        {page === "settings" && student && (
          <SettingsPage
            student={student}
            onUpdated={setStudent}
            onSwitchStudent={() => {
              setStudent(null);
              setActiveLesson(null);
              setPage("onboarding");
            }}
          />
        )}
      </main>
    </div>
  );
}

export default App;
