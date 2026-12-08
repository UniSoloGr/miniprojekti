import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "test-secret-key")

import pytest
import app as app_module
from bibtex_parser import parse_bibtex_data, sources_to_bibtex
from db_helper import setup_db
from entities.source import Source
from repositories.source_repository import SOURCE_COLUMNS, create_source, get_sources


FIELD_BY_LABEL = {
    label.casefold(): field for field, label in Source.FIELD_LABELS.items()
}


def _source_from_content(source_id, content):
    values = {field: None for field in SOURCE_COLUMNS}
    custom_fields = []
    for name, value in Source.parse_content(content):
        column = FIELD_BY_LABEL.get(name.casefold())
        if column:
            values[column] = value
        else:
            custom_fields.append((name, value))
    return Source(source_id, values, custom_fields)


def _create_source(content):
    source = _source_from_content(None, content)
    create_source(
        {field: getattr(source, field) for field in SOURCE_COLUMNS},
        source.custom_fields,
    )


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True
    app_module.app.secret_key = app_module.app.secret_key or "test-secret-key"
    with app_module.app.app_context():
        setup_db()
        with app_module.app.test_client() as test_client:
            yield test_client


def test_serializes_imported_source_and_separates_multiple_entries():
    first = _source_from_content(
        1,
        "Type: book\n"
        "Citation key: knuth1984\n"
        "author: Knuth, Donald E.\n"
        "title: The TeXbook\n"
        "year: 1984\n",
    )
    second = _source_from_content(
        2,
        "Type: article\n"
        "Citation key: einstein1935\n"
        "author: Einstein, A.\n"
        "title: EPR Paradox\n"
        "year: 1935\n",
    )

    single_output = sources_to_bibtex([first])
    assert single_output == (
        "@book{knuth1984,\n"
        "  title = {The TeXbook},\n"
        "  author = {Knuth, Donald E.},\n"
        "  year = {1984}\n"
        "}\n"
    )

    multi_output = sources_to_bibtex([first, second])
    assert multi_output == (
        "@book{knuth1984,\n"
        "  title = {The TeXbook},\n"
        "  author = {Knuth, Donald E.},\n"
        "  year = {1984}\n"
        "}\n\n"
        "@article{einstein1935,\n"
        "  title = {EPR Paradox},\n"
        "  author = {Einstein, A.},\n"
        "  year = {1935}\n"
        "}\n"
    )

    assert sources_to_bibtex([]) == ""


def test_entry_type_sanitization_and_misc_fallback():
    sanitized = _source_from_content(
        1,
        "type: Book!\ncitation key: k1\ntitle: Clean Code\n",
    )
    missing_type = _source_from_content(
        2,
        "Citation key: k2\ntitle: No Type\n",
    )
    empty_after_sanitization = _source_from_content(
        3,
        "Type: ---!!!\nCitation key: k3\ntitle: Symbols Only\n",
    )

    assert sources_to_bibtex([sanitized]).startswith("@book{k1,\n")
    assert sources_to_bibtex([missing_type]).startswith("@misc{k2,\n")
    assert sources_to_bibtex([empty_after_sanitization]).startswith("@misc{k3,\n")


def test_existing_citation_key_sanitization():
    source = _source_from_content(
        1,
        'Type: article\ncitation key:  my, key{1}="test" \ntitle: Paper\n',
    )

    assert sources_to_bibtex([source]) == (
        "@article{mykey1test,\n"
        "  title = {Paper}\n"
        "}\n"
    )


def test_blank_fields_omitted_and_field_names_normalized_and_deduped():
    source = _source_from_content(
        1,
        "Type: book\n"
        "Citation key: ref1\n"
        "Title: Main Title\n"
        "Publisher:   \n"
        "ISBN:\n"
        "Custom   Field!: First Value\n"
        "custom field: Second Value\n"
        "!!!: Ignored\n"
        "URL-Link_2: https://example.com\n",
    )

    assert sources_to_bibtex([source]) == (
        "@book{ref1,\n"
        "  title = {Main Title},\n"
        "  custom_field = {Second Value},\n"
        "  url-link_2 = {https://example.com}\n"
        "}\n"
    )


def test_autogenerates_citation_keys_from_author_and_year():
    first_last = _source_from_content(1, "Type: book\nAuthor: Robert C. Martin\nYear: 2008\nTitle: Clean Code\n")
    last_first = _source_from_content(2, "Type: book\nAuthor: Knuth, Donald E.\nYear: 1984\nTitle: The TeXbook\n")
    multi_author = _source_from_content(
        3,
        "Type: article\nAuthor: Mäkinen, J. AND Nieminen, K.\nYear: (2021)\nTitle: Paper\n",
    )
    no_year = _source_from_content(4, "Type: misc\nAuthor: Ada Lovelace\nTitle: Notes\n")

    entries = parse_bibtex_data(
        sources_to_bibtex([first_last, last_first, multi_author, no_year])
    )
    assert [entry["citation_key"] for entry in entries] == [
        "martin2008",
        "knuth1984",
        "makinen2021",
        "lovelace",
    ]


