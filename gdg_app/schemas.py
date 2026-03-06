from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


# --- Nested models ---


class ActionItem(BaseModel):
    description: str = Field(min_length=1)
    assignee: str = Field(min_length=1)
    due_date: date | None = None


# --- Document creation schemas (one per type) ---


class BoardResolutionCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    resolution_date: date
    resolution_text: str = Field(min_length=1)
    approving_directors: list[str] = Field(min_length=1)
    vote_for: int = Field(ge=0)
    vote_against: int = Field(ge=0, default=0)
    vote_abstain: int = Field(ge=0, default=0)


class WrittenConsentCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    action_description: str = Field(min_length=1)
    consent_date: date
    consenting_parties: list[str] = Field(min_length=1)
    party_type: Literal["directors", "shareholders"]


class MeetingMinutesCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    meeting_date: date
    meeting_type: Literal["board", "shareholder", "committee"] = "board"
    location: str = "Virtual"
    attendees: list[str] = Field(min_length=1)
    agenda_items: list[str] = Field(default_factory=list)
    resolutions: list[str] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)


class OfficerLetterCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    officer_name: str = Field(min_length=1, max_length=255)
    title: str = Field(min_length=1, max_length=255)
    letter_type: Literal["appointment", "resignation"]
    effective_date: date
    additional_terms: str | None = None


class StockOptionGrantCreate(BaseModel):
    company_name: str = Field(min_length=1, max_length=255)
    grantee_name: str = Field(min_length=1, max_length=255)
    number_of_shares: int = Field(gt=0)
    exercise_price: float = Field(gt=0)
    grant_date: date
    vesting_schedule: str = Field(min_length=1, default="4-year with 1-year cliff")
    expiration_years: int = Field(gt=0, default=10)
    plan_name: str = Field(min_length=1, default="Stock Option Plan")


class ComplianceCertificationCreate(BaseModel):
    entity_name: str = Field(min_length=1, max_length=255)
    jurisdiction: str = Field(min_length=1, max_length=255)
    certification_period_start: date
    certification_period_end: date
    certifying_officer_name: str = Field(min_length=1, max_length=255)
    certifying_officer_title: str = Field(min_length=1, max_length=255)
    certification_items: list[str] = Field(min_length=1)


# --- Response schemas ---


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_type: str
    entity_name: str
    title: str
    status: str
    file_name: str
    download_url: str
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int


class StatusUpdate(BaseModel):
    status: Literal["draft", "approved", "executed"]


# --- Calendar schemas ---


class CalendarEventCreate(BaseModel):
    entity_name: str = Field(min_length=1, max_length=255)
    event_type: Literal[
        "board_meeting", "annual_meeting", "filing_deadline", "certification_due", "custom"
    ]
    title: str = Field(min_length=1, max_length=500)
    description: str | None = None
    due_date: date
    reminder_days: int = Field(ge=0, default=14)
    recurrence: Literal["none", "monthly", "quarterly", "annually"] = "none"


class CalendarEventUpdate(BaseModel):
    entity_name: str | None = Field(None, min_length=1, max_length=255)
    event_type: Literal[
        "board_meeting", "annual_meeting", "filing_deadline", "certification_due", "custom"
    ] | None = None
    title: str | None = Field(None, min_length=1, max_length=500)
    description: str | None = None
    due_date: date | None = None
    reminder_days: int | None = Field(None, ge=0)
    recurrence: Literal["none", "monthly", "quarterly", "annually"] | None = None


class CalendarEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    entity_name: str
    event_type: str
    title: str
    description: str | None
    due_date: date
    reminder_days: int
    recurrence: str
    status: str
    linked_document_id: str | None
    is_upcoming: bool
    is_overdue: bool
    created_at: datetime
    updated_at: datetime


class CalendarEventListResponse(BaseModel):
    events: list[CalendarEventResponse]
    total: int
    upcoming_count: int
    overdue_count: int
