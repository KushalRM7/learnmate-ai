"""End-to-end API & service tests for LEARNMATE AI backend."""

import io
import os
import shutil
import sys
from pathlib import Path

import pymupdf
import pytest
from fastapi.testclient import TestClient

# Ensure backend root is importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Use isolated test SQLite DB
os.environ["DATABASE_URL"] = "sqlite:///./test_learnmate.db"
os.environ["UPLOAD_DIR"] = "./test_uploads"

from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    db_file = Path("test_learnmate.db")
    if db_file.exists():
        db_file.unlink()
    upload_dir = Path("test_uploads")
    if upload_dir.exists():
        shutil.rmtree(upload_dir, ignore_errors=True)


client = TestClient(app)


def _make_sample_pdf_bytes() -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text(
        (50, 60),
        "Chapter 2: Newton's Second Law of Motion\n\n"
        "Force (F): A push or pull acting on a body.\n"
        "Acceleration is directly proportional to net force and inversely proportional to mass.\n"
        "F = m * a\n"
        "Example: If a 4 kg object experiences 20 N force, acceleration a = 5 m/s^2.\n",
    )
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_health_and_speech_capabilities():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["tagline"] == "LEARN WITHOUT FEAR."

    sp = client.get("/api/speech/capabilities")
    assert sp.status_code == 200
    langs = [l["code"] for l in sp.json()["supported_languages"]]
    assert set(["en", "kn", "hi", "te"]).issubset(set(langs))


