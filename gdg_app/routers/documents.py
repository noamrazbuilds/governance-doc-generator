from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from gdg_app import schemas
from gdg_app.database import get_db
from gdg_app.services.document_generator import generate_document

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _to_response(doc) -> schemas.DocumentResponse:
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


@router.post("/board-resolution", response_model=schemas.DocumentResponse)
def create_board_resolution(
    data: schemas.BoardResolutionCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "board_resolution", data)
    return _to_response(doc)


@router.post("/written-consent", response_model=schemas.DocumentResponse)
def create_written_consent(
    data: schemas.WrittenConsentCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "written_consent", data)
    return _to_response(doc)


@router.post("/meeting-minutes", response_model=schemas.DocumentResponse)
def create_meeting_minutes(
    data: schemas.MeetingMinutesCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "meeting_minutes", data)
    return _to_response(doc)


@router.post("/officer-letter", response_model=schemas.DocumentResponse)
def create_officer_letter(
    data: schemas.OfficerLetterCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "officer_letter", data)
    return _to_response(doc)


@router.post("/stock-option-grant", response_model=schemas.DocumentResponse)
def create_stock_option_grant(
    data: schemas.StockOptionGrantCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "stock_option_grant", data)
    return _to_response(doc)


@router.post("/compliance-certification", response_model=schemas.DocumentResponse)
def create_compliance_certification(
    data: schemas.ComplianceCertificationCreate, db: Session = Depends(get_db)
) -> schemas.DocumentResponse:
    doc = generate_document(db, "compliance_certification", data)
    return _to_response(doc)
