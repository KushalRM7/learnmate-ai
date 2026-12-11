"""Document Intelligence Engine: validates files, extracts PDF/image/URL text, segments chapters & equations."""

import base64
import re
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import pymupdf
from PIL import Image
import httpx
from bs4 import BeautifulSoup

from app.config import settings


ALLOWED_PDF_EXTENSIONS = {".pdf"}
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
MAX_BYTES = settings.max_upload_size_mb * 1024 * 1024

EQUATION_PATTERN = re.compile(
    r"([A-Za-z][A-Za-z0-9_]{0,6}\s*=\s*[^,\n.;]{1,45}|[fd][yx]/d[xt]\s*=\s*[^,\n.;]{1,40}|[A-Za-z0-9]+²\s*[+\-=]\s*[^,\n.;]{1,30})"
)
HEADING_PATTERN = re.compile(
    r"^(?:chapter\s+\d+[:.\-\s]*.*|unit\s+\d+[:.\-\s]*.*|\d+(?:\.\d+)?\s+[A-Z][A-Za-z0-9\s,\-:()]{3,65}|[A-Z][A-Z\s\-]{4,50})$"
)


def validate_upload_file(filename: str, size_bytes: int) -> Tuple[str, str]:
    """Validate file extension and size; return (source_type, extension) or raise ValueError."""
    if not filename:
        raise ValueError("Missing filename.")
    ext = Path(filename).suffix.lower()
    if size_bytes <= 0:
        raise ValueError("Uploaded file is empty (0 bytes).")
    if size_bytes > MAX_BYTES:
        raise ValueError(f"File exceeds the {settings.max_upload_size_mb} MB upload limit.")

    if ext in ALLOWED_PDF_EXTENSIONS:
        return "pdf", ext
    if ext in ALLOWED_IMAGE_EXTENSIONS:
        return "image", ext
    raise ValueError(
        f"Unsupported file format '{ext}'. Supported formats: PDF (.pdf) and Images (.png, .jpg, .jpeg, .webp)."
    )


def save_upload_bytes(student_id: int, filename: str, content: bytes) -> Path:
    student_dir = settings.upload_path / f"student_{student_id}"
    student_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4().hex[:10]}_{Path(filename).name}"
    dest = student_dir / safe_name
    dest.write_bytes(content)
    return dest


def extract_pdf_content(file_path: Path) -> Dict[str, Any]:
    """Extract readable text, chapters, equations, key concepts, and tables from a PDF using PyMuPDF."""
    doc = pymupdf.open(str(file_path))
    page_count = len(doc)
    pages_text: List[Tuple[int, str]] = []
    tables_summary: List[str] = []

    for idx in range(page_count):
        page = doc[idx]
        text = page.get_text("text") or ""
        pages_text.append((idx + 1, text))
        try:
            tables = page.find_tables()
            if tables and getattr(tables, "tables", None):
                for t_idx, tbl in enumerate(tables.tables[:3], start=1):
                    extracted = tbl.extract()
                    if extracted:
                        header = " | ".join(str(c or "").strip() for c in extracted[0][:5])
                        tables_summary.append(f"Page {idx + 1} Table {t_idx}: {header}")
        except Exception:
            pass

    doc.close()
    raw_text = "\n\n".join(f"--- Page {p} ---\n{t.strip()}" for p, t in pages_text if t.strip()).strip()

    if len(raw_text) < 25:
        return {
            "status": "unreadable",
            "message": (
                "This PDF appears to be scanned or image-only without embedded selectable text. "
                "LEARNMATE AI cannot read the text reliably without OCR. Please upload a text-selectable PDF, "
                "configure Gemini Vision OCR (GEMINI_API_KEY), or paste the topic notes directly."
            ),
            "page_count": page_count,
            "raw_text": "",
            "chapters": [],
            "key_concepts": [],
            "equations": [],
            "tables_summary": [],
        }

    chapters = segment_chapters(pages_text)
    equations = extract_equations(raw_text)
    key_concepts = extract_key_concepts(raw_text, chapters)

    return {
        "status": "ready",
        "message": f"Extracted {page_count} page(s) and {len(chapters)} structured section(s).",
        "page_count": page_count,
        "raw_text": raw_text,
        "chapters": chapters,
        "key_concepts": key_concepts,
        "equations": equations,
        "tables_summary": tables_summary,
    }


