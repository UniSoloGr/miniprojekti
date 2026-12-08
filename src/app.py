from flask import Response, render_template, request, redirect, flash
from repositories.source_repository import get_sources, create_source, delete_source, delete_sources
from bibtex_parser import parse_bibtex_data, bibtex_entry_to_tuples, sources_to_bibtex
from config import app
from datetime import datetime
from entities.source import Source

@app.route("/")
def index():
    search_name = request.args.get("q", "").strip()
    sources = get_sources()
    if search_name:
        query = search_name.casefold()
        sources = [source for source in sources if query in source.content.casefold()]
    return render_template("index.html", sources=sources, search_name=search_name)

@app.route("/sources")
def source_view():
    sources = get_sources()
    return render_template("source_view.html", sources=sources)

@app.route("/new_source")
def new():
    return render_template("new_source.html")


def invalid_source_form(message):
    flash(message)
    return render_template("new_source.html")


@app.route("/add_source", methods=["POST"])
def add_source():
    reference_type = request.form.get("reference_type", "book")
    title = request.form.get("title", "").strip()
    author = request.form.get("author", "").strip()
    year = request.form.get("year", "").strip()
    publisher = request.form.get("publisher", "").strip()
    isbn = request.form.get("isbn", "").strip()

    custom_names = request.form.getlist("custom_field_names[]")
    custom_values = request.form.getlist("custom_field_values[]")

    if not title:
        return invalid_source_form("Title must be filled")

    if not author:
        return invalid_source_form("Author must be filled")

    if not year:
        return invalid_source_form("Year must be filled")

    try:
        year_value = int(year)

        current_year = datetime.now().year

        if year_value > current_year:
            return invalid_source_form("Year cannot be in the future")

        if year_value < 0:
            return invalid_source_form("Year cannot be a negative number")

    except ValueError:
        return invalid_source_form("Year must be a valid number")
    
    # Temporary representation
    content = (
        f"Type: {reference_type}\n"
        f"Title: {title}\n"
        f"Author: {author}\n"
        f"Year: {year}\n"
        f"Publisher: {publisher}\n"
        f"ISBN: {isbn}\n"
    )

    for name, value in zip(custom_names, custom_values):
        if name.strip():
            content += f"{name.strip()}: {value.strip()}\n"

    create_source(content)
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

    for entry in parsed_entries:
        fields = bibtex_entry_to_tuples(entry)
        create_source(Source.format_content(fields))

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
