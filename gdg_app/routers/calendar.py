from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from gdg_app import schemas
from gdg_app.database import get_db
from gdg_app.models import CalendarEvent

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


def _to_response(event: CalendarEvent) -> schemas.CalendarEventResponse:
    today = date.today()
    reminder_start = event.due_date - timedelta(days=event.reminder_days)
    return schemas.CalendarEventResponse(
        id=event.id,
        entity_name=event.entity_name,
        event_type=event.event_type,
        title=event.title,
        description=event.description,
        due_date=event.due_date,
        reminder_days=event.reminder_days,
        recurrence=event.recurrence,
        status=event.status,
        linked_document_id=event.linked_document_id,
        is_upcoming=event.status == "pending" and reminder_start <= today <= event.due_date,
        is_overdue=event.status == "pending" and today > event.due_date,
        created_at=event.created_at,
        updated_at=event.updated_at,
    )


def _build_list_response(events: list[CalendarEvent], total: int) -> schemas.CalendarEventListResponse:
    responses = [_to_response(e) for e in events]
    return schemas.CalendarEventListResponse(
        events=responses,
        total=total,
        upcoming_count=sum(1 for r in responses if r.is_upcoming),
        overdue_count=sum(1 for r in responses if r.is_overdue),
    )


@router.get("/", response_model=schemas.CalendarEventListResponse)
def list_events(
    entity_name: str | None = None,
    event_type: str | None = None,
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
) -> schemas.CalendarEventListResponse:
    query = db.query(CalendarEvent)
    if entity_name:
        query = query.filter(CalendarEvent.entity_name.ilike(f"%{entity_name}%"))
    if event_type:
        query = query.filter(CalendarEvent.event_type == event_type)
    if status:
        query = query.filter(CalendarEvent.status == status)
    if from_date:
        query = query.filter(CalendarEvent.due_date >= from_date)
    if to_date:
        query = query.filter(CalendarEvent.due_date <= to_date)

    total = query.count()
    events = query.order_by(CalendarEvent.due_date.asc()).offset(skip).limit(limit).all()
    return _build_list_response(events, total)


@router.get("/upcoming", response_model=schemas.CalendarEventListResponse)
def upcoming_events(
    days_ahead: int = 30,
    db: Session = Depends(get_db),
) -> schemas.CalendarEventListResponse:
    today = date.today()
    cutoff = today + timedelta(days=days_ahead)
    query = db.query(CalendarEvent).filter(
        CalendarEvent.status == "pending",
        CalendarEvent.due_date >= today,
        CalendarEvent.due_date <= cutoff,
    )
    total = query.count()
    events = query.order_by(CalendarEvent.due_date.asc()).all()
    return _build_list_response(events, total)


@router.get("/overdue", response_model=schemas.CalendarEventListResponse)
def overdue_events(db: Session = Depends(get_db)) -> schemas.CalendarEventListResponse:
    today = date.today()
    query = db.query(CalendarEvent).filter(
        CalendarEvent.status == "pending",
        CalendarEvent.due_date < today,
    )
    total = query.count()
    events = query.order_by(CalendarEvent.due_date.asc()).all()
    return _build_list_response(events, total)


@router.post("/", response_model=schemas.CalendarEventResponse, status_code=201)
def create_event(
    data: schemas.CalendarEventCreate,
    db: Session = Depends(get_db),
) -> schemas.CalendarEventResponse:
    event = CalendarEvent(
        entity_name=data.entity_name,
        event_type=data.event_type,
        title=data.title,
        description=data.description,
        due_date=data.due_date,
        reminder_days=data.reminder_days,
        recurrence=data.recurrence,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return _to_response(event)


@router.get("/{event_id}", response_model=schemas.CalendarEventResponse)
def get_event(event_id: str, db: Session = Depends(get_db)) -> schemas.CalendarEventResponse:
    event = db.get(CalendarEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Calendar event not found")
    return _to_response(event)


@router.patch("/{event_id}", response_model=schemas.CalendarEventResponse)
def update_event(
    event_id: str,
    data: schemas.CalendarEventUpdate,
    db: Session = Depends(get_db),
) -> schemas.CalendarEventResponse:
    event = db.get(CalendarEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Calendar event not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return _to_response(event)


@router.patch("/{event_id}/complete", response_model=schemas.CalendarEventResponse)
def complete_event(
    event_id: str, db: Session = Depends(get_db)
) -> schemas.CalendarEventResponse:
    event = db.get(CalendarEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Calendar event not found")
    event.status = "completed"
    db.commit()
    db.refresh(event)
    return _to_response(event)


@router.delete("/{event_id}")
def delete_event(event_id: str, db: Session = Depends(get_db)) -> dict:
    event = db.get(CalendarEvent, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Calendar event not found")
    db.delete(event)
    db.commit()
    return {"deleted": True}
