from sqlalchemy import text

from config import db
from entities.reference import Reference

ALL_COLUMNS = ("id, citekey, entry_type, author, title, year, "
               "publisher, journal, volume, pages, booktitle, editor,"
               "url, urldate, school, type, institution, number")

REFERENCE_SORTS = {
    "added_asc": ("Time added (oldest first)", "id ASC"),
    "added_desc": ("Time added (newest first)", "id DESC"),
    "author_asc": ("Author (A to Z)", "author COLLATE NOCASE ASC, id ASC"),
    "author_desc": ("Author (Z to A)", "author COLLATE NOCASE DESC, id ASC"),
}


def _reference_filter(search=None, entry_type=None):
    sql = " FROM refs WHERE 1=1"
    params = {}
    if search:
        sql += (
            " AND (author LIKE :search OR title LIKE :search "
            "OR citekey LIKE :search)"
        )
        params["search"] = f"%{search}%"
    if entry_type:
        sql += " AND entry_type = :entry_type"
        params["entry_type"] = entry_type
    return sql, params


def _validate_sort(sort_by):
    if sort_by not in REFERENCE_SORTS:
        raise ValueError(f"Unsupported reference sort: {sort_by}")


def get_references(search=None, entry_type=None, sort_by="added_asc"):
    _validate_sort(sort_by)
    filters, params = _reference_filter(search, entry_type)
    sql = f"SELECT {ALL_COLUMNS}{filters} ORDER BY {REFERENCE_SORTS[sort_by][1]}"
    rows = db.session.execute(text(sql), params).fetchall()
    return [Reference(**row._mapping) for row in rows]


def get_references_page(
    page, page_size, search=None, entry_type=None, sort_by="added_asc"
):
    if page < 1 or page_size < 1:
        raise ValueError("Page and page size must be positive")
    _validate_sort(sort_by)

    filters, params = _reference_filter(search, entry_type)
    total = db.session.execute(
        text(f"SELECT COUNT(*){filters}"), params
    ).scalar_one()
    page_params = {
        **params,
        "limit": page_size,
        "offset": (page - 1) * page_size,
    }
    rows = db.session.execute(
        text(
            f"SELECT {ALL_COLUMNS}{filters} "
            f"ORDER BY {REFERENCE_SORTS[sort_by][1]} "
            "LIMIT :limit OFFSET :offset"
        ),
        page_params,
    ).fetchall()
    return [Reference(**row._mapping) for row in rows], total


def get_reference(refs_id):
    row = db.session.execute(
        text(f"SELECT {ALL_COLUMNS} FROM refs WHERE id = :id"), {"id": refs_id}
    ).fetchone()
    return Reference(**row._mapping) if row else None


def citekey_exists(citekey):
    row = db.session.execute(
        text("SELECT 1 FROM refs WHERE citekey = :citekey"), {"citekey": citekey}
    ).fetchone()
    return row is not None


def create_reference(entry_type, values):
    columns = ["entry_type"] + list(values.keys())
    placeholders = ", ".join(f":{c}" for c in columns)
    db.session.execute(
        text(f"INSERT INTO refs ({', '.join(columns)}) VALUES ({placeholders})"),
        {"entry_type": entry_type, **values},
    )
    db.session.commit()


def update_reference(refs_id, values):
    assignments = ", ".join(f"{c} = :{c}" for c in values.keys())
    db.session.execute(
        text(f"UPDATE refs SET {assignments} WHERE id = :id"),
        {**values, "id": refs_id},
    )
    db.session.commit()

def delete_reference(refs_id):
    db.session.execute(
        text("DELETE FROM refs WHERE id = :id"),
        {"id": refs_id},
    )
    db.session.commit()