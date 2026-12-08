import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

import pytest
import app as app_module
from db_helper import setup_db
from entities.source import Source
from repositories.source_repository import create_source as persist_source
from repositories.source_repository import delete_sources, get_sources


def create_source(content):
    title = next(
        (value.strip() for name, value in Source.parse_content(content) if name.lower() == "title"),
        None,
    )
    persist_source({"reference_type": "book", "title": title})


@pytest.fixture
def db_ctx():
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = app_module.app.secret_key or "test-secret-key"
    with app_module.app.app_context():
        setup_db()
        yield


def test_delete_sources_removes_selected_ids_and_preserves_unselected(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    create_source("Title: Source 3\n")

    sources = get_sources()
    assert len(sources) == 3

    delete_sources([sources[0].id, sources[2].id])

    remaining = get_sources()
    assert len(remaining) == 1
    assert remaining[0].id == sources[1].id
    assert remaining[0].title == "Source 2"


def test_delete_sources_empty_list_is_noop(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")

    delete_sources([])

    remaining = get_sources()
    assert len(remaining) == 2


def test_delete_sources_ignores_non_existent_ids(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    sources = get_sources()

    delete_sources([99999, 88888])
    assert len(get_sources()) == 2

    delete_sources([sources[0].id, 99999])
    remaining = get_sources()
    assert len(remaining) == 1
    assert remaining[0].id == sources[1].id


def test_bulk_source_removal_multiple_valid_ids_renders_plural(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    create_source("Title: Source 3\n")
    sources = get_sources()
    selected = [sources[0].id, sources[2].id]

    client = app_module.app.test_client()
    response = client.post(
        "/bulk_source_removal",
        data={"source_ids": [str(sid) for sid in selected]},
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Are you sure you want to delete 2 sources?" in html
    assert 'action="/remove_sources"' in html
    assert f'<input type="hidden" name="source_ids" value="{selected[0]}">' in html
    assert f'<input type="hidden" name="source_ids" value="{selected[1]}">' in html
    assert 'name="remove"' in html
    assert 'name="back"' in html


def test_bulk_source_removal_single_valid_id_renders_singular(db_ctx):
    create_source("Title: Source 1\n")
    sources = get_sources()

    client = app_module.app.test_client()
    response = client.post(
        "/bulk_source_removal",
        data={"source_ids": [str(sources[0].id)]},
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Are you sure you want to delete 1 source?" in html


def test_bulk_source_removal_empty_redirects_to_index(db_ctx):
    client = app_module.app.test_client()
    response = client.post("/bulk_source_removal", data={})

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_bulk_source_removal_malformed_or_nonexistent_redirects_to_index(db_ctx):
    create_source("Title: Source 1\n")
    client = app_module.app.test_client()

    resp_malformed = client.post(
        "/bulk_source_removal",
        data={"source_ids": ["abc", ""]},
    )
    assert resp_malformed.status_code == 302
    assert resp_malformed.headers["Location"].endswith("/")

    resp_missing = client.post(
        "/bulk_source_removal",
        data={"source_ids": ["99999"]},
    )
    assert resp_missing.status_code == 302
    assert resp_missing.headers["Location"].endswith("/")


def test_bulk_source_removal_mixed_ids_keeps_only_valid_existing_deduped(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    sources = get_sources()
    valid_id = sources[0].id

    client = app_module.app.test_client()
    response = client.post(
        "/bulk_source_removal",
        data={"source_ids": [str(valid_id), "abc", "99999", str(valid_id)]},
    )

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Are you sure you want to delete 1 source?" in html
    assert html.count(f'<input type="hidden" name="source_ids" value="{valid_id}">') == 1


def test_remove_sources_back_preserves_all_and_redirects(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    sources = get_sources()

    client = app_module.app.test_client()
    response = client.post(
        "/remove_sources",
        data={
            "source_ids": [str(sources[0].id), str(sources[1].id)],
            "back": "Back",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(get_sources()) == 2


def test_remove_sources_confirm_deletes_only_selected_and_redirects(db_ctx):
    create_source("Title: Source 1\n")
    create_source("Title: Source 2\n")
    create_source("Title: Source 3\n")
    sources = get_sources()

    client = app_module.app.test_client()
    response = client.post(
        "/remove_sources",
        data={
            "source_ids": [str(sources[0].id), str(sources[2].id)],
            "remove": "Delete selected",
        },
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    remaining = get_sources()
    assert len(remaining) == 1
    assert remaining[0].id == sources[1].id


def test_remove_sources_empty_or_malformed_redirects_safely(db_ctx):
    create_source("Title: Source 1\n")
    client = app_module.app.test_client()

    resp_empty = client.post(
        "/remove_sources",
        data={"remove": "Delete selected"},
    )
    assert resp_empty.status_code == 302
    assert resp_empty.headers["Location"].endswith("/")
    assert len(get_sources()) == 1

    resp_malformed = client.post(
        "/remove_sources",
        data={"source_ids": ["abc", ""], "remove": "Delete selected"},
    )
    assert resp_malformed.status_code == 302
    assert resp_malformed.headers["Location"].endswith("/")
    assert len(get_sources()) == 1