def test_fallback_citation_key_when_author_missing_or_unusable():
    no_author = _source_from_content(7, "Type: misc\nYear: 2020\nTitle: Anonymous\n")
    symbol_author = _source_from_content(8, "Type: misc\nAuthor: ---\nYear: 2020\nTitle: Symbols\n")

    entries = parse_bibtex_data(sources_to_bibtex([no_author, symbol_author]))
    assert [entry["citation_key"] for entry in entries] == ["source7", "source8"]


def test_deduplicates_citation_keys_across_export():
    s1 = _source_from_content(1, "Type: book\nAuthor: Robert Martin\nYear: 2008\nTitle: Book 1\n")
    s2 = _source_from_content(2, "Type: book\nAuthor: Robert Martin\nYear: 2008\nTitle: Book 2\n")
    s3 = _source_from_content(3, "Type: book\nCitation key: martin2008\nTitle: Book 3\n")
    s4 = _source_from_content(4, "Type: book\nCitation key: Martin2008_2\nTitle: Book 4\n")

    entries = parse_bibtex_data(sources_to_bibtex([s1, s2, s3, s4]))
    assert [entry["citation_key"] for entry in entries] == [
        "martin2008",
        "martin2008_2",
        "martin2008_3",
        "Martin2008_2_2",
    ]


def test_value_escaping_and_round_trip_with_braces_and_newlines():
    source = _source_from_content(
        10,
        "Type: article\n"
        "Citation key: rt2026\n"
        "Author: Jane Doe\n"
        "Title: Balanced {TeX} and unbalanced } and { braces\n"
        "Year: 2026\n",
    )
    source.fields.append(("Note", "Line one\nLine two\r\nLine three"))

    bibtex = sources_to_bibtex([source])
    assert "Line one Line two Line three" in bibtex

    parsed = parse_bibtex_data(bibtex)
    assert len(parsed) == 1
    assert parsed[0]["entry_type"] == "article"
    assert parsed[0]["citation_key"] == "rt2026"
    assert parsed[0]["fields"]["author"] == "Jane Doe"
    assert parsed[0]["fields"]["year"] == "2026"
    assert parsed[0]["fields"]["note"] == "Line one Line two Line three"
    assert "title" in parsed[0]["fields"]


def test_export_sources_single_selected_source(client):
    _create_source("Type: book\nCitation key: b1\nTitle: First Book\nAuthor: Alice\nYear: 2020\n")
    _create_source("Type: book\nCitation key: b2\nTitle: Second Book\nAuthor: Bob\nYear: 2021\n")
    sources = get_sources()

    response = client.post("/export_sources", data={"source_ids": [str(sources[0].id)]})

    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/x-bibtex; charset=utf-8"
    assert response.headers["Content-Disposition"] == 'attachment; filename="references.bib"'

    entries = parse_bibtex_data(response.get_data(as_text=True))
    assert len(entries) == 1
    assert entries[0]["citation_key"] == "b1"
    assert entries[0]["fields"]["title"] == "First Book"


def test_export_sources_multiple_selected_preserves_order_and_omits_unselected(client):
    _create_source("Type: book\nCitation key: s1\nTitle: Source 1\n")
    _create_source("Type: book\nCitation key: s2\nTitle: Source 2\n")
    _create_source("Type: book\nCitation key: s3\nTitle: Source 3\n")
    sources = get_sources()

    response = client.post(
        "/export_sources",
        data={"source_ids": [str(sources[2].id), str(sources[0].id)]},
    )

    assert response.status_code == 200
    entries = parse_bibtex_data(response.get_data(as_text=True))
    assert [entry["citation_key"] for entry in entries] == ["s3", "s1"]


def test_export_sources_mixed_valid_duplicate_malformed_and_nonexistent(client):
    _create_source("Type: article\nCitation key: valid1\nTitle: Valid 1\n")
    _create_source("Type: article\nCitation key: valid2\nTitle: Valid 2\n")
    sources = get_sources()

    response = client.post(
        "/export_sources",
        data={
            "source_ids": [
                "abc",
                str(sources[1].id),
                "999999",
                str(sources[1].id),
                str(sources[0].id),
                "",
            ]
        },
    )

    assert response.status_code == 200
    entries = parse_bibtex_data(response.get_data(as_text=True))
    assert [entry["citation_key"] for entry in entries] == ["valid2", "valid1"]


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"source_ids": ["not-an-id", ""]},
        {"source_ids": ["999999"]},
    ],
)
def test_export_sources_redirects_on_empty_or_invalid_selection(client, payload):
    _create_source("Type: book\nCitation key: keep\nTitle: Keep\n")

    response = client.post("/export_sources", data=payload)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")
