import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

import app as app_module
from db_helper import setup_db
from repositories.source_repository import create_source


def _setup_client():
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = app_module.app.secret_key or "test-secret-key"
    with app_module.app.app_context():
        setup_db()
        create_source(
            {
                "reference_type": "book",
                "citation_key": "book-key",
                "title": "The Searchable Book",
            }
        )
        create_source(
            {
                "reference_type": "article",
                "citation_key": "article-key",
                "title": "The Searchable Article",
            }
        )
    return app_module.app.test_client()


def test_reference_type_filter_works_without_search_text():
    client = _setup_client()

    response = client.get("/?reference_type=book")

    assert response.status_code == 200
    assert b"The Searchable Book" in response.data
    assert b"The Searchable Article" not in response.data
    assert b'value="book" selected' in response.data


def test_reference_type_filter_combines_with_text_search_and_can_be_cleared():
    client = _setup_client()

    response = client.get("/?q=searchable&reference_type=article")

    assert response.status_code == 200
    assert b"The Searchable Article" in response.data
    assert b"The Searchable Book" not in response.data
    assert b'value="searchable"' in response.data
    assert b'value="article" selected' in response.data

    cleared_response = client.get("/?q=searchable")
    assert b"The Searchable Article" in cleared_response.data
    assert b"The Searchable Book" in cleared_response.data


def test_unknown_reference_type_is_rejected():
    client = _setup_client()

    response = client.get("/?reference_type=unknown")

    assert response.status_code == 400


def test_active_filter_summary_shows_each_filter_and_individual_remove_links():
    client = _setup_client()

    response = client.get("/?q=searchable&reference_type=article")

    assert b'Search: "searchable"' in response.data
    assert b"Type: Article" in response.data
    assert b'href="/?reference_type=article"' in response.data
    assert b'href="/?q=searchable"' in response.data
    assert b"Clear all" in response.data


def test_active_filter_summary_shows_only_filters_that_are_active():
    client = _setup_client()

    search_response = client.get("/?q=searchable")
    assert b'Search: "searchable"' in search_response.data
    assert b"Type: " not in search_response.data
    assert b"Clear all" not in search_response.data

    type_response = client.get("/?reference_type=book")
    assert b"Type: Book" in type_response.data
    assert b"Search: " not in type_response.data
    assert b"Clear all" not in type_response.data

    empty_response = client.get("/")
    assert b'class="active-filters"' not in empty_response.data
