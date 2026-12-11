# LEARNMATE AI

**LEARN WITHOUT FEAR.**  
*"Your language. Your pace. Your understanding."*

LEARNMATE AI is a multilingual, voice-first, visual AI personal learning companion built for students across India (School, Pre-University / PU, Undergraduate, Postgraduate, Engineering, Medical, and Competitive Exams).

---

## Key Features

- **Multilingual Learning & Code-Mixed Support**: Supports **Kannada (`kn`)**, **English (`en`)**, **Hindi (`hi`)**, and **Telugu (`te`)**, including code-mixed queries (Kanglish, Hinglish, Tenglish) and mid-lesson language switching. Designed so Tamil, Malayalam, Marathi, and Bengali can be added via `backend/app/services/language_service.py`.
- **Document Intelligence Engine**: Upload PDF textbooks/notes (`PyMuPDF`), images (`.png`, `.jpg`, `.webp` via Gemini Vision OCR when configured), educational URLs, or direct topic notes. Extracts chapters, equations, key concepts, and tables, and stays grounded in uploaded material while clearly reporting unreadable/scanned files instead of fabricating content.
- **Teaching Intelligence Engine**: Six switchable explanation modes (**Simple**, **Detailed**, **Real-World**, **Technical**, **Exam Prep**, **Mathematical & Derivations**) with unlimited, judgment-free follow-up doubts.
- **Visual Intelligence Engine (Split-Screen)**: Synchronizes lesson sections with interactive simulations and graphs:
  - Physics: Newton's Second Law Simulator (`F = m × a`), Ohm's Law Circuit (`V = I × R`), Wave Motion Visualizer
  - Mathematics: Interactive **D3.js** Calculus Derivative & Tangent Grapher and Algebraic Function Explorer
  - Chemistry: Interactive **Three.js** 3D Molecule (`H₂O`, `CO₂`) & Bohr Atom Viewer
  - Computer Science: Step-by-step Sorting Algorithm Visualizer & Interactive Neural Network Forward Pass
- **Voice-First Interaction**: Browser Web Speech API (`en-IN`, `kn-IN`, `hi-IN`, `te-IN`) with live transcript review/editing before sending, Read Aloud TTS, interrupt capability, and full text fallback.
- **Assessment, Teach Me Back & Language Bridge**:
  - Adaptive quizzes (MCQ, short answer, conceptual, application) with misconception detection and Knowledge Map prerequisite hints.
  - **Teach Me Back**: Evaluates conceptual understanding separately from English grammar/fluency.
  - **Language Bridge**: Helps students translate regional-language understanding into confident academic English.
- **Learning Analytics, Knowledge Map & Personal Revision Coach**: Multi-evidence concept mastery tracking, interactive prerequisite map, and spaced-repetition revision reminders.

---

## Project Structure

```text
learnmate -ai/
├── .env.example                 # Sample backend environment configuration (no real secrets)
├── README.md
├── start_dev.bat                # One-click Windows launcher (no PowerShell script policy issues)
├── start_dev.ps1                # PowerShell launcher (run with -ExecutionPolicy Bypass if restricted)
├── backend/
│   ├── requirements.txt
│   ├── tests/
│   │   └── test_end_to_end.py   # End-to-end FastAPI + SQLite + PyMuPDF test suite
│   └── app/
│       ├── main.py              # FastAPI entrypoint & health check
│       ├── config.py            # Environment settings (pydantic-settings)
│       ├── database.py          # SQLAlchemy engine & session management
│       ├── models.py            # 14 relational entities (Users, StudentProfiles, Documents, Lessons, ...)
│       ├── schemas.py           # Pydantic API contracts
│       ├── routers/             # Domain REST endpoints (students, materials, lessons, assessments, analytics, speech)
│       └── services/            # 10 independent intelligence services + LLM provider abstraction
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── api.ts               # Typed REST client with X-Student-Token isolation
        ├── types.ts
        ├── utils/speech.ts      # Web Speech API STT/TTS abstraction
        ├── components/          # Navbar, VoiceControlBar, VisualIntelligencePanel + D3/Three/SVG sims
        └── pages/               # Landing, Onboarding, Dashboard, Workspace, Materials, Assessments, Analytics, Settings
```

---

## Setup & Installation

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the project root (or `backend/.env`):

```powershell
Copy-Item .env.example .env
```

Optional credentials you can add to `.env`:
- `GEMINI_API_KEY`: Enables live Gemini AI teaching, quiz grading, and Gemini Vision OCR for images/handwritten notes. Without it, LEARNMATE AI runs in **Development Fallback Mode** (clearly labelled in the UI) so all core journeys still function locally.
- `DATABASE_URL`: Defaults to `sqlite:///./learnmate.db`. Set a PostgreSQL connection string (`postgresql+psycopg2://user:password@localhost:5432/learnmate`) for production.
- `BHASHINI_USER_ID` / `BHASHINI_API_KEY`: Optional server-side Indian speech provider config (defaults to browser Web Speech API + text fallback).

### 2. Backend Setup (Python 3.13+)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup (Node.js 20+)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in Chrome or Microsoft Edge (recommended for Web Speech API voice features).

---

## Running Tests

### Backend End-to-End Tests

```powershell
.\backend\.venv\Scripts\pytest.exe backend\tests\test_end_to_end.py -v
```

### Frontend Type-Check & Production Build

```powershell
cd frontend
npm run build
```

---

## Deployment Guide

LEARNMATE AI supports **single-container deployment** (FastAPI serves both `/api/*` and the built React SPA from `frontend/dist`) as well as **split frontend/backend deployment**.

### Option A: One-Click Render Deployment (`render.yaml`)

1. Push this repository to GitHub (`.gitignore` excludes `.env`, `*.db`, `.venv`, and `node_modules`).
2. In Render, choose **New → Blueprint**, connect your repository, and Render will automatically provision the `learnmate-ai` Docker web service + `learnmate-db` PostgreSQL database from [render.yaml](render.yaml).
3. Add your optional `GEMINI_API_KEY` in the Render service environment settings.

### Option B: Docker / Google Cloud Run

```bash
docker build -t learnmate-ai .
docker run -p 8000:8000 -e GEMINI_API_KEY=your_key -e DATABASE_URL=postgresql://... learnmate-ai
```

For Google Cloud Run:

```bash
gcloud run deploy learnmate-ai --source . --port 8000 --allow-unauthenticated
```

### Option C: Split Deployment (Vercel Frontend + FastAPI Backend)

1. Deploy `backend/` on Render, Railway, or Cloud Run with `DATABASE_URL` and `CORS_ORIGINS=https://your-app.vercel.app`.
2. Deploy `frontend/` on Vercel (`npm run build`, output `dist`) and set `VITE_API_BASE_URL=https://your-backend-url.com`.
3. Never expose `GEMINI_API_KEY` or `BHASHINI_API_KEY` in frontend code or `VITE_*` variables.
