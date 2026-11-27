#!/usr/bin/env python3
"""Inventory of the code files of the variant "AI-designed Investment Models" and of the tools folder of the agent model selection.

Written by the AI (Claude Fable 5.2) on 2026-11-27 at the student's order of 09:40 (decision record, entry 368): "Evaluate what scripts,
code, and helper files are available ... Avoid duplicating existing functions."

What it does, by fixed steps and without judging anything:
  1. lists every file whose name ends in .py or .py.txt under the folders given;
  2. reads each with Python's own parser (module `ast`): the first sentence of its description, the functions it defines, the project
     modules it imports, whether it can write or delete files, which command-line flags it declares;
  3. asks git which files are tracked and which tracked files are changed;
  4. counts in how many of the helper documents given the file's name stands;
  5. finds files with the same content, functions with the same body in two or more files, and functions with the same name and
     another body in two or more files.

Use:
  python -I -B inventory_of_scripts.py --repository <repository root> --folder <folder> [--folder <folder> ...] \
      --helper <helper document> [--helper ...] --out-files <new .tsv> --out-functions <new .tsv> --out-repeats <new .tsv>
An output path that exists is refused unless --overwrite is given by the person who runs it. Reads only besides the three outputs.
Prints labels and counts only.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import os
import subprocess
import sys
import time

MAX_FILE_BYTES = 5_000_000
MAX_FILES = 5_000
WRITE_MARKS = ("write_text(", "write_bytes(", ".write(", "os.replace(", "os.rename(", "shutil.move(", "shutil.copy")
DELETE_MARKS = ("os.remove(", "os.unlink(", ".unlink(", "shutil.rmtree(", "os.rmdir(")


def first_sentence(text: str | None) -> str:
    """Return the first sentence of a description as one line, at most 300 characters."""
    if not text:
        return ""
    one_line = " ".join(text.split())
    for mark in (". ", ": "):
        position = one_line.find(mark)
        if 0 < position < 300:
            return one_line[:position + 1].strip()
    return one_line[:300]


def body_fingerprint(node: ast.AST) -> str:
    """Return a hash of a function's parameters and body with its description left out, so that two copies with other comments or descriptions compare equal."""
    body = list(node.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
        body = body[1:]
    text = ast.dump(node.args) + "|" + "|".join(ast.dump(statement) for statement in body)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def describe_source(source: str) -> dict:
    """Return what the parser finds in one source text: description, functions, imports, flags, and whether it parses."""
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        return {"parses": "no: " + str(error.msg), "description": "", "functions": [], "imports": [], "flags": [], "has_main": False}
    functions = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            statements = sum(1 for _ in ast.walk(node)) - 1
            functions.append({"name": node.name, "line": node.lineno, "lines": (node.end_lineno or node.lineno) - node.lineno + 1, "nodes": statements, "fingerprint": body_fingerprint(node)})
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    flags = sorted({argument.value for node in ast.walk(tree) if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "add_argument"
                    for argument in node.args if isinstance(argument, ast.Constant) and isinstance(argument.value, str) and argument.value.startswith("--")})
    has_main = any(isinstance(node, ast.If) and isinstance(node.test, ast.Compare) and "__main__" in ast.dump(node.test) for node in tree.body)
    return {"parses": "yes", "description": first_sentence(ast.get_docstring(tree)), "functions": functions, "imports": sorted(imports), "flags": flags, "has_main": has_main}


def git_states(repository: str) -> tuple[set, set]:
    """Return (paths tracked by git, tracked paths that are changed), relative to the repository root. Runs two read-only git commands."""
    tracked = subprocess.run(["git", "-C", repository, "ls-files", "-z"], capture_output=True, check=True, timeout=120).stdout.decode("utf-8", "replace").split("\0")
    changed = subprocess.run(["git", "-C", repository, "diff", "--name-only", "-z", "HEAD"], capture_output=True, check=True, timeout=120).stdout.decode("utf-8", "replace").split("\0")
    return {path for path in tracked if path}, {path for path in changed if path}


def code_files(folder: str) -> list[str]:
    """Return the code files under a folder, sorted; .git and __pycache__ are not entered."""
    found = []
    for root, directories, files in os.walk(folder):
        directories[:] = sorted(name for name in directories if name not in (".git", "__pycache__"))
        for name in sorted(files):
            if name.endswith(".py") or name.endswith(".py.txt"):
                found.append(os.path.join(root, name))
                if len(found) > MAX_FILES:
                    raise ValueError("more code files than MAX_FILES")
    return found


def write_table(path: str, header: list[str], rows: list[list], overwrite: bool) -> None:
    """Write a tab-separated table; an existing file is replaced only with overwrite."""
    with open(path, "w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(header) + "\n")
        for row in rows:
            handle.write("\t".join(str(cell).replace("\t", " ").replace("\n", " ") for cell in row) + "\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--folder", action="append", required=True)
    parser.add_argument("--helper", action="append", default=[])
    parser.add_argument("--out-files", required=True)
    parser.add_argument("--out-functions", required=True)
    parser.add_argument("--out-repeats", required=True)
    parser.add_argument("--overwrite", action="store_true")
    arguments = parser.parse_args(argv)
    for path in (arguments.out_files, arguments.out_functions, arguments.out_repeats):
        if os.path.lexists(path) and not arguments.overwrite:
            print(f"refused | the path exists | {path}")
            return 2
    repository = os.path.abspath(arguments.repository)
    tracked, changed = git_states(repository)
    helper_texts = {os.path.basename(path): open(path, encoding="utf-8").read() for path in arguments.helper}
    files, functions = [], []
    by_content, by_fingerprint, by_name = {}, {}, {}
    all_paths = [path for folder in arguments.folder for path in code_files(folder)]
    base_names = {}
    for path in all_paths:
        base_names.setdefault(os.path.basename(path), []).append(path)
    for path in all_paths:
        relative = os.path.relpath(os.path.abspath(path), repository)
        size = os.path.getsize(path)
        if size > MAX_FILE_BYTES:
            raise ValueError(f"file above MAX_FILE_BYTES: {relative}")
        with open(path, "rb") as handle:
            raw = handle.read()
        source = raw.decode("utf-8", "replace")
        found = describe_source(source)
        name = os.path.basename(path)
        state = "tracked, changed" if relative in changed else "tracked" if relative in tracked else "untracked"
        module = name[:-3] if name.endswith(".py") else ""
        importers = sorted(os.path.relpath(os.path.abspath(other), repository) for other in all_paths if other != path and module and
                           (f"import {module}" in open(other, encoding="utf-8", errors="replace").read() or f"from {module} " in open(other, encoding="utf-8", errors="replace").read()))
        has_test = any(os.path.basename(other) == "test_" + name for other in all_paths) if not name.startswith("test_") else ""
        content_hash = hashlib.sha256(raw).hexdigest()
        by_content.setdefault(content_hash, []).append(relative)
        files.append([relative, os.path.dirname(relative), name, size, source.count("\n") + 1, time.strftime("%Y-%m-%d %H:%M", time.localtime(os.path.getmtime(path))), state, content_hash[:16], found["parses"],
                      "yes" if found["has_main"] else "no", len(found["functions"]), "yes" if any(mark in source for mark in WRITE_MARKS) or 'open(' in source and any(mode in source for mode in ('"w"', "'w'", '"x"', "'x'", '"a"', "'a'")) else "no",
                      "yes" if any(mark in source for mark in DELETE_MARKS) else "no", " ".join(found["flags"]), " ".join(found["imports"]), len(importers), "; ".join(importers), has_test if has_test == "" else ("yes" if has_test else "no"),
                      sum(1 for text in helper_texts.values() if name in text), " ".join(sorted(helper for helper, text in helper_texts.items() if name in text)), found["description"]])
        for function in found["functions"]:
            functions.append([relative, function["name"], function["line"], function["lines"], function["nodes"], function["fingerprint"]])
            if function["nodes"] >= 12:
                by_fingerprint.setdefault(function["fingerprint"], []).append((relative, function["name"], function["lines"]))
            by_name.setdefault(function["name"], []).append((relative, function["fingerprint"], function["lines"]))
    repeats = []
    for content_hash, paths in sorted(by_content.items()):
        if len(paths) > 1:
            repeats.append(["files with the same content", content_hash[:16], len(paths), "", "; ".join(paths)])
    for fingerprint, places in sorted(by_fingerprint.items(), key=lambda item: (-len({place[0] for place in item[1]}), item[0])):
        distinct_files = sorted({place[0] for place in places})
        if len(distinct_files) > 1:
            repeats.append(["function with the same body in several files", "/".join(sorted({place[1] for place in places})), len(distinct_files), max(place[2] for place in places), "; ".join(distinct_files)])
    for name, places in sorted(by_name.items(), key=lambda item: (-len({place[0] for place in item[1]}), item[0])):
        distinct_files = sorted({place[0] for place in places})
        bodies = len({place[1] for place in places})
        if len(distinct_files) > 2 and bodies > 1 and name not in ("main", "parse_arguments", "__init__"):
            repeats.append(["function name with several bodies", name, len(distinct_files), bodies, "; ".join(distinct_files)])
    write_table(arguments.out_files, ["path", "folder", "file", "bytes", "lines", "changed", "git", "sha256_first16", "parses", "has_main", "functions", "can_write", "can_delete", "flags", "imports", "imported_by_count", "imported_by",
                                      "has_test_file", "helper_documents_naming_it", "which_helper_documents", "description_first_sentence"], files, arguments.overwrite)
    write_table(arguments.out_functions, ["path", "function", "line", "lines", "nodes", "body_fingerprint"], functions, arguments.overwrite)
    write_table(arguments.out_repeats, ["kind", "name_or_hash", "files", "bodies_or_longest_lines", "where"], repeats, arguments.overwrite)
    print(f"code files | {len(files)} | functions | {len(functions)} | repeat rows | {len(repeats)}")
    for state in ("tracked", "tracked, changed", "untracked"):
        print(f"git state | {state} | {sum(1 for row in files if row[6] == state)}")
    print(f"files that do not parse | {sum(1 for row in files if row[8] != 'yes')}")
    print(f"files named in no helper document given | {sum(1 for row in files if row[18] == 0)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
