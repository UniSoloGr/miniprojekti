import io
import os

import pytest

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

import app as app_module
from sqlalchemy.exc import IntegrityError


def _setup_client(monkeypatch):
    created_sources = []

    def record_source(values, custom_fields=()):
        created_sources.append((values, list(custom_fields)))

    monkeypatch.setattr(app_module, "create_source", record_source)
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = app_module.app.secret_key or "test-secret-key"
    return app_module.app.test_client(), created_sources


def _get_flashes(client):
    with client.session_transaction() as session:
        return session.get("_flashes", [])


def test_import_source_creates_entries_from_uploaded_file(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)
    bibtex_bytes = (
        b"@book{knuth1984,\n"
        b"  author = {Knuth, Donald E.},\n"
        b"  title = {The TeXbook},\n"
        b"  year = {1984},\n"
        b"  publisher = {Addison-Wesley},\n"
        b"  note = {Second edition}\n"
        b"}\n"
    )

    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(bibtex_bytes), "sources.bib")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(created_sources) == 1
    values, custom_fields = created_sources[0]
    assert values == {
        "reference_type": "book",
        "citation_key": "knuth1984",
        "author": "Knuth, Donald E.",
        "title": "The TeXbook",
        "year": 1984,
        "publisher": "Addison-Wesley",
    }
    assert custom_fields == [("note", "Second edition")]


@pytest.mark.parametrize(
    ("entry", "reference_type", "expected_values", "expected_custom_fields"),
    [
        (
            b"@inproceedings{conf2025, author={A. Author}, title={Conference paper}, "
            b"year={2025}, booktitle={Example Proceedings}, pages={10--15}, publisher={Press}}",
            "inproceedings",
            {
                "citation_key": "conf2025",
                "reference_type": "inproceedings",
                "author": "A. Author",
                "title": "Conference paper",
                "year": 2025,
                "pages": "10--15",
                "publisher": "Press",
            },
            [("booktitle", "Example Proceedings")],
        ),
        (
            b"@incollection{chapter2025, author={A. Author}, title={Chapter}, "
            b"year={2025}, booktitle={Example Book}, chapter={3}}",
            "incollection",
            {
                "citation_key": "chapter2025",
                "reference_type": "incollection",
                "author": "A. Author",
                "title": "Chapter",
                "year": 2025,
            },
            [("booktitle", "Example Book"), ("chapter", "3")],
        ),
        (
            b"@phdthesis{thesis2025, author={A. Author}, title={Thesis}, "
            b"year={2025}, school={Example University}, type={Ph.D. thesis}}",
            "phdthesis",
            {
                "citation_key": "thesis2025",
                "reference_type": "phdthesis",
                "author": "A. Author",
                "title": "Thesis",
                "year": 2025,
            },
            [("school", "Example University"), ("thesis_type", "Ph.D. thesis")],
        ),
    ],
)
def test_import_source_supports_additional_reference_types(
    monkeypatch, entry, reference_type, expected_values, expected_custom_fields
):
    client, created_sources = _setup_client(monkeypatch)

    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(entry), "source.bib")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(created_sources) == 1
    values, custom_fields = created_sources[0]
    assert values == expected_values
    assert values["reference_type"] == reference_type
    assert custom_fields == expected_custom_fields


def test_add_source_stores_structured_and_custom_fields(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)

    response = client.post(
        "/add_source",
        data={
            "reference_type": "article",
            "title": "A Study",
            "author": "Ada Lovelace",
            "year": "1843",
            "citation_key": "study1843",
            "journal": "Analytical Engine Notes",
            "doi": "10.123/example",
            "custom_field_names[]": ["keywords"],
            "custom_field_values[]": ["computing"],
        },
    )

    assert response.status_code == 302
    assert created_sources == [
        (
            {
                "reference_type": "article",
                "title": "A Study",
                "author": "Ada Lovelace",
                "year": 1843,
                "citation_key": "study1843",
                "journal": "Analytical Engine Notes",
                "doi": "10.123/example",
            },
            [("keywords", "computing")],
        )
    ]


def test_add_source_stores_type_specific_metadata_as_custom_fields(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)

    response = client.post(
        "/add_source",
        data={
            "reference_type": "inproceedings",
            "title": "A Conference Paper",
            "author": "Ada Lovelace",
            "year": "2025",
            "citation_key": "lovelace2025",
            "publisher": "Conference Press",
            "type_field_booktitle": "Proceedings of Examples",
        },
    )

    assert response.status_code == 302
    assert created_sources == [
        (
            {
                "reference_type": "inproceedings",
                "title": "A Conference Paper",
                "author": "Ada Lovelace",
                "year": 2025,
                "citation_key": "lovelace2025",
                "publisher": "Conference Press",
            },
            [("booktitle", "Proceedings of Examples")],
        )
    ]


def test_add_source_requires_citation_key(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)

    response = client.post(
        "/add_source",
        data={
            "reference_type": "book",
            "title": "A Study",
            "author": "Ada Lovelace",
            "year": "1843",
        },
    )

    assert response.status_code == 200
    assert b"Citation key must be filled" in response.data
    assert created_sources == []


def test_add_source_reports_duplicate_citation_key(monkeypatch):
    client, _ = _setup_client(monkeypatch)

    def reject_duplicate(values, custom_fields=()):
        raise IntegrityError("INSERT", values, Exception("duplicate citation key"))

    monkeypatch.setattr(app_module, "create_source", reject_duplicate)
    response = client.post(
        "/add_source",
        data={
            "reference_type": "book",
            "citation_key": "existing-key",
            "title": "A Study",
            "author": "Ada Lovelace",
            "year": "1843",
        },
    )

    assert response.status_code == 200
    assert b"Citation key must be unique" in response.data


def test_import_source_rejects_missing_file(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)
    response = client.post("/import_source", data={}, content_type="multipart/form-data")

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_sources == []
    assert ("message", "No file selected") in _get_flashes(client)


def test_import_source_rejects_invalid_bibtex(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)
    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(b"@book{unterminated"), "broken.bibtex")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_sources == []
    assert any("Invalid BibTeX file:" in message for _, message in _get_flashes(client))


def test_import_source_rejects_empty_bibtex(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)
    response = client.post(
        "/import_source",
        data={"bibtex_file": (io.BytesIO(b"no entries here"), "empty.bib")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/new_source")
    assert created_sources == []
    assert ("message", "No BibTeX entries found in file") in _get_flashes(client)


def test_import_source_creates_entries_from_multiple_files(monkeypatch):
    client, created_sources = _setup_client(monkeypatch)
    first_file = (io.BytesIO(b"@book{one, title = {First Book}, year = {2020}}"), "first.bib")
    second_file = (io.BytesIO(b"@article{two, title = {Second Article}, year = {2021}}"), "second.bibtex")

    response = client.post(
        "/import_source",
        data={"bibtex_file": [first_file, second_file]},
        content_type="multipart/form-data",
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
    assert len(created_sources) == 2
    assert created_sources[0][0]["citation_key"] == "one"
    assert created_sources[1][0]["citation_key"] == "two"
