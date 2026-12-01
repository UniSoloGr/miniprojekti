import io
import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

import app as app_module


def _setup_client(monkeypatch):
    created_contents = []
    monkeypatch.setattr(app_module, "create_source", created_contents.append)
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = app_module.app.secret_key or "test-secret-key"
    return app_module.app.test_client(), created_contents


def _get_flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_import_source_creates_entries_from_uploaded_file(monkeypatch):
    client, created_contents = _setup_client(monkeypatch)
    bibtex_bytes = (
        b"@book{knuth1984,\n"
        b"  author = {Knuth, Donald E.},\n"
        b"  title = {The TeXbook},\n"
        b"  year = {1984}\n"
        b"}\n"
    )

    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(bibtex_bytes), "sources.bib")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(created_contents) == 1
    assert "Type: book\n" in created_contents[0]
    assert "Citation key: knuth1984\n" in created_contents[0]
    assert "title: The TeXbook\n" in created_contents[0]


def test_import_source_rejects_missing_file(monkeypatch):
    client, created_contents = _setup_client(monkeypatch)
    response = client.post("/import_source", data={}, content_type="multipart/form-data")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_contents == []
    assert ("message", "No file selected") in _get_flashes(client)


def test_import_source_rejects_invalid_bibtex(monkeypatch):
    client, created_contents = _setup_client(monkeypatch)
    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(b"@book{unterminated"), "broken.bibtex")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_contents == []
    assert any("Invalid BibTeX file:" in message for _, message in _get_flashes(client))


def test_import_source_rejects_empty_bibtex(monkeypatch):
    client, created_contents = _setup_client(monkeypatch)
    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(b"no entries here"), "empty.bib")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_contents == []
    assert ("message", "No BibTeX entries found in file") in _get_flashes(client)


def test_import_source_creates_entries_from_multiple_files(monkeypatch):
    client, created_contents = _setup_client(monkeypatch)
    first_file = (io.BytesIO(b"@book{one, title = {First Book}, year = {2020}}"), "first.bib")
    second_file = (io.BytesIO(b"@article{two, title = {Second Article}, year = {2021}}"), "second.bibtex")

    response = client.post(
        "/import_source",
        data={"bibtex_file": [first_file, second_file]},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(created_contents) == 2
    assert "Citation key: one\n" in created_contents[0]
    assert "Citation key: two\n" in created_contents[1]
