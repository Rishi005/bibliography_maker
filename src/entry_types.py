from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    name: str
    label: str
    kind: str = "text"
    required: bool = True


COMMON = [
    Field("citekey", "Citekey"),
    Field("author", "Author"),
    Field("title", "Title"),
    Field("year", "Year", kind="number"),
]

ENTRY_TYPES = {
    "book": {
        "label": "Book",
        "fields": COMMON + [Field("publisher", "Publisher", required=False)],
    },
    "article": {
        "label": "Article",
        "fields": COMMON + [
            Field("journal", "Journal"),
            Field("volume", "Volume", required=False),
            Field("pages", "Pages", required=False),
        ],
    },
    "inproceedings": {
        "label": "Inproceedings",
        "fields": COMMON + [
            Field("booktitle", "Booktitle"),
            Field("editor", "Editor", required=False),
            Field("pages", "Pages", required=False),
            Field("publisher", "Publisher", required=False),
        ],
    },
    "thesis": {
            "label": "Thesis",
            "fields": COMMON + [
                Field("school", "School / Institution"),
                Field("ttype", "Type (e.g., PhD, Master's)", required=False),
            ],
        },
    "misc": {
        "label": "Misc",
        "fields": COMMON + [
            Field("url", "URL"),
            Field("urldate", "Access Date", required=False),
        ],
    },
    "techreport": {
        "label": "Technical Report",
        "fields": COMMON + [
            Field("institution", "Institution"),
            Field("rnumber", "Report Number", required=False),
        ],
    }
}

SUMMARY_FIELDS = {"citekey", "author", "title", "year"}


def fields_for(entry_type):
    return ENTRY_TYPES[entry_type]["fields"]


def detail_fields(reference):
    """(label, value) pairs of the type-specific fields to show in the list."""
    return [
        (f.label, getattr(reference, f.name))
        for f in fields_for(reference.entry_type)
        if f.name not in SUMMARY_FIELDS and getattr(reference, f.name)
    ]