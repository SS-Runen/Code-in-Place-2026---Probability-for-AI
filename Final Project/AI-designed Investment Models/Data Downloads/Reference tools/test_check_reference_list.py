"""Tests of check_reference_list.py. Every reference file used here is a small made-up one; its authors, titles and addresses do not exist.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_check_reference_list.py

The tests write only inside temporary folders that Python creates and removes again.
"""
import contextlib
import importlib.util
import io
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

specification = importlib.util.spec_from_file_location("check_reference_list", Path(__file__).resolve().with_name("check_reference_list.py"))
tool = importlib.util.module_from_spec(specification)
specification.loader.exec_module(tool)

GOOD = """# Made-up notes

The text cites [Aa, 2020](https://example.org/a) and [Bb & Cc, 2021a](https://example.org/b#part) and [Bb & Cc, 2021b](https://example.org/b2), then [Dd et al., 2022, p. 3](https://doi.org/10.48550/arXiv.2201.01234) and [Group Name, n.d.-a](https://example.org/g1) with [Group Name, n.d.-b, "Some (odd) part" section](https://example.org/g2#x), [Group Name, 2019](https://example.org/g3) and [The Team, 2023](https://example.org/t/).
`(Code, 2020)` is no citation, and (version 2 of 2020) is none either.

```
(Fenced, 2020) and [Fenced, 2020](https://example.org/fenced)
```

## Reference list

- Aa, B. (2020). *Title one*. Site. https://example.org/a
- Bb, C., & Cc, D. (2021a, May 3). An early post. *Blog*. https://example.org/b
- Bb, C., & Cc, D. (2021b, May 3). Later post. *Blog*. https://example.org/b2
- Dd, E., Ee, F., & Ff, G. (2022). *Paper*. arXiv. https://doi.org/10.48550/arXiv.2201.01234
- Group Name. (n.d.-a). *Alpha page*. Retrieved December 7, 2026, from https://example.org/g1
- Group Name. (n.d.-b). *The beta page*. Retrieved December 7, 2026, from https://example.org/g2
- Group Name. (2019). *Dated page*. https://example.org/g3
- The Team. (2023). *Work* (Version 1.0) [Computer software]. Site. https://example.org/t

## Another section

A line here is not an entry, and [Aa, 2020](https://example.org/a) is a citation again.
"""


def findings_of(text):
    findings, counts, addresses = tool.check(text, "Reference list")
    return [(criterion, number) for criterion, number, _ in findings], counts, addresses


def criteria_of(text):
    return sorted({criterion for criterion, _ in findings_of(text)[0]})


