import unittest

from entities.reference import Reference
from entry_types import COMMON, ENTRY_TYPES, detail_fields, fields_for


def names(fields):
    return [f.name for f in fields]


class TestFieldsFor(unittest.TestCase):
    def test_book_fields(self):
        self.assertEqual(
            names(fields_for("book")),
            ["citekey", "author", "title", "year", "publisher"],
        )

    def test_article_fields(self):
        self.assertEqual(
            names(fields_for("article")),
            ["citekey", "author", "title", "year", "journal", "volume", "pages"],
        )

    def test_inproceedings_fields(self):
        self.assertEqual(
            names(fields_for("inproceedings")),
            ["citekey", "author", "title", "year",
             "booktitle", "editor", "pages", "publisher"],
        )

    def test_unknown_type_raises_key_error(self):
        with self.assertRaises(KeyError):
            fields_for("unknown_type")


class TestEntryTypeSchema(unittest.TestCase):
    def test_every_type_starts_with_common_fields(self):
        for entry_type in ENTRY_TYPES:
            with self.subTest(entry_type=entry_type):
                self.assertEqual(
                    fields_for(entry_type)[:len(COMMON)], COMMON
                )

    def test_every_type_has_a_label(self):
        for entry_type, spec in ENTRY_TYPES.items():
            with self.subTest(entry_type=entry_type):
                self.assertTrue(spec["label"])

    def test_field_names_are_unique_within_type(self):
        for entry_type in ENTRY_TYPES:
            with self.subTest(entry_type=entry_type):
                field_names = names(fields_for(entry_type))
                self.assertEqual(len(field_names), len(set(field_names)))

    def test_year_is_a_number_field(self):
        year = next(f for f in COMMON if f.name == "year")
        self.assertEqual(year.kind, "number")

    def test_required_fields_per_type(self):
        expected = {
            "book": {"citekey", "author", "title", "year"},
            "article": {"citekey", "author", "title", "year", "journal"},
            "inproceedings": {"citekey", "author", "title", "year", "booktitle"},
        }
        for entry_type, required in expected.items():
            with self.subTest(entry_type=entry_type):
                self.assertEqual(
                    {f.name for f in fields_for(entry_type) if f.required},
                    required,
                )

    def test_every_field_maps_to_a_reference_attribute(self):
        reference = Reference(1, "key", "book", "a", "t", 2000)
        for entry_type in ENTRY_TYPES:
            for field in fields_for(entry_type):
                with self.subTest(entry_type=entry_type, field=field.name):
                    self.assertTrue(hasattr(reference, field.name))


class TestDetailFields(unittest.TestCase):
    def test_summary_fields_are_excluded(self):
        reference = Reference(1, "Martin2008", "book", "Robert Martin",
                              "Clean Code", 2008, publisher="Prentice Hall")
        self.assertEqual(detail_fields(reference),
                         [("Publisher", "Prentice Hall")])

    def test_empty_optional_fields_are_excluded(self):
        reference = Reference(1, "Martin2008", "book", "Robert Martin",
                              "Clean Code", 2008)
        self.assertEqual(detail_fields(reference), [])

    def test_empty_string_is_excluded(self):
        reference = Reference(1, "Martin2008", "book", "Robert Martin",
                              "Clean Code", 2008, publisher="")
        self.assertEqual(detail_fields(reference), [])

    def test_article_fields_in_definition_order(self):
        reference = Reference(1, "Doe2020", "article", "Jane Doe", "Study",
                              2020, journal="Nature", volume="5",
                              pages="1--10")
        self.assertEqual(
            detail_fields(reference),
            [("Journal", "Nature"), ("Volume", "5"), ("Pages", "1--10")],
        )

    def test_only_fields_of_own_type_are_shown(self):
        # journal is set but is not a book field, so it must not appear
        reference = Reference(1, "Martin2008", "book", "Robert Martin",
                              "Clean Code", 2008, journal="Nature")
        self.assertEqual(detail_fields(reference), [])

    def test_inproceedings_partial_fields(self):
        reference = Reference(1, "Smith2019", "inproceedings", "John Smith",
                              "Paper", 2019, booktitle="Proc. ICSE",
                              pages="5--9")
        self.assertEqual(
            detail_fields(reference),
            [("Booktitle", "Proc. ICSE"), ("Pages", "5--9")],
        )
