"""Integration tests for SQLite, SQLAlchemy, Alembic, Example Module persistence, and optional document extras."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy import text

from nazodesk.core.database import DatabaseManager
from nazodesk.core.exceptions import ValidationError
from nazodesk.modules.example import Note, NoteRepository, NoteService

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FRAMEWORK_DIR = PROJECT_ROOT / "framework"


@pytest.mark.integration
def test_sqlite_and_sqlalchemy_connectivity(db_manager: DatabaseManager) -> None:
    assert db_manager.test_connection() is True

    with db_manager.session_scope() as session:
        probe = session.execute(text("SELECT 1")).scalar_one()
        fk_pragma = session.execute(text("PRAGMA foreign_keys;")).scalar_one()
        journal_mode = session.execute(text("PRAGMA journal_mode;")).scalar_one()

    assert probe == 1
    assert fk_pragma == 1
    assert str(journal_mode).lower() == "wal"


@pytest.mark.integration
def test_alembic_configuration_is_valid() -> None:
    alembic_ini = FRAMEWORK_DIR / "alembic.ini"
    assert alembic_ini.is_file()

    cfg = Config(str(alembic_ini))
    script_dir = ScriptDirectory.from_config(cfg)
    assert Path(script_dir.dir).resolve() == (FRAMEWORK_DIR / "database" / "migrations").resolve()
    assert script_dir.get_heads() == []


@pytest.mark.integration
def test_framework_directory_is_clean_and_extractable() -> None:
    """Verify framework/ contains runtime starter files and excludes repo-maintenance artifacts."""
    required_paths = [
        FRAMEWORK_DIR / "nazodesk" / "__init__.py",
        FRAMEWORK_DIR / "nazodesk" / "ui" / "styles" / "light_theme.qss",
        FRAMEWORK_DIR / "database" / "migrations" / "env.py",
        FRAMEWORK_DIR / "resources",
        FRAMEWORK_DIR / "plugins",
        FRAMEWORK_DIR / "backups",
        FRAMEWORK_DIR / "logs",
        FRAMEWORK_DIR / "alembic.ini",
        FRAMEWORK_DIR / "main.py",
        FRAMEWORK_DIR / ".env.example",
        FRAMEWORK_DIR / "requirements.txt",
    ]
    for path in required_paths:
        assert path.exists(), f"Expected extractable framework path missing: {path}"

    forbidden_top_level = {
        ".github",
        ".venv",
        "tests",
        "scripts",
        "docs",
        "pyproject.toml",
        "requirements-dev.txt",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
    }
    present_top_level = {entry.name for entry in FRAMEWORK_DIR.iterdir()}
    assert forbidden_top_level.isdisjoint(present_top_level)


@pytest.mark.integration
def test_example_notes_repository_and_service_crud(db_manager: DatabaseManager) -> None:
    # Ensure ExampleNote table is created on this isolated DB
    db_manager.initialize()
    service = NoteService(db_manager)

    assert service.list_notes() == []

    with pytest.raises(ValidationError):
        service.create_note("   ")

    created = service.create_note("Architecture Review", "Confirm clean plugin boundaries.")
    assert isinstance(created, Note)
    assert created.id is not None

    notes = service.list_notes()
    assert len(notes) == 1
    assert notes[0].title == "Architecture Review"
    assert notes[0].body == "Confirm clean plugin boundaries."

    with db_manager.session_scope() as session:
        repo = NoteRepository(session)
        assert repo.count() == 1
        assert repo.exists(created.id) is True

    assert service.delete_note(created.id) is True
    assert service.delete_note(created.id) is False
    assert service.list_notes() == []


@pytest.mark.integration
def test_pdf_generation_and_readback(tmp_path: Path) -> None:
    pymupdf = pytest.importorskip("pymupdf")
    canvas_mod = pytest.importorskip("reportlab.pdfgen.canvas")

    pdf_path = tmp_path / "sample_document.pdf"
    pdf = canvas_mod.Canvas(str(pdf_path))
    pdf.drawString(72, 720, "Nazodesk Framework — PDF Verification")
    pdf.showPage()
    pdf.save()

    assert pdf_path.is_file()
    doc = pymupdf.open(str(pdf_path))
    try:
        assert len(doc) == 1
        assert "Nazodesk Framework" in doc[0].get_text()
    finally:
        doc.close()


@pytest.mark.integration
def test_excel_generation_and_readback(tmp_path: Path) -> None:
    openpyxl = pytest.importorskip("openpyxl")

    xlsx_path = tmp_path / "sample_export.xlsx"
    workbook = openpyxl.Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "Records"
    sheet.append(["Item", "Quantity", "Status"])
    sheet.append(["Sample Item", 10, "Active"])
    workbook.save(xlsx_path)

    loaded = openpyxl.load_workbook(xlsx_path)
    loaded_sheet = loaded["Records"]
    assert loaded_sheet["A2"].value == "Sample Item"
    assert loaded_sheet["B2"].value == 10


@pytest.mark.integration
def test_docx_and_pillow_processing(tmp_path: Path) -> None:
    docx = pytest.importorskip("docx")
    image_mod = pytest.importorskip("PIL.Image")

    doc_path = tmp_path / "report.docx"
    document = docx.Document()
    document.add_heading("Nazodesk Document", level=1)
    document.add_paragraph("Document generation verified.")
    document.save(str(doc_path))

    reloaded = docx.Document(str(doc_path))
    texts = [p.text for p in reloaded.paragraphs]
    assert "Nazodesk Document" in texts
    assert "Document generation verified." in texts

    img = image_mod.new("RGB", (64, 64), color=(30, 78, 140))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    with image_mod.open(buf) as reopened:
        assert reopened.size == (64, 64)
        assert reopened.format == "PNG"
