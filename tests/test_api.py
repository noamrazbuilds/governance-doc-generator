"""Integration tests for all API endpoints."""

import pytest

from tests.conftest import ENDPOINT_MAP, SAMPLE_DATA_BY_TYPE


# --- Document generation endpoints ---


class TestDocumentGeneration:
    @pytest.mark.parametrize("doc_type", list(SAMPLE_DATA_BY_TYPE.keys()))
    def test_generate_document(self, client, doc_type):
        url = ENDPOINT_MAP[doc_type]
        resp = client.post(url, json=SAMPLE_DATA_BY_TYPE[doc_type])
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert body["document_type"] == doc_type
        assert body["id"]
        assert body["file_name"].endswith(".docx")
        assert body["download_url"].startswith("/api/repository/")

    def test_board_resolution_validation_error(self, client):
        resp = client.post("/api/documents/board-resolution", json={})
        assert resp.status_code == 422

    def test_written_consent_invalid_party_type(self, client):
        data = {**SAMPLE_DATA_BY_TYPE["written_consent"], "party_type": "employees"}
        resp = client.post("/api/documents/written-consent", json=data)
        assert resp.status_code == 422

    def test_stock_option_zero_shares(self, client):
        data = {**SAMPLE_DATA_BY_TYPE["stock_option_grant"], "number_of_shares": 0}
        resp = client.post("/api/documents/stock-option-grant", json=data)
        assert resp.status_code == 422


# --- Repository endpoints ---


class TestRepository:
    def _create_doc(self, client):
        resp = client.post(
            "/api/documents/board-resolution",
            json=SAMPLE_DATA_BY_TYPE["board_resolution"],
        )
        assert resp.status_code == 200
        return resp.json()

    def test_list_documents(self, client):
        self._create_doc(client)
        resp = client.get("/api/repository/")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] >= 1
        assert len(body["documents"]) >= 1

    def test_get_document(self, client):
        doc = self._create_doc(client)
        resp = client.get(f"/api/repository/{doc['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == doc["id"]

    def test_get_document_not_found(self, client):
        resp = client.get("/api/repository/nonexistent-id")
        assert resp.status_code == 404

    def test_update_status(self, client):
        doc = self._create_doc(client)
        resp = client.patch(
            f"/api/repository/{doc['id']}/status",
            json={"status": "approved"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "approved"

    def test_update_status_invalid(self, client):
        doc = self._create_doc(client)
        resp = client.patch(
            f"/api/repository/{doc['id']}/status",
            json={"status": "invalid_status"},
        )
        assert resp.status_code == 422

    def test_delete_document(self, client):
        doc = self._create_doc(client)
        resp = client.delete(f"/api/repository/{doc['id']}")
        assert resp.status_code == 200
        assert resp.json()["deleted"] is True

        # Verify it's gone
        resp = client.get(f"/api/repository/{doc['id']}")
        assert resp.status_code == 404

    def test_delete_document_not_found(self, client):
        resp = client.delete("/api/repository/nonexistent-id")
        assert resp.status_code == 404

    def test_download_document(self, client):
        doc = self._create_doc(client)
        resp = client.get(f"/api/repository/{doc['id']}/download")
        assert resp.status_code == 200
        assert "application/vnd.openxmlformats" in resp.headers["content-type"]

    def test_download_not_found(self, client):
        resp = client.get("/api/repository/nonexistent-id/download")
        assert resp.status_code == 404

    def test_list_filter_by_type(self, client):
        self._create_doc(client)
        resp = client.get("/api/repository/", params={"document_type": "board_resolution"})
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1

    def test_list_filter_by_entity(self, client):
        self._create_doc(client)
        resp = client.get("/api/repository/", params={"entity_name": "Acme"})
        assert resp.status_code == 200
        assert resp.json()["total"] >= 1


# --- Calendar endpoints ---


class TestCalendar:
    def _create_event(self, client, **overrides):
        data = {
            "entity_name": "Acme Corp",
            "event_type": "board_meeting",
            "title": "Q1 Board Meeting",
            "due_date": "2025-06-15",
        }
        data.update(overrides)
        resp = client.post("/api/calendar/", json=data)
        assert resp.status_code == 201
        return resp.json()

    def test_create_event(self, client):
        event = self._create_event(client)
        assert event["entity_name"] == "Acme Corp"
        assert event["event_type"] == "board_meeting"
        assert event["status"] == "pending"

    def test_list_events(self, client):
        self._create_event(client)
        resp = client.get("/api/calendar/")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] >= 1
        assert "upcoming_count" in body
        assert "overdue_count" in body

    def test_upcoming_events(self, client):
        # Create event with a future due date
        from datetime import date, timedelta
        future = (date.today() + timedelta(days=10)).isoformat()
        self._create_event(client, due_date=future)
        resp = client.get("/api/calendar/upcoming", params={"days_ahead": 30})
        assert resp.status_code == 200

    def test_overdue_events(self, client):
        # Create event with a past due date
        self._create_event(client, due_date="2020-01-01")
        resp = client.get("/api/calendar/overdue")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] >= 1

    def test_complete_event(self, client):
        event = self._create_event(client)
        resp = client.patch(f"/api/calendar/{event['id']}/complete")
        assert resp.status_code == 200
        assert resp.json()["status"] == "completed"

    def test_complete_event_not_found(self, client):
        resp = client.patch("/api/calendar/nonexistent-id/complete")
        assert resp.status_code == 404

    def test_delete_event(self, client):
        event = self._create_event(client)
        resp = client.delete(f"/api/calendar/{event['id']}")
        assert resp.status_code == 200
        assert resp.json()["deleted"] is True

    def test_delete_event_not_found(self, client):
        resp = client.delete("/api/calendar/nonexistent-id")
        assert resp.status_code == 404

    def test_create_event_validation_error(self, client):
        resp = client.post("/api/calendar/", json={})
        assert resp.status_code == 422

    def test_create_event_invalid_event_type(self, client):
        resp = client.post("/api/calendar/", json={
            "entity_name": "Acme Corp",
            "event_type": "invalid_type",
            "title": "Test",
            "due_date": "2025-06-15",
        })
        assert resp.status_code == 422

    def test_get_event(self, client):
        event = self._create_event(client)
        resp = client.get(f"/api/calendar/{event['id']}")
        assert resp.status_code == 200
        assert resp.json()["id"] == event["id"]

    def test_update_event(self, client):
        event = self._create_event(client)
        resp = client.patch(
            f"/api/calendar/{event['id']}",
            json={"title": "Updated Title"},
        )
        assert resp.status_code == 200
        assert resp.json()["title"] == "Updated Title"
