"""Tests of apa_authors.py. Every record used here is a small made-up one written in this file; none is a real publication.

Written by the AI (Claude Fable 5.2) on 2026-12-07. Run, from any folder: python -I -B test_apa_authors.py
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

specification = importlib.util.spec_from_file_location("apa_authors", Path(__file__).resolve().with_name("apa_authors.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)


class Names(unittest.TestCase):
    def test_initials(self):
        self.assertEqual(tool.initials_of("Mike A."), "M. A.")
        self.assertEqual(tool.initials_of("Ze-Min"), "Z.-M.")
        self.assertEqual(tool.initials_of("E. Kelly"), "E. K.")
        self.assertEqual(tool.initials_of("  jeong   yeon "), "J. Y.")
        self.assertEqual(tool.initials_of(""), "")

    def test_person(self):
        self.assertEqual(tool.person("Hill-Smith", "Micah"), "Hill-Smith, M.")
        self.assertEqual(tool.person("van der  Berg", "Anna Maria"), "van der Berg, A. M.")
        self.assertEqual(tool.person("Yuming", ""), "Yuming")

    def test_author_element_by_number_of_authors(self):
        names = [f"Family{number}, A." for number in range(1, 26)]
        self.assertEqual(tool.author_element([]), "")
        self.assertEqual(tool.author_element(names[:1]), "Family1, A.")
        self.assertEqual(tool.author_element(names[:2]), "Family1, A., & Family2, A.")
        self.assertEqual(tool.author_element(names[:3]), "Family1, A., Family2, A., & Family3, A.")
        twenty = tool.author_element(names[:20])
        self.assertTrue(twenty.endswith("Family19, A., & Family20, A."))
        self.assertEqual(twenty.count("Family"), 20)
        twenty_one = tool.author_element(names[:21])
        self.assertTrue(twenty_one.endswith("Family19, A., . . . Family21, A."))
        self.assertEqual(twenty_one.count("Family"), 20)
        self.assertNotIn("&", twenty_one)
        self.assertNotIn("Family20,", twenty_one)
        self.assertTrue(tool.author_element(names).endswith("Family19, A., . . . Family25, A."))


class Records(unittest.TestCase):
    def test_datacite(self):
        record = {"data": {"attributes": {"creators": [{"name": "Zhu, Minhui", "givenName": "Minhui", "familyName": "Zhu"}, {"name": "A  Made-Up Team"}, {"name": "Huang, Ze-Min", "givenName": "Ze-Min", "familyName": "Huang"}]}}}
        self.assertEqual(tool.names_of_datacite(json.dumps(record)), ["Zhu, M.", "A Made-Up Team", "Huang, Z.-M."])

    def test_cff_reads_only_the_top_level_authors(self):
        text = 'cff-version: 1.2.0\ntitle: "Made-up software"\nauthors:\n  - given-names: Ryan Lee\n    family-names: Marten\n  - name: "A Made-Up Company"\n  # a comment\n  - family-names: Lyu\n    given-names: Shengrui\n  - name: Yuming\nversion: v1\npreferred-citation:\n  authors:\n    - name: "Not counted"\n  year: 2026\n'
        self.assertEqual(tool.names_of_cff(text), ["Marten, R. L.", "A Made-Up Company", "Lyu, S.", "Yuming"])

    def test_arxiv_splits_at_the_last_space(self):
        text = '<feed xmlns="http://www.w3.org/2005/Atom"><entry><author><name>First  Person</name></author></entry><entry><author><name>Mike A. Merrill</name></author><author><name>Orfeas Menis Mastromichalakis</name></author></entry></feed>'
        self.assertEqual(tool.names_of_arxiv(text, 1), ["Person, F."])
        self.assertEqual(tool.names_of_arxiv(text, 2), ["Merrill, M. A.", "Mastromichalakis, O. M."])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
