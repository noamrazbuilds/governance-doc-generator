# CLAUDE.md — Governance Document Generator

## Project Summary

Board & Corporate Governance Document Generator — generates common corporate governance documents (board resolutions, written consents, meeting minutes, officer appointment/resignation letters, stock option grants, annual compliance certifications) from structured web form inputs. Outputs Word (.docx) files. Includes a document repository and governance calendar.

Part of the Legal Quant portfolio (Project #19). See PROJECT.md for full spec and PORTFOLIO_STANDARDS.md for cross-project standards.

## Architecture

**API-first:** FastAPI backend handles all logic. Streamlit is a thin frontend client that calls the API via HTTP.

- Backend package: `gdg_app/` (not `app/` — see PACKAGE_NAMING.md)
- Frontend package: `gdg_frontend/` (not `frontend/`)
- Database: SQLAlchemy 2.0 ORM with SQLite (prototype), designed for PostgreSQL migration
- Document generation: docxtpl with Jinja2 templates
- Validation: Pydantic v2

## Package & Module Layout

```
gdg_app/
  main.py          # FastAPI app entry point
  config.py        # Settings via pydantic-settings
  models.py        # SQLAlchemy models
  schemas.py       # Pydantic request/response schemas
  database.py      # DB engine, session, Base
  routers/         # FastAPI route modules (one per document type + repository + calendar)
  services/        # Business logic (document generation, template rendering)
  templates/       # .docx template files
gdg_frontend/
  app.py           # Streamlit entry point
  pages/           # Streamlit multi-page app
data/
  sample/          # Synthetic example data for testing
  generated/       # Generated documents (gitignored)
```

## Key Commands

```bash
# Run backend
uvicorn gdg_app.main:app --reload --port 8000

# Run frontend
streamlit run gdg_frontend/app.py --server.port 8501

# Run both (startup script)
./start.sh        # macOS/Linux
start.bat          # Windows

# Run tests
pytest

# Docker
docker compose up
```

## Coding Conventions

- Type hints on all function signatures
- Pydantic v2 for all request/response validation
- SQLAlchemy 2.0 style: mapped_column, DeclarativeBase
- FastAPI dependency injection for DB sessions
- Keep modules small and focused — don't over-engineer
- Security: validate all user inputs via Pydantic, sanitize file paths, no user-controlled paths in file operations

## Dependency Classification

Core `[project.dependencies]` — anything needed at runtime (fastapi, uvicorn, sqlalchemy, pydantic, docxtpl, python-docx, streamlit, requests).

Dev `[project.optional-dependencies]` — testing/linting only (pytest, ruff, httpx).

Rule: if the Docker container would crash without it, it's a core dependency.

## Template Creation

- Create .docx templates programmatically via python-docx to avoid Word's XML run-splitting issue
- Always test-render templates immediately after creation
- docxtpl gotcha: Word sometimes splits `{{ variable }}` across XML runs — programmatic creation prevents this

## Security Considerations

- All user inputs validated through Pydantic schemas before processing
- File paths for generated documents are server-controlled — never accept user-supplied file paths
- Generated document filenames use sanitized entity names + UUIDs to prevent path traversal
- No shell command execution from user inputs
- SQLAlchemy parameterized queries (ORM) prevent SQL injection
- Rate limiting on document generation endpoints in production

## Open-Source Standards

- MIT License: Copyright (c) 2026 Noam Raz and Pleasant Secret Labs
- All sample data is synthetic — never real company names, client data, or internal policies
- `.gitignore` excludes: `.env`, `data/real/`, `data/*.db`, `data/generated/`, `__pycache__/`
- PROJECT.md and PORTFOLIO_STANDARDS.md are gitignored (internal build context)
