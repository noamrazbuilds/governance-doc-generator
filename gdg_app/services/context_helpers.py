"""Transform Pydantic model fields into template-ready context dicts."""

from datetime import date, timedelta

from gdg_app import schemas


def format_date(d: date) -> str:
    return d.strftime("%B %d, %Y")


def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def format_numbered_list(items: list[str]) -> str:
    return "\n".join(f"{i}. {item}" for i, item in enumerate(items, 1))


def format_bulleted_list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items)


def board_resolution_context(data: schemas.BoardResolutionCreate) -> dict:
    return {
        "company_name": data.company_name,
        "resolution_date": format_date(data.resolution_date),
        "resolution_text": data.resolution_text,
        "directors_list": format_numbered_list(data.approving_directors),
        "vote_for": data.vote_for,
        "vote_against": data.vote_against,
        "vote_abstain": data.vote_abstain,
        "total_votes": data.vote_for + data.vote_against + data.vote_abstain,
    }


def written_consent_context(data: schemas.WrittenConsentCreate) -> dict:
    return {
        "company_name": data.company_name,
        "consent_date": format_date(data.consent_date),
        "action_description": data.action_description,
        "party_type": data.party_type,
        "party_type_title": data.party_type.upper(),
        "consenting_parties_list": format_numbered_list(data.consenting_parties),
        "party_count": len(data.consenting_parties),
    }


def meeting_minutes_context(data: schemas.MeetingMinutesCreate) -> dict:
    if data.action_items:
        action_lines = []
        for i, item in enumerate(data.action_items, 1):
            due = format_date(item.due_date) if item.due_date else "TBD"
            action_lines.append(f"{i}. {item.description} (Assignee: {item.assignee}, Due: {due})")
        action_items_text = "\n".join(action_lines)
    else:
        action_items_text = "No action items recorded."
    return {
        "company_name": data.company_name,
        "meeting_date": format_date(data.meeting_date),
        "meeting_type": data.meeting_type,
        "meeting_type_title": data.meeting_type.upper(),
        "location": data.location,
        "attendees_list": format_bulleted_list(data.attendees),
        "agenda_items_list": format_numbered_list(data.agenda_items) if data.agenda_items else "No agenda items recorded.",
        "resolutions_list": format_numbered_list(data.resolutions) if data.resolutions else "No resolutions recorded.",
        "action_items_text": action_items_text,
    }


def officer_letter_context(data: schemas.OfficerLetterCreate) -> dict:
    return {
        "company_name": data.company_name,
        "officer_name": data.officer_name,
        "title": data.title,
        "letter_type": data.letter_type,
        "letter_type_title": data.letter_type.upper(),
        "effective_date": format_date(data.effective_date),
        "additional_terms_section": data.additional_terms or "",
    }


def stock_option_grant_context(data: schemas.StockOptionGrantCreate) -> dict:
    expiration_date = data.grant_date + timedelta(days=365 * data.expiration_years)
    return {
        "company_name": data.company_name,
        "grantee_name": data.grantee_name,
        "number_of_shares": f"{data.number_of_shares:,}",
        "exercise_price_formatted": format_currency(data.exercise_price),
        "grant_date": format_date(data.grant_date),
        "vesting_schedule": data.vesting_schedule,
        "expiration_date": format_date(expiration_date),
        "plan_name": data.plan_name,
    }


def compliance_certification_context(data: schemas.ComplianceCertificationCreate) -> dict:
    return {
        "entity_name": data.entity_name,
        "jurisdiction": data.jurisdiction,
        "period_start": format_date(data.certification_period_start),
        "period_end": format_date(data.certification_period_end),
        "officer_name": data.certifying_officer_name,
        "officer_title": data.certifying_officer_title,
        "certification_items_list": format_numbered_list(data.certification_items),
        "certification_date": format_date(date.today()),
    }


CONTEXT_BUILDERS = {
    "board_resolution": board_resolution_context,
    "written_consent": written_consent_context,
    "meeting_minutes": meeting_minutes_context,
    "officer_letter": officer_letter_context,
    "stock_option_grant": stock_option_grant_context,
    "compliance_certification": compliance_certification_context,
}
