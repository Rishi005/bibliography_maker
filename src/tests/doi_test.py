from unittest.mock import Mock, patch

import pytest
import requests

from doi import DoiError, csl_to_values, fetch_csl, normalize_doi, unique_citekey

ARTICLE_CSL = {
    "type": "journal-article",
    "title": "A Method for Obtaining Digital Signatures",
    "author": [
        {"family": "Rivest", "given": "R. L."},
        {"family": "Shamir", "given": "A."},
    ],
    "issued": {"date-parts": [[1978, 2]]},
    "container-title": "Communications of the ACM",
    "volume": "21",
    "page": "120-126",
    "publisher": "ACM",
}

BOOK_CSL = {
    "type": "book",
    "title": ["The Art of Computer Programming"],
    "author": [{"family": "Knuth", "given": "Donald"}],
    "issued": {"date-parts": [[1968]]},
    "publisher": "Addison-Wesley",
}

PROCEEDINGS_CSL = {
    "type": "paper-conference",
    "title": "Some Talk",
    "author": [{"family": "van der Berg", "given": "Anna"}],
    "issued": {"date-parts": [[2021, 6, 1]]},
    "container-title": ["Proceedings of Something"],
    "editor": [{"family": "Smith", "given": "John"}],
    "page": "1-10",
}


def mock_response(status=200, json_data=None, json_error=None):
    resp = Mock()
    resp.status_code = status
    resp.ok = 200 <= status < 400
    if json_error:
        resp.json.side_effect = json_error
    else:
        resp.json.return_value = json_data
    return resp


@pytest.mark.parametrize("raw", [
    "10.1145/359340.359342",
    "  10.1145/359340.359342 ",
    "https://doi.org/10.1145/359340.359342",
    "http://dx.doi.org/10.1145/359340.359342",
    "doi:10.1145/359340.359342",
    "DOI:10.1145/359340.359342",
])
def test_normalize_doi_accepts_common_forms(raw):
    assert normalize_doi(raw) == "10.1145/359340.359342"


@pytest.mark.parametrize("raw", ["", None, "hello", "10.1/x", "https://example.com"])
def test_normalize_doi_rejects_invalid(raw):
    with pytest.raises(DoiError):
        normalize_doi(raw)


def test_fetch_csl_sends_content_negotiation_header():
    with patch("doi.requests.get",
               return_value=mock_response(json_data=ARTICLE_CSL)) as get:
        assert fetch_csl("10.1145/359340.359342") == ARTICLE_CSL
    url = get.call_args.args[0]
    kwargs = get.call_args.kwargs
    assert url == "https://doi.org/10.1145/359340.359342"
    assert kwargs["headers"]["Accept"] == "application/vnd.citationstyles.csl+json"
    assert kwargs["timeout"]


def test_fetch_csl_not_found():
    with patch("doi.requests.get", return_value=mock_response(404)):
        with pytest.raises(DoiError, match="not found"):
            fetch_csl("10.1234/missing")


def test_fetch_csl_server_error():
    with patch("doi.requests.get", return_value=mock_response(503)):
        with pytest.raises(DoiError, match="503"):
            fetch_csl("10.1234/x")


def test_fetch_csl_network_error():
    with patch("doi.requests.get", side_effect=requests.ConnectionError()):
        with pytest.raises(DoiError, match="reach"):
            fetch_csl("10.1234/x")


def test_fetch_csl_invalid_json():
    with patch("doi.requests.get",
               return_value=mock_response(json_error=ValueError())):
        with pytest.raises(DoiError, match="unexpected"):
            fetch_csl("10.1234/x")


def test_csl_to_values_article():
    entry_type, values = csl_to_values(ARTICLE_CSL)
    assert entry_type == "article"
    assert values["citekey"] == "Rivest1978"
    assert values["author"] == "Rivest, R. L. and Shamir, A."
    assert values["title"] == "A Method for Obtaining Digital Signatures"
    assert values["year"] == 1978
    assert values["journal"] == "Communications of the ACM"
    assert values["volume"] == "21"
    assert values["pages"] == "120-126"


