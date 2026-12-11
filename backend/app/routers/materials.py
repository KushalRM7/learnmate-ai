"""Material Library & Document Intelligence endpoints."""

from typing import List
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Document, StudentProfile, UploadedMaterial
from app.routers.deps import get_current_student
from app.schemas import MaterialResponse, MaterialTopicRequest, MaterialUrlRequest
from app.services.document_service import (
    extract_equations,
    extract_image_content,
    extract_key_concepts,
    extract_pdf_content,
    extract_url_content,
    save_upload_bytes,
    segment_chapters,
    validate_upload_file,
)
from app.services.learning_analytics_service import record_learning_event

router = APIRouter(prefix="/api/materials", tags=["materials"])


def _serialize_material(mat: UploadedMaterial) -> MaterialResponse:
    doc = mat.documents[0] if mat.documents else None
    return MaterialResponse(
        id=mat.id,
        student_id=mat.student_id,
        title=mat.title,
        source_type=mat.source_type,
        original_filename=mat.original_filename,
        mime_type=mat.mime_type,
        file_size_bytes=mat.file_size_bytes,
        source_url=mat.source_url,
        subject=mat.subject,
        extraction_status=mat.extraction_status,
        extraction_message=mat.extraction_message,
        page_count=doc.page_count if doc else 1,
        chapters=doc.chapters if doc else [],
        key_concepts=doc.key_concepts if doc else [],
        equations=doc.equations if doc else [],
        tables_summary=doc.tables_summary if doc else [],
        created_at=mat.created_at,
    )


@router.get("", response_model=List[MaterialResponse])
def list_materials(
    subject: str | None = None,
    q: str | None = None,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    query = db.query(UploadedMaterial).filter(UploadedMaterial.student_id == student.id)
    if subject and subject.lower() != "all":
        query = query.filter(UploadedMaterial.subject == subject)
    items = query.order_by(UploadedMaterial.created_at.desc()).all()
    if q:
        ql = q.lower()
        items = [
            m
            for m in items
            if ql in m.title.lower()
            or ql in m.subject.lower()
            or (m.documents and ql in (m.documents[0].raw_text or "").lower())
        ]
    return [_serialize_material(m) for m in items]


@router.post("/upload", response_model=MaterialResponse)
async def upload_study_material(
    file: UploadFile = File(...),
    title: str = Form(""),
    subject: str = Form("General"),
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    raw_bytes = await file.read()
    try:
        source_type, _ = validate_upload_file(file.filename or "", len(raw_bytes))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    saved_path = save_upload_bytes(student.id, file.filename or "material", raw_bytes)
    try:
        if source_type == "pdf":
            extracted = extract_pdf_content(saved_path)
        else:
            extracted = extract_image_content(saved_path, file.content_type or "image/png")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        extracted = {
            "status": "error",
            "message": f"Failed to parse uploaded file cleanly ({exc}). Please try another PDF or paste text notes.",
            "page_count": 1,
            "raw_text": "",
            "chapters": [],
            "key_concepts": [],
            "equations": [],
            "tables_summary": [],
        }

    material_title = title.strip() or (file.filename or "Uploaded Study Material")
    mat = UploadedMaterial(
        student_id=student.id,
        title=material_title,
        source_type=source_type,
        original_filename=file.filename,
        mime_type=file.content_type,
        file_size_bytes=len(raw_bytes),
        storage_path=str(saved_path),
        subject=subject or "General",
        extraction_status=extracted["status"],
        extraction_message=extracted["message"],
    )
    db.add(mat)
    db.flush()

    doc = Document(
        material_id=mat.id,
        page_count=extracted["page_count"],
        raw_text=extracted["raw_text"],
        chapters=extracted["chapters"],
        key_concepts=extracted["key_concepts"],
        equations=extracted["equations"],
        tables_summary=extracted["tables_summary"],
    )
    db.add(doc)
    db.commit()
    db.refresh(mat)

    record_learning_event(
        db,
        student.id,
        "material_uploaded",
        mat.subject,
        mat.title,
        student.preferred_language,
        {"source_type": source_type, "status": mat.extraction_status},
    )
    return _serialize_material(mat)


@router.post("/url", response_model=MaterialResponse)
def add_url_material(
    payload: MaterialUrlRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    try:
        extracted = extract_url_content(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    mat = UploadedMaterial(
        student_id=student.id,
        title=(payload.title or extracted.get("title") or payload.url)[:250],
        source_type="url",
        source_url=payload.url,
        subject=payload.subject,
        extraction_status=extracted["status"],
        extraction_message=extracted["message"],
    )
    db.add(mat)
    db.flush()
    db.add(
        Document(
            material_id=mat.id,
            page_count=extracted["page_count"],
            raw_text=extracted["raw_text"],
            chapters=extracted["chapters"],
            key_concepts=extracted["key_concepts"],
            equations=extracted["equations"],
            tables_summary=extracted["tables_summary"],
        )
    )
    db.commit()
    db.refresh(mat)
    return _serialize_material(mat)


@router.post("/topic", response_model=MaterialResponse)
def add_topic_notes_material(
    payload: MaterialTopicRequest,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    text = payload.notes.strip() or f"{payload.topic} ({payload.subject}) study topic."
    chapters = segment_chapters([(1, text)])
    mat = UploadedMaterial(
        student_id=student.id,
        title=payload.title.strip() or payload.topic,
        source_type="topic",
        subject=payload.subject,
        extraction_status="ready",
        extraction_message="Structured topic notes saved to your Material Library.",
    )
    db.add(mat)
    db.flush()
    db.add(
        Document(
            material_id=mat.id,
            page_count=1,
            raw_text=text,
            chapters=chapters,
            key_concepts=extract_key_concepts(text, chapters) or [payload.topic],
            equations=extract_equations(text),
            tables_summary=[],
        )
    )
    db.commit()
    db.refresh(mat)
    return _serialize_material(mat)


@router.get("/{material_id}", response_model=MaterialResponse)
def get_material(
    material_id: int,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    mat = (
        db.query(UploadedMaterial)
        .filter(UploadedMaterial.id == material_id, UploadedMaterial.student_id == student.id)
        .first()
    )
    if not mat:
        raise HTTPException(status_code=404, detail="Study material not found.")
    return _serialize_material(mat)


@router.delete("/{material_id}")
def delete_material(
    material_id: int,
    student: StudentProfile = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    mat = (
        db.query(UploadedMaterial)
        .filter(UploadedMaterial.id == material_id, UploadedMaterial.student_id == student.id)
        .first()
    )
    if not mat:
        raise HTTPException(status_code=404, detail="Study material not found.")
    db.delete(mat)
    db.commit()
    return {"deleted": True, "id": material_id}
