"""Tests of fetch_pages.py and pages_to_text.py. They send no request to any site: they test the functions that need no network, and the text maker on small pages written here.

Written by the AI (Claude Fable 5.2) on 2026-12-07.

Run, from any folder:

    python -I -B test_page_tools.py

The tests write only inside temporary folders that Python creates (in the folder named by TMPDIR, or the system's temporary place) and removes again.
"""
import contextlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path


def load(name):
    specification = importlib.util.spec_from_file_location(name, Path(__file__).resolve().with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


fetch = load("fetch_pages")
totext = load("pages_to_text")

SMALL_PAGE = """<!DOCTYPE html>
<html><head>
<title>A small   page</title>
<meta name="citation_title" content="The cited title">
<meta property="og:site_name" content="Example Site">
<meta name="viewport" content="width=device-width">
<link rel="canonical" href="https://example.org/small">
<script type="application/ld+json">{"@type": "Article", "headline": "The headline"}</script>
<style>p { color: red; }</style>
<script>var hidden = "not text";</script>
</head>
<body>
<h1>First   heading</h1>
<p>One paragraph with a formula <math alttext="x^2"><mi>x</mi><mn>2</mn></math> inside.</p>
<table><tr><th>Model</th><th>Score</th></tr><tr><td>A</td><td>12.5%</td></tr></table>
<svg><text>drawing text</text></svg>
<ul><li>first item</li><li>second item</li></ul>
<p>Last line<br>after a break</p>
</body></html>
"""


class PagesToText(unittest.TestCase):
    def test_text_of_a_small_page(self):
        text, _ = totext.text_and_details_of_web_page([SMALL_PAGE])
        self.assertEqual(text, "First heading\nOne paragraph with a formula x^2 inside.\nModel | Score |\nA | 12.5% |\nfirst item\nsecond item\nLast line\nafter a break\n")

    def test_the_same_text_whatever_the_size_of_the_pieces(self):
        whole, details_whole = totext.text_and_details_of_web_page([SMALL_PAGE])
        for size in (1, 7, 64):
            pieces = [SMALL_PAGE[start:start + size] for start in range(0, len(SMALL_PAGE), size)]
            text, details = totext.text_and_details_of_web_page(pieces)
            self.assertEqual(text, whole, msg=f"pieces of {size}")
            self.assertEqual(details, details_whole, msg=f"pieces of {size}")

    def test_details_of_a_small_page(self):
        _, details = totext.text_and_details_of_web_page([SMALL_PAGE])
        self.assertEqual(details["title"], "A small page")
        self.assertEqual(details["first_heading"], "First heading")
        self.assertEqual(details["canonical"], "https://example.org/small")
        self.assertEqual(details["meta"], [["citation_title", "The cited title"], ["og:site_name", "Example Site"]])
        self.assertEqual(len(details["json_ld"]), 1)
        self.assertEqual(json.loads(details["json_ld"][0])["headline"], "The headline")

    def test_scripts_styles_and_drawings_are_left_out(self):
        text, _ = totext.text_and_details_of_web_page([SMALL_PAGE])
        for left_out in ("not text", "color: red", "drawing text", "The headline", "The cited title"):
            self.assertNotIn(left_out, text)

    def test_a_head_without_end_tag_does_not_swallow_the_body(self):
        text, details = totext.text_and_details_of_web_page(["<html><head><title>T</title><script>var a = 1;</script><body><p>Body text</p></body></html>"])
        self.assertEqual(text, "Body text\n")
        self.assertEqual(details["title"], "T")

    def test_character_references_are_decoded(self):
        text, _ = totext.text_and_details_of_web_page(["<html><body><p>5 &lt; 7 &amp; 7 &gt; 5 &#8212; done</p></body></html>"])
        self.assertEqual(text, "5 < 7 & 7 > 5 — done\n")

    def test_tidy_text(self):
        self.assertEqual(totext.tidy_text("  a   b \n\n\n |  \n c\t d \n"), "a b\nc d\n")
        self.assertEqual(totext.tidy_text(" \n \n"), "")

    def test_kind_of_body(self):
        self.assertEqual(totext.kind_of_body(b"%PDF-1.7\n..."), "pdf")
        self.assertEqual(totext.kind_of_body(b"\n<!DOCTYPE HTML><html>"), "web page")
        self.assertEqual(totext.kind_of_body(b"<HTML lang='en'>"), "web page")
        self.assertEqual(totext.kind_of_body(b"# A Markdown file\n"), "other text")
        self.assertEqual(totext.kind_of_body(b'{"id": "x"}'), "other text")
        self.assertEqual(totext.kind_of_body(b""), "other text")

    def test_whole_program_writes_once_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as folder_name:
            fetched = Path(folder_name) / "fetched"
            texts = Path(folder_name) / "texts"
            (fetched / "page one").mkdir(parents=True)
            (fetched / "notes").mkdir()
            (fetched / "empty").mkdir()
            texts.mkdir()
            (fetched / "page one" / "body").write_text(SMALL_PAGE, encoding="utf-8")
            (fetched / "notes" / "body").write_text("# Notes\n\nplain  text stays as it is\n", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = totext.main(["--fetched-folder", str(fetched), "--text-folder", str(texts)])
            self.assertEqual(code, 0)
            self.assertIn("count_written\t2\tcount_skipped\t1", output.getvalue())
            self.assertTrue((texts / "page one.txt").read_text(encoding="utf-8").startswith("First heading\n"))
            self.assertEqual(json.loads((texts / "page one.page-details.json").read_text(encoding="utf-8"))["title"], "A small page")
            self.assertEqual((texts / "notes.txt").read_text(encoding="utf-8"), "# Notes\n\nplain  text stays as it is\n")
            self.assertFalse((texts / "notes.page-details.json").exists())
            (texts / "page one.txt").write_text("changed by hand", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = totext.main(["--fetched-folder", str(fetched), "--text-folder", str(texts)])
            self.assertEqual(code, 0)
            self.assertIn("count_written\t0\tcount_skipped\t3", output.getvalue())
            self.assertEqual((texts / "page one.txt").read_text(encoding="utf-8"), "changed by hand")


class FetchPagesWithoutNetwork(unittest.TestCase):
    def test_pause_for_host(self):
        self.assertEqual(fetch.pause_for_host("export.arxiv.org"), fetch.PAUSE_FOR_ARXIV_API_IN_SECONDS)
        self.assertEqual(fetch.pause_for_host("arxiv.org"), fetch.PAUSE_IN_SECONDS)
        self.assertGreaterEqual(fetch.PAUSE_FOR_ARXIV_API_IN_SECONDS, 3.0)

    def test_seconds_still_to_wait(self):
        self.assertEqual(fetch.seconds_still_to_wait(100.0, None, 1.5), 0.0)
        self.assertEqual(fetch.seconds_still_to_wait(100.0, 99.5, 1.5), 1.0)
        self.assertEqual(fetch.seconds_still_to_wait(100.0, 98.5, 1.5), 0.0)
        self.assertEqual(fetch.seconds_still_to_wait(100.0, 90.0, 1.5), 0.0)

    def test_key_is_safe(self):
        for key in ("arxiv-2601.11868v1-html", "page one", "a.b"):
            self.assertTrue(fetch.key_is_safe(key), msg=key)
        for key in ("", ".", "..", "a/b", "..\\x", "a\x00b", "../outside"):
            self.assertFalse(fetch.key_is_safe(key), msg=repr(key))

    def test_record_line(self):
        values = {"key": "k", "address": "https://example.org/a", "final_address": "https://example.org/b", "http_status": 200, "content_type": "text/html;\tcharset=utf-8", "bytes_kept": 12, "body_was_cut": "no", "sha256_of_bytes_kept": "abc", "requested_at": "2026-12-07 11:00:00 +0800", "error": "line one\nline two"}
        line = fetch.record_line(values)
        self.assertEqual(line, "k\thttps://example.org/a\thttps://example.org/b\t200\ttext/html; charset=utf-8\t12\tno\tabc\t2026-12-07 11:00:00 +0800\tline one line two\n")
        self.assertEqual(line.count("\t"), len(fetch.RECORD_COLUMNS) - 1)

    def test_list_is_read(self):
        with tempfile.TemporaryDirectory() as folder_name:
            list_path = Path(folder_name) / "list.tsv"
            list_path.write_text("key\taddress\twhat\nfirst\thttps://example.org/1\tone\nsecond\thttps://example.org/2\ttwo\n", encoding="utf-8")
            self.assertEqual(list(fetch.lines_of_list(list_path)), [("first", "https://example.org/1", "one"), ("second", "https://example.org/2", "two")])

    def test_a_line_that_cannot_be_used_and_a_key_that_has_a_folder_send_no_request(self):
        with tempfile.TemporaryDirectory() as folder_name:
            list_path = Path(folder_name) / "list.tsv"
            output_folder = Path(folder_name) / "out"
            output_folder.mkdir()
            (output_folder / "already here").mkdir()
            list_path.write_text("key\taddress\twhat\n../bad\thttps://example.org/1\tone\nno scheme\texample.org/2\ttwo\nalready here\thttps://example.org/3\tthree\n", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = fetch.main(["--list", str(list_path), "--output-folder", str(output_folder), "--record", str(Path(folder_name) / "record.tsv")])
            self.assertEqual(code, 0)
            self.assertIn("count_fetched\t0\tcount_skipped\t1\tcount_failed\t2", output.getvalue())
            self.assertEqual((Path(folder_name) / "record.tsv").read_text(encoding="utf-8"), "\t".join(fetch.RECORD_COLUMNS) + "\n")
            self.assertEqual(sorted(path.name for path in output_folder.iterdir()), ["already here"])


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
