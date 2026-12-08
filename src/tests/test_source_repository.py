import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

from sqlalchemy import text

from config import app, db
from db_helper import setup_db
from repositories.source_repository import create_source, delete_source, get_sources


def test_repository_persists_structured_and_custom_fields_with_cascade():
    with app.app_context():
        setup_db()
        create_source(
            {
                "reference_type": "article",
                "citation_key": "sample",
                "title": "A Study",
                "author": "Ada Lovelace",
                "year": 1843,
                "journal": "Analytical Engine Notes",
            },
            [("keywords", "computing")],
        )

        [source] = get_sources()
        assert source.reference_type == "article"
        assert source.title == "A Study"
        assert source.year == 1843
        assert ("keywords", "computing") in source.fields

        delete_source(source.id)
        custom_field_count = db.session.execute(
            text("SELECT COUNT(*) FROM SourceCustomFields")
        ).scalar_one()
        assert custom_field_count == 0
