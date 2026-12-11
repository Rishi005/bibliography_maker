"""Canned DOI metadata, used instead of doi.org when TEST_ENV=true.

DOIs under FAKE_PREFIX never reach the network: known ones return the
CSL-JSON below, any other one behaves like a DOI that does not exist.
10.5555 is the prefix Crossref reserves for examples and testing.
"""

from doi import DoiError

FAKE_PREFIX = "10.5555/"

FAKE_DOIS = {
    "10.5555/robot-article": {
        "type": "journal-article",
        "title": "Testing Bibliographies with Robots",
        "author": [
            {"family": "Tester", "given": "Tina"},
            {"family": "Checker", "given": "Carl"},
        ],
        "issued": {"date-parts": [[2020, 5]]},
        "container-title": "Journal of Software Testing",
        "volume": "12",
        "page": "34-56",
    },
    "10.5555/robot-book": {
        "type": "book",
        "title": "A Book About Fake DOIs",
        "author": [{"family": "Bookman", "given": "Bea"}],
        "issued": {"date-parts": [[2019]]},
        "publisher": "Stub Press",
    },
}


def is_fake(doi):
    return doi.startswith(FAKE_PREFIX)


def fake_csl(doi):
    if doi not in FAKE_DOIS:
        raise DoiError("DOI not found")
    return FAKE_DOIS[doi]
