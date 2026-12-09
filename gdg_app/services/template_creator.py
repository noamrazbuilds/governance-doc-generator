"""Programmatically create .docx templates with Jinja2 placeholders.

Creates templates using python-docx to avoid Word's XML run-splitting issue.
Each placeholder is inserted as a single run so docxtpl can find it reliably.

Usage:
    python -m gdg_app.services.template_creator
"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from docform import DocxTemplate

from gdg_app.config import settings


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def _add_paragraph(doc: Document, text: str, bold: bool = False) -> None:
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(11)


def _add_centered(doc: Document, text: str, bold: bool = True, size: int = 14) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = bold
    run.font.size = Pt(size)


def create_board_resolution(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "BOARD RESOLUTION")
    _add_centered(doc, "{{ company_name }}", size=12)
    doc.add_paragraph()
    _add_paragraph(doc, "Date: {{ resolution_date }}")
    doc.add_paragraph()
    _add_paragraph(doc, "RESOLVED, that the Board of Directors of {{ company_name }} hereby adopts the following resolution:")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ resolution_text }}")
    doc.add_paragraph()
    _add_paragraph(doc, "Approving Directors:", bold=True)
    _add_paragraph(doc, "{{ directors_list }}")
    doc.add_paragraph()
    _add_paragraph(doc, "Vote Results:", bold=True)
    _add_paragraph(doc, "For: {{ vote_for }}    Against: {{ vote_against }}    Abstain: {{ vote_abstain }}    Total: {{ total_votes }}")
    doc.add_paragraph()
    _add_paragraph(doc, "The resolution is hereby ADOPTED by a vote of {{ vote_for }} to {{ vote_against }}.")

    path = output_dir / "board_resolution.docx"
    doc.save(str(path))
    return path


def create_written_consent(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "WRITTEN CONSENT OF {{ party_type_title }}")
    _add_centered(doc, "{{ company_name }}", size=12)
    doc.add_paragraph()
    _add_paragraph(doc, "Date: {{ consent_date }}")
    doc.add_paragraph()
    _add_paragraph(doc, "The undersigned, being all of the {{ party_type }} of {{ company_name }}, hereby consent to the following action without a meeting, pursuant to the applicable provisions of the company's governing documents:")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ action_description }}")
    doc.add_paragraph()
    _add_paragraph(doc, "Consenting Parties ({{ party_count }}):", bold=True)
    _add_paragraph(doc, "{{ consenting_parties_list }}")
    doc.add_paragraph()
    _add_paragraph(doc, "This consent is effective as of the date first written above.")

    path = output_dir / "written_consent.docx"
    doc.save(str(path))
    return path


def create_meeting_minutes(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "MINUTES OF {{ meeting_type_title }} MEETING")
    _add_centered(doc, "{{ company_name }}", size=12)
    doc.add_paragraph()
    _add_paragraph(doc, "Date: {{ meeting_date }}")
    _add_paragraph(doc, "Location: {{ location }}")
    doc.add_paragraph()
    _add_paragraph(doc, "Attendees:", bold=True)
    _add_paragraph(doc, "{{ attendees_list }}")
    doc.add_paragraph()

    _add_heading(doc, "Agenda", level=2)
    _add_paragraph(doc, "{{ agenda_items_list }}")

    _add_heading(doc, "Resolutions", level=2)
    _add_paragraph(doc, "{{ resolutions_list }}")

    _add_heading(doc, "Action Items", level=2)
    _add_paragraph(doc, "{{ action_items_text }}")

    doc.add_paragraph()
    _add_paragraph(doc, "The meeting was adjourned.")

    path = output_dir / "meeting_minutes.docx"
    doc.save(str(path))
    return path


def create_officer_letter(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "NOTICE OF {{ letter_type_title }}")
    _add_centered(doc, "{{ company_name }}", size=12)
    doc.add_paragraph()
    _add_paragraph(doc, "Date: {{ effective_date }}")
    doc.add_paragraph()
    _add_paragraph(doc, "To the Board of Directors of {{ company_name }}:")
    doc.add_paragraph()
    _add_paragraph(doc, "This letter serves as formal notice of the {{ letter_type }} of {{ officer_name }} as {{ title }} of {{ company_name }}, effective {{ effective_date }}.")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ additional_terms_section }}")
    doc.add_paragraph()
    _add_paragraph(doc, "Respectfully,")
    doc.add_paragraph()
    _add_paragraph(doc, "____________________________")
    _add_paragraph(doc, "{{ officer_name }}")

    path = output_dir / "officer_letter.docx"
    doc.save(str(path))
    return path


def create_stock_option_grant(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "STOCK OPTION GRANT NOTICE")
    _add_centered(doc, "{{ company_name }}", size=12)
    _add_centered(doc, "{{ plan_name }}", size=11, bold=False)
    doc.add_paragraph()

    _add_paragraph(doc, "Grant Date: {{ grant_date }}")
    _add_paragraph(doc, "Grantee: {{ grantee_name }}")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ company_name }} (the \"Company\") hereby grants to {{ grantee_name }} (the \"Optionee\") an option to purchase shares of the Company's common stock under the {{ plan_name }}, subject to the following terms:")
    doc.add_paragraph()
    _add_paragraph(doc, "Number of Shares: {{ number_of_shares }}", bold=True)
    _add_paragraph(doc, "Exercise Price per Share: {{ exercise_price_formatted }}", bold=True)
    _add_paragraph(doc, "Vesting Schedule: {{ vesting_schedule }}", bold=True)
    _add_paragraph(doc, "Expiration Date: {{ expiration_date }}", bold=True)
    doc.add_paragraph()
    _add_paragraph(doc, "This option is subject to all terms and conditions of the {{ plan_name }} and the Stock Option Agreement between the Company and the Optionee.")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ company_name }}")
    _add_paragraph(doc, "____________________________")
    _add_paragraph(doc, "Authorized Signature")

    path = output_dir / "stock_option_grant.docx"
    doc.save(str(path))
    return path


def create_compliance_certification(output_dir: Path) -> Path:
    doc = Document()
    _add_centered(doc, "ANNUAL COMPLIANCE CERTIFICATION")
    _add_centered(doc, "{{ entity_name }}", size=12)
    doc.add_paragraph()
    _add_paragraph(doc, "Jurisdiction: {{ jurisdiction }}")
    _add_paragraph(doc, "Certification Period: {{ period_start }} to {{ period_end }}")
    _add_paragraph(doc, "Certification Date: {{ certification_date }}")
    doc.add_paragraph()
    _add_paragraph(doc, "I, {{ officer_name }}, {{ officer_title }} of {{ entity_name }}, hereby certify that, to the best of my knowledge and belief, the following compliance requirements have been satisfied for the certification period stated above:")
    doc.add_paragraph()
    _add_paragraph(doc, "{{ certification_items_list }}")
    doc.add_paragraph()
    _add_paragraph(doc, "I certify that the information provided herein is true and correct.")
    doc.add_paragraph()
    _add_paragraph(doc, "____________________________")
    _add_paragraph(doc, "{{ officer_name }}")
    _add_paragraph(doc, "{{ officer_title }}")
    _add_paragraph(doc, "{{ entity_name }}")

    path = output_dir / "compliance_certification.docx"
    doc.save(str(path))
    return path


TEMPLATE_CREATORS = {
    "board_resolution": create_board_resolution,
    "written_consent": create_written_consent,
    "meeting_minutes": create_meeting_minutes,
    "officer_letter": create_officer_letter,
    "stock_option_grant": create_stock_option_grant,
    "compliance_certification": create_compliance_certification,
}


def create_all_templates(output_dir: Path | None = None) -> dict[str, Path]:
    """Create all .docx templates. Returns dict of {template_name: path}."""
    if output_dir is None:
        output_dir = settings.TEMPLATES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    results = {}
    for name, creator in TEMPLATE_CREATORS.items():
        path = creator(output_dir)
        # Verify template is renderable by docxtpl
        DocxTemplate(str(path))
        results[name] = path

    return results


def ensure_templates_exist() -> None:
    """Create templates if they don't exist."""
    templates_dir = settings.TEMPLATES_DIR
    expected = [f"{name}.docx" for name in TEMPLATE_CREATORS]
    existing = {f.name for f in templates_dir.glob("*.docx")} if templates_dir.exists() else set()

    if not all(name in existing for name in expected):
        create_all_templates(templates_dir)


if __name__ == "__main__":
    paths = create_all_templates()
    for name, path in paths.items():
        print(f"Created: {name} -> {path}")
