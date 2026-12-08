"""Look up reference metadata for a DOI via doi.org content negotiation."""

import re

import requests

CSL_ACCEPT = "application/vnd.citationstyles.csl+json"

CSL_TO_ENTRY_TYPE = {
    "journal-article": "article",
    "article": "article",
    "article-journal": "article",
    "book": "book",
    "monograph": "book",
    "paper-conference": "inproceedings",
    "proceedings-article": "inproceedings",
}

DOI_PREFIXES = ("https://doi.org/", "http://doi.org/", "https://dx.doi.org/",
                "http://dx.doi.org/", "doi.org/", "doi:")


class DoiError(Exception):
    pass


def normalize_doi(raw):
    doi = (raw or "").strip()
    for prefix in DOI_PREFIXES:
        if doi.lower().startswith(prefix):
            doi = doi[len(prefix):].strip()
            break
    if not re.match(r"^10\.\d{4,}/\S+$", doi):
        raise DoiError("That does not look like a DOI (e.g. 10.1145/359576.359579)")
    return doi


def fetch_csl(doi):
    try:
        resp = requests.get(
            f"https://doi.org/{doi}",
            headers={"Accept": CSL_ACCEPT},
            timeout=10,
        )
    except requests.RequestException as e:
        raise DoiError("Could not reach doi.org, try again later") from e
    if resp.status_code == 404:
        raise DoiError("DOI not found")
    if not resp.ok:
        raise DoiError(f"DOI lookup failed ({resp.status_code})")
    try:
        return resp.json()
    except ValueError as e:
        raise DoiError("doi.org returned an unexpected response") from e


def _first(value):
    """Some registrars return lists, others plain strings."""
    if isinstance(value, list):
        return value[0] if value else None
    return value or None


def _names(people):
    names = []
    for person in people or []:
        family, given = person.get("family"), person.get("given")
        if family and given:
            names.append(f"{family}, {given}")
        elif family or person.get("literal") or person.get("name"):
            names.append(family or person.get("literal") or person.get("name"))
    return " and ".join(names) or None


def _year(csl):
    for key in ("issued", "published-print", "published-online", "created"):
        parts = (csl.get(key) or {}).get("date-parts") or [[]]
        if parts and parts[0] and parts[0][0]:
            return int(parts[0][0])
    return None


def _citekey(csl, year):
    authors = csl.get("author") or [{}]
    family = authors[0].get("family") or authors[0].get("literal") or "Ref"
    family = re.sub(r"[^A-Za-z0-9]", "", family) or "Ref"
    return f"{family}{year or ''}"


def csl_to_values(csl):
    """Map CSL-JSON to (entry_type, values keyed by our field names)."""
    entry_type = CSL_TO_ENTRY_TYPE.get(csl.get("type"), "article")
    year = _year(csl)
    container = _first(csl.get("container-title"))
    values = {
        "citekey": _citekey(csl, year),
        "author": _names(csl.get("author")),
        "title": _first(csl.get("title")),
        "year": year,
        "publisher": csl.get("publisher"),
        "journal": container,
        "booktitle": container,
        "volume": csl.get("volume"),
        "pages": csl.get("page"),
        "editor": _names(csl.get("editor")),
    }
    return entry_type, values


def unique_citekey(base, exists):
    """Append a, b, c... to base until exists(citekey) is False."""
    if not exists(base):
        return base
    for suffix in "abcdefghijklmnopqrstuvwxyz":
        if not exists(base + suffix):
            return base + suffix
    n = 2
    while exists(f"{base}_{n}"):
        n += 1
    return f"{base}_{n}"
