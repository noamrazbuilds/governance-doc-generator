"""Core document generation service.

Loads a .docx template, renders it with context, saves to disk, and creates a DB record.
"""

import json
import re
import uuid

from docxtpl import DocxTemplate
from pydantic import BaseModel
from sqlalchemy.orm import Session

from gdg_app.config import settings
from gdg_app.models import Document
from gdg_app.services.context_helpers import CONTEXT_BUILDERS


def sanitize_filename(name: str, max_length: int = 50) -> str:
    """Strip unsafe characters, truncate, and return a filesystem-safe string."""
    safe = re.sub(r"[^\w\s-]", "", name)
    safe = re.sub(r"[\s]+", "_", safe).strip("_")
    return safe[:max_length].rstrip("_")


def generate_document(
    db: Session,
    document_type: str,
    data: BaseModel,
) -> Document:
    """Generate a .docx document and persist metadata.

    Args:
        db: Database session.
        document_type: One of the 6 supported document types.
        data: Validated Pydantic schema with input fields.

    Returns:
        The created Document ORM instance.
    """
    # Build template context
    context_builder = CONTEXT_BUILDERS[document_type]
    context = context_builder(data)

    # Determine entity name from the schema
    entity_name = getattr(data, "company_name", None) or getattr(data, "entity_name", "document")

    # Load and render template
    template_path = settings.TEMPLATES_DIR / f"{document_type}.docx"
    tpl = DocxTemplate(str(template_path))
    tpl.render(context)

    # Generate safe filename
    short_id = uuid.uuid4().hex[:8]
    safe_entity = sanitize_filename(entity_name)
    file_name = f"{safe_entity}_{document_type}_{short_id}.docx"

    # Save rendered document
    settings.GENERATED_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = settings.GENERATED_DOCS_DIR / file_name
    tpl.save(str(output_path))

    # Build title
    type_label = document_type.replace("_", " ").title()
    title = f"{type_label} - {entity_name}"

    # Create DB record
    doc = Document(
        document_type=document_type,
        entity_name=entity_name,
        title=title,
        file_path=str(output_path),
        file_name=file_name,
        input_data=json.dumps(data.model_dump(), default=str),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc
