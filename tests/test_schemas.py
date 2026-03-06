"""Tests for Pydantic schemas — valid and invalid data for all 6 document types."""

import pytest
from pydantic import ValidationError

from gdg_app.schemas import (
    BoardResolutionCreate,
    CalendarEventCreate,
    ComplianceCertificationCreate,
    MeetingMinutesCreate,
    OfficerLetterCreate,
    StockOptionGrantCreate,
    WrittenConsentCreate,
)


# --- BoardResolutionCreate ---


class TestBoardResolutionCreate:
    def test_valid(self, board_resolution_data):
        schema = BoardResolutionCreate(**board_resolution_data)
        assert schema.company_name == "Acme Corp"
        assert schema.vote_for == 2

    def test_empty_company_name(self, board_resolution_data):
        board_resolution_data["company_name"] = ""
        with pytest.raises(ValidationError):
            BoardResolutionCreate(**board_resolution_data)

    def test_missing_resolution_text(self, board_resolution_data):
        del board_resolution_data["resolution_text"]
        with pytest.raises(ValidationError):
            BoardResolutionCreate(**board_resolution_data)

    def test_empty_directors_list(self, board_resolution_data):
        board_resolution_data["approving_directors"] = []
        with pytest.raises(ValidationError):
            BoardResolutionCreate(**board_resolution_data)

    def test_negative_vote(self, board_resolution_data):
        board_resolution_data["vote_for"] = -1
        with pytest.raises(ValidationError):
            BoardResolutionCreate(**board_resolution_data)


# --- WrittenConsentCreate ---


class TestWrittenConsentCreate:
    def test_valid(self, written_consent_data):
        schema = WrittenConsentCreate(**written_consent_data)
        assert schema.party_type == "directors"

    def test_invalid_party_type(self, written_consent_data):
        written_consent_data["party_type"] = "employees"
        with pytest.raises(ValidationError):
            WrittenConsentCreate(**written_consent_data)

    def test_empty_consenting_parties(self, written_consent_data):
        written_consent_data["consenting_parties"] = []
        with pytest.raises(ValidationError):
            WrittenConsentCreate(**written_consent_data)


# --- MeetingMinutesCreate ---


class TestMeetingMinutesCreate:
    def test_valid(self, meeting_minutes_data):
        schema = MeetingMinutesCreate(**meeting_minutes_data)
        assert schema.meeting_type == "board"
        assert len(schema.action_items) == 1

    def test_invalid_meeting_type(self, meeting_minutes_data):
        meeting_minutes_data["meeting_type"] = "townhall"
        with pytest.raises(ValidationError):
            MeetingMinutesCreate(**meeting_minutes_data)

    def test_empty_attendees(self, meeting_minutes_data):
        meeting_minutes_data["attendees"] = []
        with pytest.raises(ValidationError):
            MeetingMinutesCreate(**meeting_minutes_data)

    def test_defaults(self):
        schema = MeetingMinutesCreate(
            company_name="Test Co",
            meeting_date="2025-06-15",
            attendees=["Alice"],
        )
        assert schema.meeting_type == "board"
        assert schema.location == "Virtual"
        assert schema.agenda_items == []
        assert schema.resolutions == []
        assert schema.action_items == []


# --- OfficerLetterCreate ---


class TestOfficerLetterCreate:
    def test_valid(self, officer_letter_data):
        schema = OfficerLetterCreate(**officer_letter_data)
        assert schema.letter_type == "appointment"

    def test_invalid_letter_type(self, officer_letter_data):
        officer_letter_data["letter_type"] = "termination"
        with pytest.raises(ValidationError):
            OfficerLetterCreate(**officer_letter_data)

    def test_optional_additional_terms(self, officer_letter_data):
        schema = OfficerLetterCreate(**officer_letter_data)
        assert schema.additional_terms is None


# --- StockOptionGrantCreate ---


class TestStockOptionGrantCreate:
    def test_valid(self, stock_option_grant_data):
        schema = StockOptionGrantCreate(**stock_option_grant_data)
        assert schema.number_of_shares == 10000

    def test_zero_shares(self, stock_option_grant_data):
        stock_option_grant_data["number_of_shares"] = 0
        with pytest.raises(ValidationError):
            StockOptionGrantCreate(**stock_option_grant_data)

    def test_negative_price(self, stock_option_grant_data):
        stock_option_grant_data["exercise_price"] = -1.0
        with pytest.raises(ValidationError):
            StockOptionGrantCreate(**stock_option_grant_data)

    def test_defaults(self):
        schema = StockOptionGrantCreate(
            company_name="Test Co",
            grantee_name="John",
            number_of_shares=100,
            exercise_price=1.0,
            grant_date="2025-06-15",
        )
        assert schema.vesting_schedule == "4-year with 1-year cliff"
        assert schema.expiration_years == 10
        assert schema.plan_name == "Stock Option Plan"


# --- ComplianceCertificationCreate ---


class TestComplianceCertificationCreate:
    def test_valid(self, compliance_certification_data):
        schema = ComplianceCertificationCreate(**compliance_certification_data)
        assert schema.jurisdiction == "Delaware"

    def test_empty_certification_items(self, compliance_certification_data):
        compliance_certification_data["certification_items"] = []
        with pytest.raises(ValidationError):
            ComplianceCertificationCreate(**compliance_certification_data)

    def test_missing_officer_name(self, compliance_certification_data):
        del compliance_certification_data["certifying_officer_name"]
        with pytest.raises(ValidationError):
            ComplianceCertificationCreate(**compliance_certification_data)


# --- CalendarEventCreate ---


class TestCalendarEventCreate:
    def test_valid(self):
        schema = CalendarEventCreate(
            entity_name="Acme Corp",
            event_type="board_meeting",
            title="Q1 Board Meeting",
            due_date="2025-06-15",
        )
        assert schema.reminder_days == 14
        assert schema.recurrence == "none"

    def test_invalid_event_type(self):
        with pytest.raises(ValidationError):
            CalendarEventCreate(
                entity_name="Acme Corp",
                event_type="invalid_type",
                title="Test",
                due_date="2025-06-15",
            )