class GoodFile(unittest.TestCase):
    def test_no_finding_and_the_counts(self):
        found, counts, addresses = findings_of(GOOD)
        self.assertEqual(found, [])
        self.assertEqual(counts, {"entries_read": 8, "link_citations_read": 9, "distinct_addresses": 8})
        self.assertEqual(addresses["https://example.org/a"], 3)
        self.assertEqual(addresses["https://example.org/b"], 2)
        self.assertEqual(addresses["https://example.org/t"], 2)
        self.assertNotIn("https://example.org/fenced", addresses)

    def test_the_command_prints_counts_and_ends_with_0(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "made-up references.md"
            path.write_text(GOOD, encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = tool.main([str(path), "--print-addresses"])
        self.assertEqual(code, 0)
        self.assertIn("entries_read\t8\n", output.getvalue())
        self.assertIn("address\thttps://example.org/g2\t2\n", output.getvalue())
        self.assertIn("findings_of\torder\t0\n", output.getvalue())
        self.assertIn("findings_in_all\t0\n", output.getvalue())

    def test_a_finding_ends_with_1_and_a_missing_heading_or_large_file_with_2(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "made-up references.md"
            path.write_text(GOOD.replace("and [The Team, 2023](https://example.org/t/)", ""), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = tool.main([str(path)])
            self.assertEqual(code, 1)
            self.assertIn("finding\tentry_is_cited\tline 19\tThe Team. (2023) is cited nowhere\n", output.getvalue())
            self.assertIn("findings_of\tentry_is_cited\t1\n", output.getvalue())
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(tool.main([str(path), "--list-heading", "Bibliography"]), 2)
            with unittest.mock.patch.object(tool, "MOST_BYTES_READ", 10):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(tool.main([str(path)]), 2)


class EachCriterion(unittest.TestCase):
    def test_citation_that_matches_no_entry(self):
        self.assertEqual(criteria_of(GOOD.replace("[Aa, 2020](https://example.org/a) and [Bb", "[Zz, 2020](https://example.org/a) and [Bb")), ["citation_resolves"])
        self.assertEqual(criteria_of(GOOD.replace("[Group Name, 2019]", "[Group Name, 2018]")), ["citation_resolves", "entry_is_cited"])

    def test_et_al_and_ampersand_must_fit_the_number_of_authors(self):
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Bb & Cc, 2021a]", "[Bb et al., 2021a]")))
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Dd et al., 2022, p. 3]", "[Dd, 2022, p. 3]")))
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Bb & Cc, 2021a]", "[Bb & Xx, 2021a]")))
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Dd et al., 2022, p. 3]", "[Dd & Ee, 2022, p. 3]")))
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Dd et al., 2022, p. 3]", "[Dd & Ff, 2022, p. 3]")))
        self.assertIn("citation_resolves", criteria_of(GOOD.replace("[Aa, 2020](https://example.org/a) and [Bb", "[Aa et al., 2020](https://example.org/a) and [Bb")))

    def test_citation_that_links_to_another_address(self):
        self.assertEqual(criteria_of(GOOD.replace("[Group Name, n.d.-a](https://example.org/g1)", "[Group Name, n.d.-a](https://example.org/g2)")), ["citation_links_to_its_entry"])

    def test_entry_that_is_not_cited(self):
        self.assertEqual(findings_of(GOOD.replace("[Group Name, 2019](https://example.org/g3) and ", ""))[0], [("entry_is_cited", 18)])

    def test_order_of_authors_dates_and_titles(self):
        lines = GOOD.split("\n")
        swapped = list(lines)
        swapped[11], swapped[12] = lines[12], lines[11]
        self.assertEqual(findings_of("\n".join(swapped))[0], [("order", 13)])
        swapped = list(lines)
        swapped[17], swapped[15] = lines[15], lines[17]
        self.assertEqual([criterion for criterion, _ in findings_of("\n".join(swapped))[0]], ["order", "order"])
        self.assertEqual(criteria_of(GOOD.replace("An early post", "Much later post")), ["order"])
        self.assertEqual(criteria_of(GOOD.replace("(2021a, May 3). An early post", "(2021a, June 3). An early post")), ["order"])
        self.assertEqual(criteria_of(GOOD.replace("(2021b, May 3)", "(2021b, May 9)").replace("An early post", "Much later post")), [])

    def test_same_author_and_date_twice(self):
        found = [criterion for criterion, _ in findings_of(GOOD.replace("(2021b, May 3)", "(2021a, May 3)"))[0]]
        self.assertEqual(found.count("same_author_and_date"), 1)
        # one citation now matches two entries, the other matches none
        self.assertEqual(found.count("citation_resolves"), 2)

    def test_letters_after_the_date_that_stand_in_falling_order(self):
        swapped = GOOD.replace("(n.d.-a). *Alpha page*", "(n.d.-X). *Alpha page*").replace("(n.d.-b). *The beta page*", "(n.d.-a). *The beta page*").replace("(n.d.-X). *Alpha page*", "(n.d.-b). *Alpha page*")
        self.assertEqual(criteria_of(swapped), ["citation_links_to_its_entry", "order"])

    def test_period_after_the_address_and_address_in_the_middle(self):
        self.assertEqual(criteria_of(GOOD.replace("https://example.org/a\n", "https://example.org/a.\n")), ["entry_final_address"])
        self.assertEqual(criteria_of(GOOD.replace("*Dated page*. https://example.org/g3", "*Dated page*. https://example.org/g3 Site")), ["entry_final_address"])
        self.assertEqual(criteria_of(GOOD.replace("Site. https://example.org/a\n", "Site. <https://example.org/a>\n")), ["entry_final_address"])

    def test_identifier_forms(self):
        self.assertIn("identifier_form", criteria_of(GOOD.replace("- Dd, E., Ee, F., & Ff, G. (2022). *Paper*. arXiv. https://doi.org/10.48550/arXiv.2201.01234", "- Dd, E., Ee, F., & Ff, G. (2022). *Paper*. arXiv. http://dx.doi.org/10.48550/arXiv.2201.01234")))
        self.assertIn("identifier_form", criteria_of(GOOD.replace("*Paper*. arXiv. https://doi.org/10.48550/arXiv.2201.01234", "*Paper*. arXiv. doi:10.48550/arXiv.2201.01234")))
        for wrong in ("10.48550/arXiv.2201.1234", "10.48550/arXiv.2213.01234", "10.48550/arXiv.1412.01234", "1234/abc"):
            self.assertEqual(tool.findings_of_identifiers("https://doi.org/" + wrong) != [], True, msg=wrong)
        for right in ("10.48550/arXiv.2201.01234", "10.48550/arXiv.1412.1234", "10.5281/zenodo.123", "10.1002/(SICI)1097-4571(199205)43:4<284::AID-ASI3>3.0.CO;2-0"):
            self.assertEqual(tool.findings_of_identifiers("https://doi.org/" + right), [], msg=right)
        self.assertEqual(tool.findings_of_identifiers("https://example.org/page"), [])

    def test_retrieval_date_form(self):
        self.assertEqual(criteria_of(GOOD.replace("Retrieved December 7, 2026, from https://example.org/g1", "Retrieved from https://example.org/g1")), ["retrieval_date_form"])
        self.assertEqual(criteria_of(GOOD.replace("Retrieved December 7, 2026, from https://example.org/g2", "Retrieved 7 December 2026, from https://example.org/g2")), ["retrieval_date_form"])
        self.assertEqual(criteria_of(GOOD.replace("Retrieved December 7, 2026, from https://example.org/g1", "Retrieved February 30, 2026, from https://example.org/g1")), ["retrieval_date_form"])

    def test_line_of_the_list_that_is_no_entry(self):
        self.assertEqual(criteria_of(GOOD.replace("- Aa, B. (2020). *Title one*.", "- Aa, B. 2020. *Title one*.")), ["citation_resolves", "entry_form"])
        self.assertEqual(criteria_of(GOOD.replace("- The Team. (2023).", "The Team. (2023).")), ["citation_resolves", "entry_form"])
        self.assertEqual(criteria_of(GOOD.replace("(2021b, May 3)", "(2021b, February 31)")), ["citation_resolves", "entry_form"])
        self.assertEqual(criteria_of(GOOD.replace("(2021b, May 3)", "(2021b, Foo 3)")), ["citation_resolves", "entry_form"])

    def test_citation_without_link(self):
        self.assertEqual(criteria_of(GOOD.replace("The text cites", "As was shown (Aa, 2020), and (see Group Name, n.d.-a, para. 2), the text cites")), ["citation_without_link"])

    def test_hardened_check_reference_list_bugs(self):
        # 1. Addressless entry cited with a URL triggers citation_links_to_its_entry
        no_addr_doc = GOOD.replace("- Group Name. (2019). *Dated page*. https://example.org/g3", "- Group Name. (2019). *Print-only report*. Publisher.")
        self.assertIn("citation_links_to_its_entry", criteria_of(no_addr_doc))

        # 2. Balanced parens in citation & entry addresses (e.g. Wikipedia/SICI DOIs)
        paren_doc = (
            "Cite [Wiki Team, 2020](https://en.wikipedia.org/wiki/Foo_(bar)).\n\n"
            "## Reference list\n\n"
            "- Wiki Team. (2020). *Foo (bar)*. Wiki. https://en.wikipedia.org/wiki/Foo_(bar)\n"
        )
        found, counts, addrs = findings_of(paren_doc)
        self.assertEqual(found, [])
        self.assertEqual(counts["link_citations_read"], 1)
        self.assertIn("https://en.wikipedia.org/wiki/Foo_(bar)", addrs)

        # 3. Non-adjacent same_author_and_date & Unicode NFKD order & Unicode/multi plain citations without Section/month false positives
        multi_doc = (
            "Clean prose (Section 6, 2020) and (May, 2020), vs unlinked (Ávila, 2020; Østergaard, 2021).\n"
            "Cite [Ávila, 2020](https://example.org/av) and [Østergaard, 2021](https://example.org/os).\n\n"
            "## Reference list\n\n"
            "- Ávila, J. (2020). *First*. https://example.org/av\n"
            "- Østergaard, K. (2021). *Mid*. https://example.org/os\n"
            "- Ávila, J. (2020). *Dup out of order*. https://example.org/av2\n"
        )
        crit = criteria_of(multi_doc)
        self.assertIn("citation_without_link", crit)
        self.assertIn("same_author_and_date", crit)
        self.assertIn("order", crit)
        self.assertLess(tool.author_sort_text("Ávila, J."), tool.author_sort_text("Østergaard, K."))
        self.assertLess(tool.author_sort_text("Østergaard, M."), tool.author_sort_text("Sørensen, K."))
        self.assertEqual(tool.author_sort_text("Østergaard, M."), "ostergaard, m")
        self.assertEqual(tool.author_sort_text("Sørensen, K."), "sorensen, k")


