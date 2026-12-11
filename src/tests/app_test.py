import pytest

from repositories.refs_repository import get_reference, get_references

BOOK = {
    "entry_type": "book",
    "citekey": "Martin2008",
    "author": "Robert Martin",
    "title": "Clean Code",
    "year": "2008",
    "publisher": "Prentice Hall",
}

ARTICLE = {
    "entry_type": "article",
    "citekey": "Doe2020",
    "author": "jane Doe",
    "title": "A Study",
    "year": "2020",
    "journal": "Nature",
}


def add(client, data):
    return client.post("/create_reference", data=data)


def test_index_lists_references(client):
    add(client, BOOK)
    response = client.get("/")
    assert response.status_code == 200
    assert b"Clean Code" in response.data


def test_index_rejects_unknown_sort(client):
    assert client.get("/?sort_by=bogus").status_code == 400


def test_index_search_and_type_filter(client):
    add(client, BOOK)
    add(client, ARTICLE)
    response = client.get("/?search=Martin&entry_type=book")
    assert b"Clean Code" in response.data
    assert b"A Study" not in response.data


@pytest.mark.parametrize("term", [
    "Robert",       # start of author
    "ert Mar",      # middle of author
    "Martin",       # end of author
    "Clean",        # start of title
    "lean Co",      # middle of title
    "Martin20",     # start of citekey
    "clean code",   # case-insensitive
])
def test_search_matches_anywhere_in_field(client, term):
    add(client, BOOK)
    add(client, ARTICLE)
    response = client.get("/", query_string={"search": term})
    assert b"Clean Code" in response.data
    assert b"A Study" not in response.data


def test_search_with_no_match_shows_nothing(client):
    add(client, BOOK)
    response = client.get("/?search=Nonexistent")
    assert b"Clean Code" not in response.data


def test_sort_by_author_is_case_insensitive(client):
    add(client, BOOK)
    add(client, ARTICLE)
    titles = [r.title for r in get_references(sort_by="author_asc")]
    assert titles == ["A Study", "Clean Code"]
    titles = [r.title for r in get_references(sort_by="added_desc")]
    assert titles == ["A Study", "Clean Code"]


def test_add_reference_shows_type_chooser_and_form(client):
    assert client.get("/add_reference").status_code == 200
    assert client.get("/add_reference?entry_type=article").status_code == 200
    assert client.get("/add_reference?entry_type=bogus").status_code == 404


def test_create_reference_saves_and_redirects(client):
    response = add(client, BOOK)
    assert response.status_code == 302
    reference = get_reference(1)
    assert reference.citekey == "Martin2008"
    assert reference.publisher == "Prentice Hall"


def test_create_reference_with_missing_field_shows_error(client):
    response = add(client, {**BOOK, "title": "  "})
    assert response.status_code == 400
    assert b"Title is required" in response.data
    assert get_references() == []


def test_create_reference_rejects_unknown_type(client):
    assert add(client, {**BOOK, "entry_type": "bogus"}).status_code == 400


def test_edit_reference(client):
    add(client, BOOK)
    response = client.get("/edit_reference/1")
    assert response.status_code == 200
    assert b"Clean Code" in response.data

    response = client.post("/edit_reference/1",
                           data={**BOOK, "title": "Clean Architecture"})
    assert response.status_code == 302
    assert get_reference(1).title == "Clean Architecture"


def test_edit_reference_with_missing_field_shows_error(client):
    add(client, BOOK)
    response = client.post("/edit_reference/1", data={**BOOK, "author": ""})
    assert response.status_code == 400
    assert get_reference(1).author == "Robert Martin"


def test_edit_unknown_reference_returns_404(client):
    assert client.get("/edit_reference/99").status_code == 404


def test_delete_reference(client):
    add(client, BOOK)
    assert client.get("/delete_reference/1").status_code == 200

    client.post("/delete_reference/1", data={})
    assert get_reference(1) is not None

    client.post("/delete_reference/1", data={"remove": "1"})
    assert get_reference(1) is None


def test_delete_unknown_reference_returns_404(client):
    assert client.get("/delete_reference/99").status_code == 404


def test_bibtex_page_and_download(client):
    add(client, BOOK)
    add(client, ARTICLE)
    assert b"@book{Martin2008," in client.get("/bibtex").data

    response = client.get("/bibtex/download")
    assert response.mimetype == "application/x-bibtex"
    assert "references.bib" in response.headers["Content-Disposition"]
    assert response.data.count(b"\n\n@") == 1


def test_reset_db(client):
    add(client, BOOK)
    assert client.get("/reset_db").status_code == 200
    assert get_references() == []