def extract_image_content(file_path: Path, mime_type: str = "image/png") -> Dict[str, Any]:
    """Validate image and extract text via Gemini Vision if configured; otherwise return an honest unreadable message."""
    try:
        with Image.open(file_path) as img:
            img.verify()
        with Image.open(file_path) as img:
            width, height = img.size
            fmt = img.format
    except Exception as exc:
        raise ValueError(f"Invalid or corrupted image file: {exc}") from exc

    if width < 40 or height < 40:
        return {
            "status": "unreadable",
            "message": "The uploaded image resolution is too small to read text or diagrams reliably.",
            "page_count": 1,
            "raw_text": "",
            "chapters": [],
            "key_concepts": [],
            "equations": [],
            "tables_summary": [],
        }

    # Try Gemini Vision OCR if GEMINI_API_KEY is configured
    if settings.has_gemini_key:
        try:
            from google import genai  # type: ignore
            from google.genai import types  # type: ignore

            client = genai.Client(api_key=settings.gemini_api_key)
            image_bytes = file_path.read_bytes()
            prompt = (
                "Transcribe all readable educational text, headings, equations, labels in diagrams, and tables from this image. "
                "If parts are illegible or blurry, explicitly say '[illegible]' instead of guessing. "
                "Preserve mathematical equations cleanly."
            )
            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type=mime_type or "image/png"),
                    prompt,
                ],
            )
            extracted = (getattr(response, "text", "") or "").strip()
            if len(extracted) >= 20:
                chapters = segment_chapters([(1, extracted)])
                return {
                    "status": "ready",
                    "message": f"Extracted image ({width}x{height} {fmt}) using Gemini Vision OCR.",
                    "page_count": 1,
                    "raw_text": extracted,
                    "chapters": chapters,
                    "key_concepts": extract_key_concepts(extracted, chapters),
                    "equations": extract_equations(extracted),
                    "tables_summary": [],
                }
        except Exception:
            pass

    return {
        "status": "unreadable",
        "message": (
            f"Image ({width}x{height} {fmt}) saved, but local OCR is not available without a configured OCR engine "
            "or GEMINI_API_KEY. LEARNMATE AI will not invent text it cannot read — please add GEMINI_API_KEY in .env "
            "for image/handwriting OCR, upload a text PDF, or paste your notes directly."
        ),
        "page_count": 1,
        "raw_text": "",
        "chapters": [],
        "key_concepts": [],
        "equations": [],
        "tables_summary": [],
    }


def extract_url_content(url: str) -> Dict[str, Any]:
    """Fetch educational URL text cleanly when network is permitted; otherwise report honest error."""
    if not url.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://")

    try:
        with httpx.Client(timeout=10.0, follow_redirects=True) as client:
            resp = client.get(url, headers={"User-Agent": "LEARNMATE-AI/1.0"})
            resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        title = (soup.title.string or url).strip() if soup.title and soup.title.string else url
        blocks = [el.get_text(" ", strip=True) for el in soup.find_all(["h1", "h2", "h3", "p", "li"])]
        text = "\n".join(b for b in blocks if len(b) > 20)
        if len(text) < 40:
            return {
                "status": "unreadable",
                "title": title,
                "message": "Could not extract enough readable educational text from this URL.",
                "page_count": 1,
                "raw_text": "",
                "chapters": [],
                "key_concepts": [],
                "equations": [],
                "tables_summary": [],
            }
        chapters = segment_chapters([(1, text[:18000])])
        return {
            "status": "ready",
            "title": title[:200],
            "message": f"Extracted educational content from URL ({len(chapters)} section(s)).",
            "page_count": 1,
            "raw_text": text[:18000],
            "chapters": chapters,
            "key_concepts": extract_key_concepts(text, chapters),
            "equations": extract_equations(text),
            "tables_summary": [],
        }
    except Exception as exc:
        return {
            "status": "error",
            "title": url,
            "message": f"Unable to fetch URL ({exc}). Please check your connection or paste the text directly.",
            "page_count": 1,
            "raw_text": "",
            "chapters": [],
            "key_concepts": [],
            "equations": [],
            "tables_summary": [],
        }


