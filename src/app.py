from flask import Response, render_template, request, redirect, flash
from repositories.source_repository import get_sources, create_source, delete_source, delete_sources, update_source
from bibtex_parser import parse_bibtex_data, sources_to_bibtex
from config import app, db
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from markupsafe import Markup, escape

SOURCE_FIELDS = (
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

OPTIONAL_FIELDS = tuple(
    field for field in SOURCE_FIELDS if field not in {"title", "author", "year"}
)

OPTIONAL_FIELDS_BY_TYPE = {
    "book": ("citation_key", "publisher", "isbn"),
    "article": ("citation_key", "journal", "volume", "number", "pages", "doi", "url"),
    "misc": OPTIONAL_FIELDS,
    "inproceedings": ("citation_key", "publisher", "volume", "number", "pages", "doi", "url"),
    "incollection": ("citation_key", "publisher", "volume", "number", "pages", "doi", "url"),
    "phdthesis": ("citation_key", "doi", "url"),
}

REFERENCE_TYPE_LABELS = {
    "book": "Book",
    "article": "Article",
    "misc": "Misc",
    "inproceedings": "Inproceedings",
    "incollection": "Incollection",
    "phdthesis": "PhD thesis",
}

FORM_CUSTOM_FIELDS_BY_TYPE = {
    "inproceedings": ("booktitle", "editor", "series", "address", "month"),
    "incollection": ("booktitle", "editor", "chapter", "series", "address", "month"),
    "phdthesis": ("school", "thesis_type", "address", "month"),
}

BIBTEX_STANDARD_FIELDS = set(SOURCE_FIELDS)


def highlight_search_term(value, search_term):
    text = str(value)
    query = str(search_term or "").casefold()
    if not query:
        return escape(text)

    folded_parts = []
    source_positions = []
    for source_index, character in enumerate(text):
        folded_character = character.casefold()
        folded_parts.append(folded_character)
        source_positions.extend([source_index] * len(folded_character))

    folded_text = "".join(folded_parts)
    matches = []
    position = 0
    while (position := folded_text.find(query, position)) != -1:
        start = source_positions[position]
        end = source_positions[position + len(query) - 1] + 1
        if matches and start < matches[-1][1]:
            position += 1
            continue
        matches.append((start, end))
        position += len(query)

    if not matches:
        return escape(text)

    highlighted = []
    last_end = 0
    for start, end in matches:
        highlighted.extend((
            escape(text[last_end:start]),
            Markup('<mark class="search-highlight">'),
            escape(text[start:end]),
            Markup("</mark>"),
        ))
        last_end = end
    highlighted.append(escape(text[last_end:]))
    return Markup("").join(highlighted)


app.add_template_filter(highlight_search_term, "highlight_search")


@app.route("/")
def index():
    search_name = request.args.get("q", "").strip()
    reference_type = request.args.get("reference_type", "").strip().lower()
    if reference_type and reference_type not in OPTIONAL_FIELDS_BY_TYPE:
        return "Invalid reference type", 400

    sources = get_sources(reference_type or None)
    if search_name:
        query = search_name.casefold()
        sources = [source for source in sources if query in source.content.casefold()]
    return render_template(
        "index.html",
        sources=sources,
        search_name=search_name,
        selected_reference_type=reference_type,
        selected_reference_type_label=REFERENCE_TYPE_LABELS.get(reference_type),
    )

@app.route("/new_source")
def new():
    return render_template("new_source.html")


def invalid_source_form(message):
    flash(message)
    return render_template("new_source.html")


@app.route("/add_source", methods=["POST"])
def add_source():
    reference_type = request.form.get("reference_type", "book")
    if reference_type not in OPTIONAL_FIELDS_BY_TYPE:
        return invalid_source_form("Reference type is not valid")

    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    year = request.form.get("year", "").strip()
    citation_key = request.form.get("citation_key", "").strip()

    custom_names = request.form.getlist("custom_field_names[]")
    custom_values = request.form.getlist("custom_field_values[]")

    if not title:
        return invalid_source_form("Title must be filled")

    if not author:
        return invalid_source_form("Author must be filled")

    if not year:
        return invalid_source_form("Year must be filled")

    if not citation_key:
        return invalid_source_form("Citation key must be filled")

    try:
        year_value = int(year)

        current_year = datetime.now().year

        if year_value > current_year:
            return invalid_source_form("Year cannot be in the future")

        if year_value < 0:
            return invalid_source_form("Year cannot be a negative number")

    except ValueError:
        return invalid_source_form("Year must be a valid number")

    values = {
        "reference_type": reference_type,
        "title": title,
        "author": author,
        "year": year_value,
        "citation_key": citation_key,
    }
    for field in OPTIONAL_FIELDS_BY_TYPE[reference_type]:
        value = request.form.get(field, "").strip()
        if value:
            values[field] = value

    custom_fields = []
    for field in FORM_CUSTOM_FIELDS_BY_TYPE.get(reference_type, ()):
        value = request.form.get(f"type_field_{field}", "").strip()
        if value:
            custom_fields.append((field, value))

    for name, value in zip(custom_names, custom_values):
        if name.strip():
            custom_fields.append((name.strip(), value.strip()))

    try:
        create_source(values, custom_fields)
    except IntegrityError:
        db.session.rollback()
        return invalid_source_form("Citation key must be unique")

    return redirect("/")

@app.route("/import_source", methods=["POST"])
def import_source():
    uploaded_files = [
        file for file in request.files.getlist("bibtex_file")
        if file and file.filename
    ]
    if not uploaded_files:
        flash("No file selected")
        return redirect("/new_source")

    parsed_entries = []
    try:
        for uploaded_file in uploaded_files:
            data = uploaded_file.read().decode("utf-8")
            parsed_entries.extend(parse_bibtex_data(data))
    except (UnicodeDecodeError, ValueError) as error:
        flash(f"Invalid BibTeX file: {error}")
        return redirect("/new_source")

    if not parsed_entries:
        flash("No BibTeX entries found in file")
        return redirect("/new_source")

    parsed_sources = []
    try:
        for entry in parsed_entries:
            entry_type = entry["entry_type"].lower()
            reference_type = entry_type if entry_type in OPTIONAL_FIELDS_BY_TYPE else "misc"
            entry_fields = entry["fields"]
            values = {
                "reference_type": reference_type,
                "citation_key": entry["citation_key"],
            }
            custom_fields = []

            for name, value in entry_fields.items():
                if name == "type" and reference_type == "phdthesis":
                    custom_fields.append(("thesis_type", value))
                    continue
                if name in BIBTEX_STANDARD_FIELDS:
                    if name == "year":
                        try:
                            values[name] = int(value)
                        except ValueError as error:
                            message = f"Invalid year in BibTeX entry {entry['citation_key']}"
                            raise ValueError(message) from error
                    else:
                        values[name] = value
                else:
                    custom_fields.append((name, value))
            parsed_sources.append((values, custom_fields))
    except ValueError as error:
        flash(f"Invalid BibTeX file: {error}")
        return redirect("/new_source")

    for values, custom_fields in parsed_sources:
        try:
            create_source(values, custom_fields)
        except IntegrityError:
            db.session.rollback()
            flash(f"Citation key {values['citation_key']} already exists")
            return redirect("/new_source")

    return redirect("/")


@app.route("/source_removal/<int:source_id>")
def source_removal(source_id):
    sources = get_sources()
    source = next((s for s in sources if s.id == source_id), None)

    if source is None:
        return "Source not found", 404

    return render_template("source_removal.html", source=source)


@app.route("/remove_source/<int:source_id>", methods=["POST"])
def remove_source(source_id):
    if "back" in request.form:
        return redirect("/")

    delete_source(source_id)
    return redirect("/")


def _parse_source_ids(raw_ids: list[str]) -> list[int]:
    """Parse unique integer source IDs from form input, ignoring invalid values."""
    parsed_ids: list[int] = []
    seen: set[int] = set()
    for raw_id in raw_ids:
        try:
            source_id = int(raw_id)
        except (TypeError, ValueError):
            continue
        if source_id not in seen:
            seen.add(source_id)
            parsed_ids.append(source_id)
    return parsed_ids


@app.route("/bulk_source_removal", methods=["POST"])
def bulk_source_removal():
    parsed_ids = _parse_source_ids(request.form.getlist("source_ids"))
    existing_ids = {source.id for source in get_sources()}
    valid_ids = [source_id for source_id in parsed_ids if source_id in existing_ids]

    if not valid_ids:
        return redirect("/")

    return render_template("bulk_source_removal.html", source_ids=valid_ids)


@app.route("/remove_sources", methods=["POST"])
def remove_sources():
    if "back" in request.form:
        return redirect("/")

    source_ids = _parse_source_ids(request.form.getlist("source_ids"))
    if source_ids:
        delete_sources(source_ids)

    return redirect("/")


@app.route("/export_sources", methods=["POST"])
def export_sources():
    parsed_ids = _parse_source_ids(request.form.getlist("source_ids"))
    sources_by_id = {source.id: source for source in get_sources()}
    selected_sources = [
        sources_by_id[source_id]
        for source_id in parsed_ids
        if source_id in sources_by_id
    ]

    if not selected_sources:
        return redirect("/")

    bibtex_content = sources_to_bibtex(selected_sources)
    return Response(
        bibtex_content,
        content_type="application/x-bibtex; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="references.bib"'},
    )

@app.route("/edit_source/<int:source_id>", methods=["GET", "POST"])
def source_editing(source_id):
    sources = get_sources()
    source = next((s for s in sources if s.id == source_id), None)

    if source is None:
        return "Source not found", 404

    if request.method == "POST":
        if "back" in request.form:
            return redirect("/")

        reference_type = request.form.get("reference_type", "").strip()
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = request.form.get("year", "").strip()
        citation_key = request.form.get("citation_key", "").strip()

        if reference_type not in OPTIONAL_FIELDS_BY_TYPE:
            flash("Invalid reference type")
            return render_template("edit_source.html", source=source)

        if not title or not author or not year or not citation_key:
            flash("Title, author, year and citation key must be filled")
            return render_template("edit_source.html", source=source)

        try:
            year_value = int(year)
            if year_value > datetime.now().year:
                flash("Year cannot be in the future")
                return render_template("edit_source.html", source=source)
            if year_value < 0:
                flash("Year cannot be negative")
                return render_template("edit_source.html", source=source)
        except ValueError:
            flash("Year must be a valid number")
            return render_template("edit_source.html", source=source)

        values = {
            "reference_type": reference_type,
            "citation_key": citation_key,
            "title": title,
            "author": author,
            "year": year_value,
        }

        for field in OPTIONAL_FIELDS_BY_TYPE[reference_type]:
            if field != "citation_key":
                values[field] = request.form.get(field, "").strip() or None

        custom_fields = []

        for field in FORM_CUSTOM_FIELDS_BY_TYPE.get(reference_type, ()):
            value = request.form.get(f"type_field_{field}", "").strip()
            if value:
                custom_fields.append((field, value))

        custom_names = request.form.getlist("custom_field_names[]")
        custom_values = request.form.getlist("custom_field_values[]")

        for name, value in zip(custom_names, custom_values):
            name = name.strip()
            value = value.strip()
            if name and value:
                custom_fields.append((name, value))

        try:
            update_source(source_id, values, custom_fields)
            flash("Reference updated successfully")
            return redirect("/")
        except IntegrityError:
            db.session.rollback()
            flash("Citation key already exists")
            return render_template("edit_source.html", source=source)

    return render_template("edit_source.html", source=source)