def test_complete_student_learning_journey():
    # 1. Student onboarding in Kannada
    s1 = client.post(
        "/api/students/onboard",
        json={
            "name": "Aarav",
            "academic_level": "PU",
            "educational_stream": "Physics, Chemistry, Mathematics",
            "subject_interests": ["Physics", "Mathematics"],
            "preferred_language": "kn",
            "explanation_style": "simple",
        },
    )
    assert s1.status_code == 200
    token1 = s1.json()["external_token"]
    h1 = {"X-Student-Token": token1}

    # Onboard second student to verify strict data isolation
    s2 = client.post("/api/students/onboard", json={"name": "Divya", "preferred_language": "en"})
    assert s2.status_code == 200
    h2 = {"X-Student-Token": s2.json()["external_token"]}

    # 2. Upload real PDF
    pdf_bytes = _make_sample_pdf_bytes()
    up = client.post(
        "/api/materials/upload",
        headers=h1,
        files={"file": ("physics_ch2.pdf", io.BytesIO(pdf_bytes), "application/pdf")},
        data={"title": "PU Physics Chapter 2", "subject": "Physics"},
    )
    assert up.status_code == 200
    mat = up.json()
    assert mat["extraction_status"] == "ready"
    assert len(mat["chapters"]) >= 1
    assert any("F = m * a" in eq for eq in mat["equations"])

    # Student 2 cannot access Student 1's material
    assert client.get(f"/api/materials/{mat['id']}", headers=h2).status_code == 404

    # Reject invalid file extension
    bad_up = client.post(
        "/api/materials/upload",
        headers=h1,
        files={"file": ("malware.exe", io.BytesIO(b"MZ123"), "application/octet-stream")},
        data={"subject": "Physics"},
    )
    assert bad_up.status_code == 400

    # 3. Generate grounded lesson in Kannada with visual sync
    les = client.post(
        "/api/lessons/generate",
        headers=h1,
        json={
            "topic": "Newton's Second Law",
            "subject": "Physics",
            "language": "kn",
            "explanation_mode": "simple",
            "material_id": mat["id"],
            "chapter_id": mat["chapters"][0]["id"],
        },
    )
    assert les.status_code == 200
    lesson = les.json()
    assert lesson["language"] == "kn"
    assert lesson["visual"]["visual_key"] == "newton_second_law"
    assert any(sec["source_attribution"] == "uploaded_material" for sec in lesson["sections"])

    # 4. Switch mode to mathematical and ask a mixed-language follow-up doubt
    sw = client.post(
        f"/api/lessons/{lesson['id']}/switch",
        headers=h1,
        json={"explanation_mode": "mathematical", "language": "kn"},
    )
    assert sw.status_code == 200
    assert sw.json()["explanation_mode"] == "mathematical"

    ask = client.post(
        f"/api/lessons/{lesson['id']}/ask",
        headers=h1,
        json={
            "question": "I don't understand why heavier box moves slower in kannada",
            "input_method": "voice",
        },
    )
    assert ask.status_code == 200
    assert ask.json()["detected_language"] == "kn"

    # 5. Adaptive quiz & misconception detection
    qz = client.post(
        "/api/assessments/quiz",
        headers=h1,
        json={
            "lesson_id": lesson["id"],
            "topic": "Newton's Second Law",
            "subject": "Physics",
            "language": "en",
            "num_questions": 3,
        },
    )
    assert qz.status_code == 200
    quiz = qz.json()
    assert len(quiz["questions"]) == 3

    # Submit one right answer and one misconception answer
    q0 = quiz["questions"][0]
    ans0 = client.post(
        f"/api/assessments/{quiz['id']}/answer",
        headers=h1,
        json={"question_id": q0["id"], "student_response": "4 m/s²", "input_method": "text"},
    )
    assert ans0.status_code == 200
    assert ans0.json()["is_correct"] is True

    q1 = quiz["questions"][1]
    ans1 = client.post(
        f"/api/assessments/{quiz['id']}/answer",
        headers=h1,
        json={
            "question_id": q1["id"],
            "student_response": "An object needs force to keep moving at constant velocity",
            "input_method": "voice",
        },
    )
    assert ans1.status_code == 200
    assert ans1.json()["is_correct"] is False
    assert ans1.json()["detected_misconception"] is not None

    # 6. Teach Me Back
    tb = client.post(
        "/api/assessments/teach-back",
        headers=h1,
        json={
            "lesson_id": lesson["id"],
            "topic": "Newton's Second Law",
            "subject": "Physics",
            "language": "en",
            "student_explanation": "Because force push mass so acceleration happen. Like empty trolley move faster than heavy rice bag trolley.",
            "input_method": "voice",
        },
    )
    assert tb.status_code == 200
    tb_data = tb.json()
    assert tb_data["understanding_score"] >= 60.0

    # 7. Language Bridge (Kannada -> Academic English)
    lb_start = client.post(
        "/api/assessments/language-bridge/start",
        headers=h1,
        json={"topic": "Newton's Second Law", "subject": "Physics", "source_language": "kn"},
    )
    assert lb_start.status_code == 200
    assert len(lb_start.json()["key_terms"]) >= 2

    lb_eval = client.post(
        "/api/assessments/language-bridge/evaluate",
        headers=h1,
        json={
            "topic": "Newton's Second Law",
            "subject": "Physics",
            "source_language": "kn",
            "student_english_explanation": "When net force increases, acceleration increases for constant mass because F equals ma.",
        },
    )
    assert lb_eval.status_code == 200
    assert lb_eval.json()["subject_understanding_score"] >= 60.0

    # 8. Dashboard, Analytics, Knowledge Map & Revision Coach persistence
    dash = client.get("/api/analytics/dashboard", headers=h1)
    assert dash.status_code == 200
    d = dash.json()
    assert d["total_topics_studied"] >= 1
    assert d["total_materials"] == 1
    assert len(d["due_revisions"]) >= 1

    an = client.get("/api/analytics/overview", headers=h1)
    assert an.status_code == 200
    assert an.json()["overview"]["teach_backs_completed"] == 1

    km = client.get("/api/analytics/knowledge-map?topic=Differentiation&subject=Mathematics", headers=h1)
    assert km.status_code == 200
    assert km.json()["prerequisite_hint"] is not None


def test_unreadable_image_and_scanned_pdf_honesty():
    from PIL import Image

    s = client.post("/api/students/onboard", json={"name": "Meera", "preferred_language": "hi"})
    h = {"X-Student-Token": s.json()["external_token"]}

    # Upload a blank image (no GEMINI_API_KEY set -> must honestly report unreadable, never fabricate text)
    buf = io.BytesIO()
    Image.new("RGB", (200, 120), color=(255, 255, 255)).save(buf, format="PNG")
    buf.seek(0)
    img_up = client.post(
        "/api/materials/upload",
        headers=h,
        files={"file": ("notes.png", buf, "image/png")},
        data={"subject": "Chemistry"},
    )
    assert img_up.status_code == 200
    assert img_up.json()["extraction_status"] == "unreadable"
    assert "will not invent text" in img_up.json()["extraction_message"]

    # Upload a blank/scanned PDF -> must honestly report unreadable
    doc = pymupdf.open()
    doc.new_page()
    empty_pdf = doc.tobytes()
    doc.close()
    pdf_up = client.post(
        "/api/materials/upload",
        headers=h,
        files={"file": ("scanned.pdf", io.BytesIO(empty_pdf), "application/pdf")},
        data={"subject": "Mathematics"},
    )
    assert pdf_up.status_code == 200
    assert pdf_up.json()["extraction_status"] == "unreadable"
