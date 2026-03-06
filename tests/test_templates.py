"""Tests for template creation and rendering."""

from pathlib import Path

from docxtpl import DocxTemplate

from gdg_app.services.context_helpers import CONTEXT_BUILDERS
from gdg_app.services.template_creator import TEMPLATE_CREATORS, create_all_templates

from gdg_app.schemas import (
    BoardResolutionCreate,
    ComplianceCertificationCreate,
    MeetingMinutesCreate,
    OfficerLetterCreate,
    StockOptionGrantCreate,
    WrittenConsentCreate,
)

from tests.conftest import SAMPLE_DATA_BY_TYPE

SCHEMA_MAP = {
    "board_resolution": BoardResolutionCreate,
    "written_consent": WrittenConsentCreate,
    "meeting_minutes": MeetingMinutesCreate,
    "officer_letter": OfficerLetterCreate,
    "stock_option_grant": StockOptionGrantCreate,
    "compliance_certification": ComplianceCertificationCreate,
}


class TestTemplateCreation:
    def test_all_templates_created(self, tmp_path: Path):
        results = create_all_templates(tmp_path)
        assert len(results) == 6
        for name, path in results.items():
            assert path.exists()
            assert path.suffix == ".docx"

    def test_each_template_exists(self, tmp_path: Path):
        create_all_templates(tmp_path)
        for name in TEMPLATE_CREATORS:
            assert (tmp_path / f"{name}.docx").exists()


class TestTemplateRendering:
    """Test that each template can be rendered with sample data and produces a valid .docx."""

    def _render(self, template_name: str, tmp_path: Path) -> Path:
        # Create templates
        create_all_templates(tmp_path)
        template_path = tmp_path / f"{template_name}.docx"

        # Build context from sample data
        schema_cls = SCHEMA_MAP[template_name]
        data = schema_cls(**SAMPLE_DATA_BY_TYPE[template_name])
        context = CONTEXT_BUILDERS[template_name](data)

        # Render
        tpl = DocxTemplate(str(template_path))
        tpl.render(context)
        output_path = tmp_path / f"{template_name}_rendered.docx"
        tpl.save(str(output_path))
        return output_path

    def test_render_board_resolution(self, tmp_path: Path):
        out = self._render("board_resolution", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_render_written_consent(self, tmp_path: Path):
        out = self._render("written_consent", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_render_meeting_minutes(self, tmp_path: Path):
        out = self._render("meeting_minutes", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_render_officer_letter(self, tmp_path: Path):
        out = self._render("officer_letter", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_render_stock_option_grant(self, tmp_path: Path):
        out = self._render("stock_option_grant", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_render_compliance_certification(self, tmp_path: Path):
        out = self._render("compliance_certification", tmp_path)
        assert out.exists()
        assert out.stat().st_size > 0

    def test_rendered_output_is_valid_docx(self, tmp_path: Path):
        """Verify rendered outputs can be opened as valid DocxTemplate."""
        for name in TEMPLATE_CREATORS:
            out = self._render(name, tmp_path)
            # Should not raise
            DocxTemplate(str(out))
