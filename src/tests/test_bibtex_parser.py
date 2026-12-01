from bibtex_parser import bibtex_entry_to_tuples, parse_bibtex_data


def test_parses_article_entry():
    data = """@article{einstein1935can,
        author = {Einstein, A. and Podolsky, B. and Rosen, N.},
        title = {Can Quantum-Mechanical Description of Physical Reality Be Considered Complete?},
        journal = {Physical Review},
        year = {1935},
        volume = {47},
        number = {10},
        pages = {777--780},
        doi = {10.1103/PhysRev.47.777}
    }"""

    assert parse_bibtex_data(data) == [
        {
            "entry_type": "article",
            "citation_key": "einstein1935can",
            "fields": {
                "author": "Einstein, A. and Podolsky, B. and Rosen, N.",
                "title": "Can Quantum-Mechanical Description of Physical Reality Be Considered Complete?",
                "journal": "Physical Review",
                "year": "1935",
                "volume": "47",
                "number": "10",
                "pages": "777--780",
                "doi": "10.1103/PhysRev.47.777",
            },
        }
    ]


def test_parses_multiple_entries_and_nested_braces():
    data = """@book{one, title = {An {Important} Book}}
    @article(two, title = "A, quoted title", year = 2024)"""

    assert parse_bibtex_data(data) == [
        {
            "entry_type": "book",
            "citation_key": "one",
            "fields": {"title": "An {Important} Book"},
        },
        {
            "entry_type": "article",
            "citation_key": "two",
            "fields": {"title": "A, quoted title", "year": "2024"},
        },
    ]


def test_converts_entry_to_field_value_tuples():
    entry = {
        "entry_type": "article",
        "citation_key": "sample",
        "fields": {"title": "A Study", "year": "2024"},
    }

    assert bibtex_entry_to_tuples(entry) == [
        ("Type", "article"),
        ("Citation key", "sample"),
        ("title", "A Study"),
        ("year", "2024"),
    ]
