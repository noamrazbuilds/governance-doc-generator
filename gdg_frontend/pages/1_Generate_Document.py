"""Generate Document page - create governance documents via dynamic forms."""

from datetime import date

import streamlit as st

from gdg_frontend.app import API_BASE_URL, api_request

st.set_page_config(page_title="Generate Document", page_icon="📝", layout="wide")
st.title("Generate Document")

DOCUMENT_TYPES = {
    "Board Resolution": "board-resolution",
    "Written Consent": "written-consent",
    "Meeting Minutes": "meeting-minutes",
    "Officer Letter": "officer-letter",
    "Stock Option Grant": "stock-option-grant",
    "Annual Compliance Certification": "compliance-certification",
}

doc_type = st.selectbox("Document Type", list(DOCUMENT_TYPES.keys()))


def _parse_lines(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def _render_board_resolution() -> dict | None:
    company_name = st.text_input("Company Name", key="br_company")
    resolution_date = st.date_input("Resolution Date", value=date.today(), key="br_date")
    resolution_text = st.text_area("Resolution Text", key="br_text")
    directors_text = st.text_area(
        "Approving Directors (one per line)", key="br_directors"
    )
    col1, col2, col3 = st.columns(3)
    vote_for = col1.number_input("Votes For", min_value=0, value=0, key="br_for")
    vote_against = col2.number_input("Votes Against", min_value=0, value=0, key="br_against")
    vote_abstain = col3.number_input("Votes Abstain", min_value=0, value=0, key="br_abstain")

    if st.button("Generate Document", key="br_submit"):
        directors = _parse_lines(directors_text)
        if not company_name or not resolution_text or not directors:
            st.error("Please fill in all required fields.")
            return None
        return {
            "company_name": company_name,
            "resolution_date": str(resolution_date),
            "resolution_text": resolution_text,
            "approving_directors": directors,
            "vote_for": vote_for,
            "vote_against": vote_against,
            "vote_abstain": vote_abstain,
        }
    return None


def _render_written_consent() -> dict | None:
    company_name = st.text_input("Company Name", key="wc_company")
    action_description = st.text_area("Action Description", key="wc_action")
    consent_date = st.date_input("Consent Date", value=date.today(), key="wc_date")
    parties_text = st.text_area("Consenting Parties (one per line)", key="wc_parties")
    party_type = st.selectbox("Party Type", ["directors", "shareholders"], key="wc_type")

    if st.button("Generate Document", key="wc_submit"):
        parties = _parse_lines(parties_text)
        if not company_name or not action_description or not parties:
            st.error("Please fill in all required fields.")
            return None
        return {
            "company_name": company_name,
            "action_description": action_description,
            "consent_date": str(consent_date),
            "consenting_parties": parties,
            "party_type": party_type,
        }
    return None


def _render_meeting_minutes() -> dict | None:
    company_name = st.text_input("Company Name", key="mm_company")
    meeting_date = st.date_input("Meeting Date", value=date.today(), key="mm_date")
    meeting_type = st.selectbox(
        "Meeting Type", ["board", "shareholder", "committee"], key="mm_type"
    )
    location = st.text_input("Location", value="Virtual", key="mm_location")
    attendees_text = st.text_area("Attendees (one per line)", key="mm_attendees")
    agenda_text = st.text_area("Agenda Items (one per line)", key="mm_agenda")
    resolutions_text = st.text_area("Resolutions (one per line)", key="mm_resolutions")

    st.subheader("Action Items")
    if "action_items" not in st.session_state:
        st.session_state.action_items = []

    col_add, col_clear = st.columns(2)
    if col_add.button("Add Action Item", key="mm_add_action"):
        st.session_state.action_items.append(
            {"description": "", "assignee": "", "due_date": None}
        )

    if col_clear.button("Clear Action Items", key="mm_clear_actions"):
        st.session_state.action_items = []

    action_items_data = []
    for i, item in enumerate(st.session_state.action_items):
        with st.container():
            st.markdown(f"**Action Item {i + 1}**")
            c1, c2, c3 = st.columns(3)
            desc = c1.text_input("Description", key=f"ai_desc_{i}", value=item["description"])
            assignee = c2.text_input("Assignee", key=f"ai_assignee_{i}", value=item["assignee"])
            due = c3.date_input("Due Date", key=f"ai_due_{i}", value=None)
            action_items_data.append({
                "description": desc,
                "assignee": assignee,
                "due_date": str(due) if due else None,
            })

    if st.button("Generate Document", key="mm_submit"):
        attendees = _parse_lines(attendees_text)
        if not company_name or not attendees:
            st.error("Please fill in all required fields.")
            return None
        valid_actions = [
            a for a in action_items_data if a["description"] and a["assignee"]
        ]
        return {
            "company_name": company_name,
            "meeting_date": str(meeting_date),
            "meeting_type": meeting_type,
            "location": location,
            "attendees": attendees,
            "agenda_items": _parse_lines(agenda_text),
            "resolutions": _parse_lines(resolutions_text),
            "action_items": valid_actions,
        }
    return None


def _render_officer_letter() -> dict | None:
    company_name = st.text_input("Company Name", key="ol_company")
    officer_name = st.text_input("Officer Name", key="ol_officer")
    title = st.text_input("Title", key="ol_title")
    letter_type = st.selectbox("Letter Type", ["appointment", "resignation"], key="ol_type")
    effective_date = st.date_input("Effective Date", value=date.today(), key="ol_date")
    additional_terms = st.text_area("Additional Terms (optional)", key="ol_terms")

    if st.button("Generate Document", key="ol_submit"):
        if not company_name or not officer_name or not title:
            st.error("Please fill in all required fields.")
            return None
        payload = {
            "company_name": company_name,
            "officer_name": officer_name,
            "title": title,
            "letter_type": letter_type,
            "effective_date": str(effective_date),
        }
        if additional_terms:
            payload["additional_terms"] = additional_terms
        return payload
    return None


def _render_stock_option_grant() -> dict | None:
    company_name = st.text_input("Company Name", key="sog_company")
    grantee_name = st.text_input("Grantee Name", key="sog_grantee")
    col1, col2 = st.columns(2)
    number_of_shares = col1.number_input("Number of Shares", min_value=1, value=1000, key="sog_shares")
    exercise_price = col2.number_input("Exercise Price ($)", min_value=0.01, value=1.00, step=0.01, key="sog_price")
    grant_date = st.date_input("Grant Date", value=date.today(), key="sog_date")
    vesting_schedule = st.text_input("Vesting Schedule", value="4-year with 1-year cliff", key="sog_vesting")
    col3, col4 = st.columns(2)
    expiration_years = col3.number_input("Expiration Years", min_value=1, value=10, key="sog_exp")
    plan_name = col4.text_input("Plan Name", value="Stock Option Plan", key="sog_plan")

    if st.button("Generate Document", key="sog_submit"):
        if not company_name or not grantee_name or not vesting_schedule:
            st.error("Please fill in all required fields.")
            return None
        return {
            "company_name": company_name,
            "grantee_name": grantee_name,
            "number_of_shares": number_of_shares,
            "exercise_price": exercise_price,
            "grant_date": str(grant_date),
            "vesting_schedule": vesting_schedule,
            "expiration_years": expiration_years,
            "plan_name": plan_name,
        }
    return None


def _render_compliance_certification() -> dict | None:
    entity_name = st.text_input("Entity Name", key="cc_entity")
    jurisdiction = st.text_input("Jurisdiction", key="cc_jurisdiction")
    col1, col2 = st.columns(2)
    period_start = col1.date_input("Certification Period Start", key="cc_start")
    period_end = col2.date_input("Certification Period End", key="cc_end")
    officer_name = st.text_input("Certifying Officer Name", key="cc_officer")
    officer_title = st.text_input("Certifying Officer Title", key="cc_title")
    items_text = st.text_area("Certification Items (one per line)", key="cc_items")

    if st.button("Generate Document", key="cc_submit"):
        items = _parse_lines(items_text)
        if not entity_name or not jurisdiction or not officer_name or not officer_title or not items:
            st.error("Please fill in all required fields.")
            return None
        return {
            "entity_name": entity_name,
            "jurisdiction": jurisdiction,
            "certification_period_start": str(period_start),
            "certification_period_end": str(period_end),
            "certifying_officer_name": officer_name,
            "certifying_officer_title": officer_title,
            "certification_items": items,
        }
    return None


FORM_RENDERERS = {
    "Board Resolution": _render_board_resolution,
    "Written Consent": _render_written_consent,
    "Meeting Minutes": _render_meeting_minutes,
    "Officer Letter": _render_officer_letter,
    "Stock Option Grant": _render_stock_option_grant,
    "Annual Compliance Certification": _render_compliance_certification,
}

st.markdown("---")

payload = FORM_RENDERERS[doc_type]()

if payload is not None:
    endpoint = f"/api/documents/{DOCUMENT_TYPES[doc_type]}"
    try:
        resp = api_request("POST", endpoint, json=payload)
        result = resp.json()
        st.success(f"Document created: **{result['title']}**")
        download_url = f"{API_BASE_URL}{result['download_url']}"
        st.markdown(f"[Download Document]({download_url})")
    except Exception as exc:
        error_detail = ""
        if hasattr(exc, "response") and exc.response is not None:
            try:
                body = exc.response.json()
                if "detail" in body:
                    detail = body["detail"]
                    if isinstance(detail, list):
                        for err in detail:
                            field = " -> ".join(str(l) for l in err.get("loc", []))
                            error_detail += f"\n- **{field}**: {err.get('msg', '')}"
                    else:
                        error_detail = f"\n{detail}"
            except ValueError:
                error_detail = f"\n{exc.response.text}"
        st.error(f"Failed to generate document.{error_detail}")
