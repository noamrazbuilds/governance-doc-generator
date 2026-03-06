"""Tests for the document generation service."""

import pytest

from gdg_app.models import Document
from gdg_app.schemas import (
    BoardResolutionCreate,
    ComplianceCertificationCreate,
    MeetingMinutesCreate,
    OfficerLetterCreate,
    StockOptionGrantCreate,
    WrittenConsentCreate,
)
from gdg_app.services.document_generator import generate_document, sanitize_filename

from tests.conftest import SAMPLE_DATA_BY_TYPE

SCHEMA_MAP = {
    "board_resolution": BoardResolutionCreate,
    "written_consent": WrittenConsentCreate,
    "meeting_minutes": MeetingMinutesCreate,
    "officer_letter": OfficerLetterCreate,
    "stock_option_grant": StockOptionGrantCreate,
    "compliance_certification": ComplianceCertificationCreate,
}


class TestSanitizeFilename:
    def test_basic(self):
        assert sanitize_filename("Acme Corp") == "Acme_Corp"

    def test_special_characters(self):
        assert sanitize_filename("Acme! @Corp#") == "Acme_Corp"

    def test_max_length(self):
        long_name = "A" * 100
        result = sanitize_filename(long_name)
        assert len(result) <= 50

    def test_max_length_custom(self):
        result = sanitize_filename("Hello World", max_length=5)
        assert len(result) <= 5

    def test_whitespace(self):
        assert sanitize_filename("  Acme  Corp  ") == "Acme_Corp"

    def test_trailing_underscores_stripped(self):
        result = sanitize_filename("Acme___", max_length=10)
        assert not result.endswith("_")


class TestGenerateDocument:
    @pytest.mark.parametrize("doc_type", list(SAMPLE_DATA_BY_TYPE.keys()))
    def test_generates_all_types(self, db, doc_type):
        schema_cls = SCHEMA_MAP[doc_type]
        data = schema_cls(**SAMPLE_DATA_BY_TYPE[doc_type])
        doc = generate_document(db, doc_type, data)

        assert isinstance(doc, Document)
        assert doc.id is not None
        assert doc.document_type == doc_type
        assert doc.file_name.endswith(".docx")

        # Verify file was actually created on disk
        from pathlib import Path
        assert Path(doc.file_path).exists()

    def test_db_record_created(self, db):
        data = BoardResolutionCreate(**SAMPLE_DATA_BY_TYPE["board_resolution"])
        doc = generate_document(db, "board_resolution", data)

        fetched = db.get(Document, doc.id)
        assert fetched is not None
        assert fetched.entity_name == "Acme Corp"
        assert fetched.status == "draft"

    def test_entity_name_from_company_name(self, db):
        data = BoardResolutionCreate(**SAMPLE_DATA_BY_TYPE["board_resolution"])
        doc = generate_document(db, "board_resolution", data)
        assert doc.entity_name == "Acme Corp"

    def test_entity_name_from_entity_name_field(self, db):
        data = ComplianceCertificationCreate(**SAMPLE_DATA_BY_TYPE["compliance_certification"])
        doc = generate_document(db, "compliance_certification", data)
        assert doc.entity_name == "Acme Corp"

    def test_title_format(self, db):
        data = BoardResolutionCreate(**SAMPLE_DATA_BY_TYPE["board_resolution"])
        doc = generate_document(db, "board_resolution", data)
        assert doc.title == "Board Resolution - Acme Corp"

    def test_input_data_stored_as_json(self, db):
        import json
        data = BoardResolutionCreate(**SAMPLE_DATA_BY_TYPE["board_resolution"])
        doc = generate_document(db, "board_resolution", data)
        parsed = json.loads(doc.input_data)
        assert parsed["company_name"] == "Acme Corp"
