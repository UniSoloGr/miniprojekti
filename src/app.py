from flask import render_template, request, redirect, flash
from repositories.source_repository import get_sources, create_source, delete_source, update_source
from bibtex_parser import parse_bibtex_data, bibtex_entry_to_tuples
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


@app.route("/edit_source/<int:source_id>", methods=["GET", "POST"])
def source_editing(source_id):
    sources = get_sources()
    source = next((s for s in sources if s.id == source_id), None)

    if source is None:
        return "Source not found", 404

    if request.method == "POST":

        if "back" in request.form:
            return redirect("/")

        reference_type = request.form.get("reference_type", "book")
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        year = request.form.get("year", "").strip()
        publisher = request.form.get("publisher", "").strip()
        isbn = request.form.get("isbn", "").strip()

        custom_names = request.form.getlist("custom_field_names[]")
        custom_values = request.form.getlist("custom_field_values[]")

        if not title:
            flash("Title must be filled")
            return render_template("edit_source.html", source=source)

        if not author:
            flash("Author must be filled")
            return render_template("edit_source.html", source=source)

        if not year:
            flash("Year must be filled")
            return render_template("edit_source.html", source=source)

        try:
            year_value = int(year)
            current_year = datetime.now().year

            if year_value > current_year:
                flash("Year cannot be in the future")
                return render_template("edit_source.html", source=source)

            if year_value < 0:
                flash("Year cannot be a negative number")
                return render_template("edit_source.html", source=source)

        except ValueError:
            flash("Year must be a valid number")
            return render_template("edit_source.html", source=source)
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

        update_source(source_id, content)
        return redirect("/")

    return render_template("edit_source.html", source=source)