def test_csl_to_values_book_with_list_title():
    entry_type, values = csl_to_values(BOOK_CSL)
    assert entry_type == "book"
    assert values["title"] == "The Art of Computer Programming"
    assert values["publisher"] == "Addison-Wesley"
    assert values["citekey"] == "Knuth1968"


def test_csl_to_values_inproceedings():
    entry_type, values = csl_to_values(PROCEEDINGS_CSL)
    assert entry_type == "inproceedings"
    assert values["booktitle"] == "Proceedings of Something"
    assert values["editor"] == "Smith, John"
    assert values["citekey"] == "vanderBerg2021"


def test_csl_to_values_handles_missing_data():
    entry_type, values = csl_to_values({"type": "dataset"})
    assert entry_type == "article"
    assert values["citekey"] == "Ref"
    assert values["author"] is None
    assert values["title"] is None
    assert values["year"] is None


def test_csl_to_values_literal_author_and_fallback_date():
    _, values = csl_to_values({
        "author": [{"literal": "World Health Organization"}],
        "published-online": {"date-parts": [[2020]]},
    })
    assert values["author"] == "World Health Organization"
    assert values["year"] == 2020
    assert values["citekey"] == "WorldHealthOrganization2020"


def test_unique_citekey():
    taken = {"Knuth1968", "Knuth1968a"}
    assert unique_citekey("Smith2000", taken.__contains__) == "Smith2000"
    assert unique_citekey("Knuth1968", taken.__contains__) == "Knuth1968b"


def test_unique_citekey_after_alphabet():
    taken = {"K"} | {"K" + c for c in "abcdefghijklmnopqrstuvwxyz"} | {"K_2"}
    assert unique_citekey("K", taken.__contains__) == "K_3"


# --- route ---

def test_import_doi_prefills_form(client):
    with patch("doi.requests.get", return_value=mock_response(json_data=ARTICLE_CSL)):
        response = client.post("/import_doi", data={"doi": "10.1145/359340.359342"})
    assert response.status_code == 200
    html = response.data.decode()
    assert 'name="entry_type" value="article"' in html
    assert 'value="Rivest1978"' in html
    assert "Communications of the ACM" in html
    assert 'action="/create_reference"' in html


def test_import_doi_avoids_existing_citekey(client):
    client.post("/create_reference", data={
        "entry_type": "book", "citekey": "Knuth1968", "author": "Knuth",
        "title": "Something", "year": "1968",
    })
    with patch("doi.requests.get", return_value=mock_response(json_data=BOOK_CSL)):
        response = client.post("/import_doi", data={"doi": "10.1000/book"})
    assert 'value="Knuth1968a"' in response.data.decode()


def test_import_doi_invalid_shows_error(client):
    with patch("doi.requests.get") as get:
        response = client.post("/import_doi", data={"doi": "not a doi"})
    get.assert_not_called()
    assert response.status_code == 400
    assert b"does not look like a DOI" in response.data
    assert b"not a doi" in response.data


def test_import_doi_not_found_shows_error(client):
    with patch("doi.requests.get", return_value=mock_response(404)):
        response = client.post("/import_doi", data={"doi": "10.1234/missing"})
    assert response.status_code == 400
    assert b"DOI not found" in response.data


def test_choose_type_page_has_doi_form(client):
    assert b'action="/import_doi"' in client.get("/add_reference").data


# --- fake DOIs used by the Robot tests (TEST_ENV=true) ---

def test_fake_doi_is_served_without_network(client):
    with patch("doi.requests.get") as get:
        response = client.post("/import_doi", data={"doi": "10.5555/robot-article"})
    get.assert_not_called()
    assert response.status_code == 200
    assert 'value="Tester2020"' in response.data.decode()


def test_unknown_fake_doi_is_not_found_without_network(client):
    with patch("doi.requests.get") as get:
        response = client.post("/import_doi", data={"doi": "10.5555/nope"})
    get.assert_not_called()
    assert response.status_code == 400
    assert b"DOI not found" in response.data


def test_fake_dois_are_ignored_outside_test_env(client):
    with patch("app.test_env", False), \
         patch("doi.requests.get",
               return_value=mock_response(json_data=BOOK_CSL)) as get:
        response = client.post("/import_doi", data={"doi": "10.5555/robot-article"})
    get.assert_called_once()
    assert 'value="Knuth1968"' in response.data.decode()