def segment_chapters(pages_text: List[Tuple[int, str]]) -> List[Dict[str, Any]]:
    """Split extracted text into clean chapters/sections preserving page numbers and equations."""
    chapters: List[Dict[str, Any]] = []
    current_title = "Section 1: Overview"
    current_lines: List[str] = []
    page_start = pages_text[0][0] if pages_text else 1
    page_end = page_start

    def flush_chapter(idx: int) -> None:
        body = "\n".join(current_lines).strip()
        if not body:
            return
        eqs = extract_equations(body)
        terms = extract_key_concepts(body, [])
        summary = body[:240].replace("\n", " ").strip()
        if len(body) > 240:
            summary += "..."
        chapters.append(
            {
                "id": f"ch_{idx}",
                "title": current_title[:120],
                "page_start": page_start,
                "page_end": page_end,
                "summary": summary,
                "content": body[:6000],
                "key_terms": terms[:8],
                "equations": eqs[:6],
            }
        )

    section_counter = 1
    for page_num, text in pages_text:
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if HEADING_PATTERN.match(line) and len(current_lines) >= 3:
                flush_chapter(section_counter)
                section_counter += 1
                current_title = line
                current_lines = []
                page_start = page_num
                page_end = page_num
            else:
                if not current_lines and HEADING_PATTERN.match(line):
                    current_title = line
                else:
                    current_lines.append(line)
                page_end = page_num

        # Also split very large single-section pages into manageable lessons
        if sum(len(l) for l in current_lines) > 2800:
            flush_chapter(section_counter)
            section_counter += 1
            current_title = f"Section {section_counter} (Page {page_num})"
            current_lines = []
            page_start = page_num

    flush_chapter(section_counter)

    if not chapters and pages_text:
        combined = "\n".join(t for _, t in pages_text).strip()
        if combined:
            chapters.append(
                {
                    "id": "ch_1",
                    "title": "Extracted Study Notes",
                    "page_start": 1,
                    "page_end": len(pages_text),
                    "summary": combined[:240].replace("\n", " "),
                    "content": combined[:6000],
                    "key_terms": extract_key_concepts(combined, []),
                    "equations": extract_equations(combined),
                }
            )
    return chapters


def extract_equations(text: str) -> List[str]:
    matches = EQUATION_PATTERN.findall(text)
    seen = []
    for m in matches:
        clean = m.strip()
        if 3 <= len(clean) <= 50 and clean not in seen:
            seen.append(clean)
        if len(seen) >= 12:
            break
    return seen


def extract_key_concepts(text: str, chapters: List[Dict[str, Any]]) -> List[str]:
    concepts: List[str] = []
    for ch in chapters:
        title = ch.get("title", "").strip()
        if title and not title.lower().startswith("section ") and title not in concepts:
            concepts.append(title)

    # Pick capitalized technical noun phrases or bold-like definition leads
    def_matches = re.findall(r"(?:^|\n)([A-Z][a-zA-Z\s\-]{2,35}):\s+", text)
    for m in def_matches:
        term = m.strip()
        if term not in concepts:
            concepts.append(term)

    # Fallback domain keyword scan
    domain_terms = [
        "Newton's First Law", "Newton's Second Law", "Newton's Third Law", "Acceleration", "Force", "Momentum",
        "Ohm's Law", "Resistance", "Voltage", "Current", "Wave Interference", "Optics",
        "Derivative", "Differentiation", "Limits", "Functions", "Quadratic Equation", "Integration",
        "Covalent Bond", "Ionic Bond", "Atomic Model", "Mole Concept", "Chemical Reaction",
        "Sorting Algorithm", "Binary Search", "Linked List", "Binary Tree", "Neural Network", "Operating System",
    ]
    lowered = text.lower()
    for term in domain_terms:
        if term.lower() in lowered and term not in concepts:
            concepts.append(term)

    return concepts[:12]


def find_chapter_context(chapters: List[Dict[str, Any]], chapter_id: Optional[str], topic: str) -> Tuple[Optional[Dict[str, Any]], str]:
    if chapter_id:
        for ch in chapters:
            if ch.get("id") == chapter_id:
                return ch, ch.get("content", "")
    topic_lower = topic.lower()
    for ch in chapters:
        if topic_lower in ch.get("title", "").lower() or topic_lower in ch.get("content", "").lower():
            return ch, ch.get("content", "")
    if chapters:
        return chapters[0], chapters[0].get("content", "")
    return None, ""
