import unittest

from bibtex import references_for_download
from entities.reference import Reference


class TestBibtexDownload(unittest.TestCase):
    def setUp(self):
        self.first_reference = Reference(
            1, "First2001", "book", "First Author", "First Book", 2001
        )
        self.second_reference = Reference(
            2, "Second2002", "book", "Second Author", "Second Book", 2002
        )
        self.references = [self.first_reference, self.second_reference]

    def test_only_selected_references_are_included(self):
        self.assertEqual(
            references_for_download(self.references, ["2"]),
            [self.second_reference],
        )

    def test_all_references_are_included_without_a_selection(self):
        self.assertEqual(
            references_for_download(self.references),
            self.references,
        )

    def test_empty_selection_includes_no_references(self):
        self.assertEqual(references_for_download(self.references, []), [])
