from flask import Response, abort, jsonify, redirect, render_template, request

from bibtex import references_for_download, to_bibtex
from config import app, test_env
from db_helper import reset_db
from doi import DoiError, csl_to_values, fetch_csl, normalize_doi, unique_citekey
from entry_types import ENTRY_TYPES, detail_fields, fields_for
from fake_dois import fake_csl, is_fake
from repositories.refs_repository import (
    REFERENCE_SORTS,
    citekey_exists,
    delete_reference,
    get_reference,
    get_references,
    get_references_page,
)
from repositories.refs_repository import (
    create_reference as save_reference,
)
from repositories.refs_repository import (
    update_reference as save_update,
)

app.jinja_env.globals["detail_fields"] = detail_fields
REFERENCES_PER_PAGE = 10


def read_form(entry_type):
    return {
        f.name: (request.form.get(f.name, "").strip() or None)
        for f in fields_for(entry_type)
    }


def validate(fields, values):
    return [f"{f.label} is required" for f in fields
            if f.required and not values.get(f.name)]


def render_form(entry_type, action, values, reference=None, errors=None, status=200):
    return render_template(
        "form.html",
        entry_type=entry_type,
        fields=fields_for(entry_type),
        action=action,
        values=values,
        reference=reference,
        errors=errors or [],
    ), status


@app.route("/")
def index():
    search_query = request.args.get("search", "").strip() or None
    type_filter = request.args.get("entry_type", "").strip() or None
    sort_by = request.args.get("sort_by", "added_asc")
    if sort_by not in REFERENCE_SORTS:
        abort(400)

    try:
        page = int(request.args.get("page", "1"))
    except ValueError:
        abort(400)
    if page < 1:
        abort(400)

    references, total_references = get_references_page(
        page=page,
        page_size=REFERENCES_PER_PAGE,
        search=search_query,
        entry_type=type_filter,
        sort_by=sort_by,
    )
    total_pages = max(
        1, (total_references + REFERENCES_PER_PAGE - 1) // REFERENCES_PER_PAGE
    )
    if page > total_pages:
        abort(404)

    return render_template("index.html",
        references=references,
        search=search_query or "".capitalize(),
        selected_type=type_filter or "",
        entry_types=ENTRY_TYPES,
        sort_by=sort_by,
        current_page=page,
        total_pages=total_pages,
        sort_options=[
            (value, label) for value, (label, _) in REFERENCE_SORTS.items()
        ])


@app.route("/add_reference")
def add_reference():
    entry_type = request.args.get("entry_type")
    if entry_type is None:
        return render_template("choose_type.html", entry_types=ENTRY_TYPES)
    if entry_type not in ENTRY_TYPES:
        abort(404)
    values = {f.name: None for f in fields_for(entry_type)}
    return render_form(entry_type, "/create_reference", values)


def lookup_csl(doi):
    if test_env and is_fake(doi):
        return fake_csl(doi)
    return fetch_csl(doi)


@app.route("/import_doi", methods=["POST"])
def import_doi():
    doi_input = request.form.get("doi", "")
    try:
        entry_type, fetched = csl_to_values(lookup_csl(normalize_doi(doi_input)))
    except DoiError as e:
        return render_template("choose_type.html", entry_types=ENTRY_TYPES,
            doi=doi_input, doi_error=str(e)), 400
    fetched["citekey"] = unique_citekey(fetched["citekey"], citekey_exists)
    values = {f.name: fetched.get(f.name) for f in fields_for(entry_type)}
    return render_form(entry_type, "/create_reference", values)


@app.route("/create_reference", methods=["POST"])
def create_reference():
    entry_type = request.form.get("entry_type")
    if entry_type not in ENTRY_TYPES:
        abort(400)
    values = read_form(entry_type)
    errors = validate(fields_for(entry_type), values)
    if errors:
        return render_form(entry_type, "/create_reference", values,
                errors=errors, status=400)
    save_reference(entry_type, values)
    return redirect("/")


@app.route("/edit_reference/<int:refs_id>", methods=["GET", "POST"])
def edit_reference(refs_id):
    reference = get_reference(refs_id)
    if reference is None:
        abort(404)
    entry_type = reference.entry_type
    action = f"/edit_reference/{refs_id}"

    if request.method == "POST":
        values = read_form(entry_type)
        errors = validate(fields_for(entry_type), values)
        if errors:
            return render_form(entry_type, action, values,
                reference=reference, errors=errors, status=400)
        save_update(refs_id, values)
        return redirect("/")

    values = {f.name: getattr(reference, f.name)
              for f in fields_for(entry_type)}
    return render_form(entry_type, action, values, reference=reference)

@app.route("/delete_reference/<int:refs_id>",methods=["GET", "POST"])
def remove_reference(refs_id):
    if request.method=="POST":
        if "remove" in request.form:
            delete_reference(refs_id)
        return redirect("/")

    reference=get_reference(refs_id)
    if reference is None:
        abort(404)
    return render_template("delete_reference.html",reference=reference)

@app.route("/bibtex")
def bibtex():
    entries = [{"id": reference.id, "text": to_bibtex(reference)}
        for reference in get_references()]
    return render_template("bibtex.html", entries=entries)

@app.route("/bibtex/download")
def download_bibtex():
    selected_ids = (
        request.args.getlist("reference_ids")
        if "selection" in request.args
        else None
    )
    references = references_for_download(get_references(), selected_ids)

    content = "\n\n".join(
        to_bibtex(reference) for reference in references
    )
    return Response(
        content,
        mimetype="application/x-bibtex",
        headers={"Content-Disposition": 'attachment; filename="references.bib"'},
    )


if test_env:
    @app.route("/reset_db")
    def reset_database():
        reset_db()
        return jsonify({"message": "db reset"})