class SmallFunctions(unittest.TestCase):
    def test_count_of_authors(self):
        for authors, count in (
            ("Aa, B.", 1),
            ("Bb, C., & Cc, D.", 2),
            ("Dd, E., Ee, F., & Ff, G.", 3),
            ("Group Name.", 1),
            ("Center for X & Scale Y.", 2),
            ("AT & T, & Doe, J.", 2),
            ("Aa, B. C., Dd, E.-F., Some Group, . . . Zz, Y.", 4),
        ):
            self.assertEqual(tool.count_of_authors(authors), count, msg=authors)

    def test_sort_texts(self):
        self.assertEqual(tool.author_sort_text("The Cognition Team."), "cognition team")
        self.assertLess(tool.author_sort_text("Center for AI Safety."), tool.author_sort_text("Center for AI Safety & Scale AI."))
        self.assertLess(tool.author_sort_text("Marten, R., Shaw, A."), tool.author_sort_text("McAdoo, T."))
        self.assertEqual(tool.title_sort_text("*The beta page*. Site."), "betapagesite")
        self.assertLess(tool.date_sort_key("n.d.-b", None, None), tool.date_sort_key("2019", None, None))
        self.assertLess(tool.date_sort_key("2026a", "June", None), tool.date_sort_key("2026b", "June", None))
        self.assertLess(tool.date_sort_key("2026", None, None), tool.date_sort_key("in press", None, None))

    def test_without_code_and_list_section(self):
        self.assertEqual(tool.without_code(["a `b` c", "```", "x", "```", "d"]), ["a  c", "", "", "", "d"])
        self.assertEqual(tool.without_code(["~~~python", "[Fake, 2020](https://x)", "~~~", "````", "```", "````", "``in `tick` line1\nline2``", "end"]), ["", "", "", "", "", "", "\n", "end"])
        self.assertEqual(tool.without_code(["before ``a `b` c`` after", "multi ``line1", "line2`` end"]), ["before  after", "multi ", " end"])
        self.assertEqual(tool.list_section(["# A", "## Reference list", "- x", "### Sub", "- y", "## Next", "z"], "reference LIST"), (2, 5))
        self.assertIsNone(tool.list_section(["# A"], "Reference list"))


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
