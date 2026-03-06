import shutil
import tempfile
from collections.abc import Generator
from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from gdg_app.config import settings
from gdg_app.database import Base, get_db
import gdg_app.models  # noqa: F401 — ensure models are registered with Base
from gdg_app.main import app
from gdg_app.services.template_creator import create_all_templates

# --- In-memory SQLite engine & session ---
# Use StaticPool so all connections share the same in-memory database.

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(bind=engine)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- Temp directories ---


@pytest.fixture(autouse=True)
def _temp_dirs(tmp_path: Path):
    """Override settings to use temp directories for generated docs and templates."""
    orig_generated = settings.GENERATED_DOCS_DIR
    orig_templates = settings.TEMPLATES_DIR

    generated_dir = tmp_path / "generated"
    templates_dir = tmp_path / "templates"
    generated_dir.mkdir()
    templates_dir.mkdir()

    settings.GENERATED_DOCS_DIR = generated_dir
    settings.TEMPLATES_DIR = templates_dir

    # Create templates in temp dir
    create_all_templates(templates_dir)

    yield

    settings.GENERATED_DOCS_DIR = orig_generated
    settings.TEMPLATES_DIR = orig_templates


@pytest.fixture(autouse=True)
def _setup_db():
    """Create tables before each test and drop after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client() -> TestClient:
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# --- Sample data fixtures for all 6 document types ---

DOC_TYPES = [
    "board_resolution",
    "written_consent",
    "meeting_minutes",
    "officer_letter",
    "stock_option_grant",
    "compliance_certification",
]


@pytest.fixture()
def board_resolution_data() -> dict:
    return {
        "company_name": "Acme Corp",
        "resolution_date": "2025-06-15",
        "resolution_text": "Approve the annual budget for fiscal year 2026.",
        "approving_directors": ["Alice Smith", "Bob Jones"],
        "vote_for": 2,
        "vote_against": 0,
        "vote_abstain": 0,
    }


@pytest.fixture()
def written_consent_data() -> dict:
    return {
        "company_name": "Acme Corp",
        "action_description": "Appoint Jane Doe as CFO.",
        "consent_date": "2025-06-15",
        "consenting_parties": ["Alice Smith", "Bob Jones"],
        "party_type": "directors",
    }


@pytest.fixture()
def meeting_minutes_data() -> dict:
    return {
        "company_name": "Acme Corp",
        "meeting_date": "2025-06-15",
        "meeting_type": "board",
        "location": "Virtual",
        "attendees": ["Alice Smith", "Bob Jones"],
        "agenda_items": ["Budget review"],
        "resolutions": ["Approve Q3 budget"],
        "action_items": [
            {"description": "Finalize report", "assignee": "Alice Smith", "due_date": "2025-07-01"}
        ],
    }


@pytest.fixture()
def officer_letter_data() -> dict:
    return {
        "company_name": "Acme Corp",
        "officer_name": "Jane Doe",
        "title": "Chief Financial Officer",
        "letter_type": "appointment",
        "effective_date": "2025-07-01",
    }


@pytest.fixture()
def stock_option_grant_data() -> dict:
    return {
        "company_name": "Acme Corp",
        "grantee_name": "John Developer",
        "number_of_shares": 10000,
        "exercise_price": 1.50,
        "grant_date": "2025-06-15",
        "vesting_schedule": "4-year with 1-year cliff",
        "expiration_years": 10,
        "plan_name": "2025 Stock Option Plan",
    }


@pytest.fixture()
def compliance_certification_data() -> dict:
    return {
        "entity_name": "Acme Corp",
        "jurisdiction": "Delaware",
        "certification_period_start": "2025-01-01",
        "certification_period_end": "2025-12-31",
        "certifying_officer_name": "Jane Doe",
        "certifying_officer_title": "General Counsel",
        "certification_items": ["Annual report filed", "Franchise tax paid"],
    }


SAMPLE_DATA_BY_TYPE = {
    "board_resolution": {
        "company_name": "Acme Corp",
        "resolution_date": "2025-06-15",
        "resolution_text": "Approve the annual budget.",
        "approving_directors": ["Alice Smith", "Bob Jones"],
        "vote_for": 2,
        "vote_against": 0,
        "vote_abstain": 0,
    },
    "written_consent": {
        "company_name": "Acme Corp",
        "action_description": "Appoint Jane Doe as CFO.",
        "consent_date": "2025-06-15",
        "consenting_parties": ["Alice Smith", "Bob Jones"],
        "party_type": "directors",
    },
    "meeting_minutes": {
        "company_name": "Acme Corp",
        "meeting_date": "2025-06-15",
        "meeting_type": "board",
        "location": "Virtual",
        "attendees": ["Alice Smith"],
        "agenda_items": [],
        "resolutions": [],
        "action_items": [],
    },
    "officer_letter": {
        "company_name": "Acme Corp",
        "officer_name": "Jane Doe",
        "title": "CFO",
        "letter_type": "appointment",
        "effective_date": "2025-07-01",
    },
    "stock_option_grant": {
        "company_name": "Acme Corp",
        "grantee_name": "John Dev",
        "number_of_shares": 10000,
        "exercise_price": 1.50,
        "grant_date": "2025-06-15",
    },
    "compliance_certification": {
        "entity_name": "Acme Corp",
        "jurisdiction": "Delaware",
        "certification_period_start": "2025-01-01",
        "certification_period_end": "2025-12-31",
        "certifying_officer_name": "Jane Doe",
        "certifying_officer_title": "General Counsel",
        "certification_items": ["Annual report filed"],
    },
}

# Endpoint mapping: doc type -> hyphenated path
ENDPOINT_MAP = {
    "board_resolution": "/api/documents/board-resolution",
    "written_consent": "/api/documents/written-consent",
    "meeting_minutes": "/api/documents/meeting-minutes",
    "officer_letter": "/api/documents/officer-letter",
    "stock_option_grant": "/api/documents/stock-option-grant",
    "compliance_certification": "/api/documents/compliance-certification",
}
