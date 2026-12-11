from config import db
from sqlalchemy import bindparam, text

from entities.source import Source

SOURCE_COLUMNS = (
    "reference_type",
    "citation_key",
    "title",
    "author",
    "year",
    "publisher",
    "isbn",
    "journal",
    "volume",
    "number",
    "pages",
    "doi",
    "url",
)


def get_sources(reference_type=None):
    columns = ", ".join(SOURCE_COLUMNS)
    query = f"SELECT id, {columns} FROM Sources"
    parameters = {}
    if reference_type is not None:
        query += " WHERE reference_type = :reference_type"
        parameters["reference_type"] = reference_type
    rows = db.session.execute(text(query), parameters).mappings().all()
    custom_fields = {}

    for row in db.session.execute(
        text("SELECT source_id, field_name, field_value FROM SourceCustomFields ORDER BY id")
    ):
        custom_fields.setdefault(row.source_id, []).append((row.field_name, row.field_value))

    sources = []
    for row in rows:
        values = {column: row[column] for column in SOURCE_COLUMNS}
        sources.append(Source(row["id"], values, custom_fields.get(row["id"], ())))
    return sources


def create_source(values, custom_fields=()):
    values = {column: values.get(column) for column in SOURCE_COLUMNS}
    columns = ", ".join(SOURCE_COLUMNS)
    parameters = ", ".join(f":{column}" for column in SOURCE_COLUMNS)
    result = db.session.execute(
        text(f"INSERT INTO Sources ({columns}) VALUES ({parameters})"),
        values,
    )
    source_id = result.lastrowid

    if custom_fields:
        db.session.execute(
            text(
                "INSERT INTO SourceCustomFields (source_id, field_name, field_value) "
                "VALUES (:source_id, :field_name, :field_value)"
            ),
            [
                {"source_id": source_id, "field_name": name, "field_value": value}
                for name, value in custom_fields
            ],
        )

    db.session.commit()


def delete_source(source_id):
    sql = text("DELETE FROM Sources WHERE id = :id")
    db.session.execute(sql, {"id": source_id})
    db.session.commit()

def delete_sources(source_ids: list[int]) -> None:
    """Delete all sources matching the given IDs in a single transaction."""
    if not source_ids:
        return
    sql = text("DELETE FROM Sources WHERE id IN :ids").bindparams(
        bindparam("ids", expanding=True)
    )
    db.session.execute(sql, {"ids": list(source_ids)})
    db.session.commit()


def update_source(source_id, values, custom_fields=()):
    values = {column: values.get(column) for column in SOURCE_COLUMNS}

    assignments = ", ".join(
        f"{column} = :{column}" for column in SOURCE_COLUMNS
    )

    db.session.execute(
        text(f"UPDATE Sources SET {assignments} WHERE id = :id"),
        {**values, "id": source_id},
    )

    db.session.execute(
        text("DELETE FROM SourceCustomFields WHERE source_id = :id"),
        {"id": source_id},
    )

    if custom_fields:
        db.session.execute(
            text(
                "INSERT INTO SourceCustomFields "
                "(source_id, field_name, field_value) "
                "VALUES (:source_id, :field_name, :field_value)"
            ),
            [
                {
                    "source_id": source_id,
                    "field_name": name,
                    "field_value": value,
                }
                for name, value in custom_fields
            ],
        )

    db.session.commit()
