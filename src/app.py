from flask import render_template, request, redirect, flash
from repositories.source_repository import get_sources, create_source, delete_source
from file_explorer import select_file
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
    return _render_new_source(request.form)


def _render_new_source(form_data):
    custom_fields = zip(
        form_data.getlist("custom_field_names[]"),
        form_data.getlist("custom_field_values[]"),
    )
    return render_template(
        "new_source.html",
        form_data=form_data,
        custom_fields=custom_fields,
    )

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
        flash("Title has to be filled")
        return _render_new_source(request.form)

    if not author:
        flash("Author has to be filled")
        return _render_new_source(request.form)

    if not year:
        flash("Year has to be filled")
        return _render_new_source(request.form)

    try:
        year_value = int(year)

        current_year = datetime.now().year

        if year_value > current_year:
            flash("Year cannot be in the future")
            return _render_new_source(request.form)

        if year_value < 0:
            flash("Year cannot be a negative number")
            return _render_new_source(request.form)

    except ValueError:
        flash("Year must be a valid number")
        return _render_new_source(request.form)
    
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
    file_path = select_file()
    if not file_path:
        return redirect("/")

    with open(file_path, encoding="utf-8") as file:
        data = file.read()
    parsed_data = parse_bibtex_data(data)
    for entry in parsed_data:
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
