import re

import pytest

from app import REFERENCES_PER_PAGE
from repositories.refs_repository import get_references_page


def add_books(client, count, start=1, author="Page Author"):
    for i in range(start, start + count):
        client.post("/create_reference", data={
            "entry_type": "book",
            "citekey": f"Ref{i:03d}",
            "author": author,
            "title": f"Book {i:03d}",
            "year": "2020",
        })


def add_articles(client, count):
    for i in range(1, count + 1):
        client.post("/create_reference", data={
            "entry_type": "article",
            "citekey": f"Art{i:03d}",
            "author": "Article Author",
            "title": f"Article {i:03d}",
            "year": "2021",
            "journal": "Nature",
        })


def citekeys(response):
    return re.findall(r'class="citekey">([^<]+)<', response.data.decode())


# --- route ---

def test_page_size_is_ten():
    assert REFERENCES_PER_PAGE == 10


def test_empty_list_is_a_single_page_without_navigation(client):
    response = client.get("/")
    assert response.status_code == 200
    assert citekeys(response) == []
    assert b">Next<" not in response.data
    assert b">Previous<" not in response.data


def test_exactly_ten_references_fit_on_one_page(client):
    add_books(client, 10)
    response = client.get("/")
    assert len(citekeys(response)) == 10
    assert b">Next<" not in response.data
    assert client.get("/?page=2").status_code == 404


def test_eleventh_reference_goes_to_page_two(client):
    add_books(client, 11)

    first = client.get("/?page=1")
    assert citekeys(first) == [f"Ref{i:03d}" for i in range(1, 11)]
    assert b"Page 1 of 2" in first.data
    assert b">Next<" in first.data
    assert b">Previous<" not in first.data

    second = client.get("/?page=2")
    assert second.status_code == 200
    assert citekeys(second) == ["Ref011"]
    assert b"Page 2 of 2" in second.data
    assert b">Previous<" in second.data
    assert b">Next<" not in second.data


def test_middle_page_has_both_links(client):
    add_books(client, 25)
    response = client.get("/?page=2")
    assert citekeys(response) == [f"Ref{i:03d}" for i in range(11, 21)]
    assert b"Page 2 of 3" in response.data
    assert b">Previous<" in response.data
    assert b">Next<" in response.data


def test_no_page_parameter_means_first_page(client):
    add_books(client, 11)
    assert citekeys(client.get("/")) == citekeys(client.get("/?page=1"))


@pytest.mark.parametrize("page", ["abc", "1.5", ""])
def test_non_numeric_page_is_rejected(client, page):
    assert client.get(f"/?page={page}").status_code == 400


@pytest.mark.parametrize("page", ["0", "-1"])
def test_page_below_one_is_rejected(client, page):
    assert client.get(f"/?page={page}").status_code == 400


def test_page_past_the_end_is_not_found(client):
    add_books(client, 11)
    assert client.get("/?page=3").status_code == 404
    assert client.get("/?page=999").status_code == 404


def test_paging_respects_newest_first_sort(client):
    add_books(client, 11)
    assert citekeys(client.get("/?sort_by=added_desc&page=2")) == ["Ref001"]


def test_paging_counts_only_filtered_type(client):
    add_books(client, 12)
    add_articles(client, 3)

    articles = client.get("/?entry_type=article")
    assert citekeys(articles) == ["Art001", "Art002", "Art003"]
    assert b">Next<" not in articles.data
    assert client.get("/?entry_type=article&page=2").status_code == 404

    books_page_2 = client.get("/?entry_type=book&page=2")
    assert citekeys(books_page_2) == ["Ref011", "Ref012"]


def test_paging_counts_only_search_matches(client):
    add_books(client, 12, author="Jane Smith")
    add_books(client, 5, start=13, author="John Doe")

    first = client.get("/?search=Smith")
    assert len(citekeys(first)) == 10
    assert b"Page 1 of 2" in first.data

    second = client.get("/?search=Smith&page=2")
    assert citekeys(second) == ["Ref011", "Ref012"]


def test_page_links_keep_filter_and_sort(client):
    add_books(client, 12)
    html = client.get("/?entry_type=book&sort_by=added_desc").data.decode()
    next_link = re.search(r'href="([^"]*)">Next<', html).group(1)
    assert "page=2" in next_link
    assert "entry_type=book" in next_link
    assert "sort_by=added_desc" in next_link


# --- repository ---

def test_get_references_page_returns_slice_and_total(client):
    add_books(client, 7)
    refs, total = get_references_page(page=2, page_size=3)
    assert total == 7
    assert [r.citekey for r in refs] == ["Ref004", "Ref005", "Ref006"]

    refs, total = get_references_page(page=3, page_size=3)
    assert [r.citekey for r in refs] == ["Ref007"]


def test_get_references_page_past_end_is_empty(client):
    add_books(client, 2)
    refs, total = get_references_page(page=5, page_size=10)
    assert refs == []
    assert total == 2


@pytest.mark.parametrize("page, page_size", [(0, 10), (-1, 10), (1, 0), (1, -5)])
def test_get_references_page_rejects_non_positive(client, page, page_size):
    with pytest.raises(ValueError):
        get_references_page(page=page, page_size=page_size)


def test_get_references_page_rejects_unknown_sort(client):
    with pytest.raises(ValueError):
        get_references_page(page=1, page_size=10, sort_by="bogus")
