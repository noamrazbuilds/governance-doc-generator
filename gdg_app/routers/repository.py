import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from gdg_app import schemas
from gdg_app.database import get_db
from gdg_app.models import Document

router = APIRouter(prefix="/api/repository", tags=["repository"])


def _to_response(doc: Document) -> schemas.DocumentResponse:
    return schemas.DocumentResponse(
        id=doc.id,
        document_type=doc.document_type,
        entity_name=doc.entity_name,
        title=doc.title,
        status=doc.status,
        file_name=doc.file_name,
        download_url=f"/api/repository/{doc.id}/download",
        created_at=doc.created_at,
        updated_at=doc.updated_at,
    )


@router.get("/", response_model=schemas.DocumentListResponse)
def list_documents(
    document_type: str | None = None,
    entity_name: str | None = None,
    status: str | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
) -> schemas.DocumentListResponse:
    query = db.query(Document)
    if document_type:
        query = query.filter(Document.document_type == document_type)
    if entity_name:
        query = query.filter(Document.entity_name.ilike(f"%{entity_name}%"))
    if status:
        query = query.filter(Document.status == status)

    total = query.count()
    docs = query.order_by(Document.created_at.desc()).offset(skip).limit(limit).all()
    return schemas.DocumentListResponse(
        documents=[_to_response(d) for d in docs],
        total=total,
    )


@router.get("/{document_id}", response_model=schemas.DocumentResponse)
def get_document(document_id: str, db: Session = Depends(get_db)) -> schemas.DocumentResponse:
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return _to_response(doc)


@router.patch("/{document_id}/status", response_model=schemas.DocumentResponse)
def update_status(
    document_id: str,
    update: schemas.StatusUpdate,
    db: Session = Depends(get_db),
) -> schemas.DocumentResponse:
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    doc.status = update.status
    db.commit()
    db.refresh(doc)
    return _to_response(doc)


@router.delete("/{document_id}")
def delete_document(document_id: str, db: Session = Depends(get_db)) -> dict:
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Remove file from disk if it exists
    if doc.file_path and os.path.isfile(doc.file_path):
        os.remove(doc.file_path)

    db.delete(doc)
    db.commit()
    return {"deleted": True}


@router.get("/{document_id}/download")
def download_document(document_id: str, db: Session = Depends(get_db)) -> FileResponse:
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if not os.path.isfile(doc.file_path):
        raise HTTPException(status_code=404, detail="File not found on disk")
    return FileResponse(
        path=doc.file_path,
        filename=doc.file_name,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )
