CREATE TABLE Sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reference_type TEXT NOT NULL,
    citation_key TEXT UNIQUE,
    title TEXT,
    author TEXT,
    year INTEGER,
    publisher TEXT,
    isbn TEXT,
    journal TEXT,
    volume TEXT,
    number TEXT,
    pages TEXT,
    doi TEXT,
    url TEXT
);

CREATE TABLE SourceCustomFields (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id INTEGER NOT NULL,
    field_name TEXT NOT NULL,
    field_value TEXT NOT NULL,
    FOREIGN KEY (source_id) REFERENCES Sources(id)
        ON DELETE CASCADE
);