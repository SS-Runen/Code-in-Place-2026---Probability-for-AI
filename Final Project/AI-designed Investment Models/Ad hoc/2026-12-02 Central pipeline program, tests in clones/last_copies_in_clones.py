"""Before a throwaway clone is deleted: does it hold the last copy of a file of this computer, and did a run in it write through a hard link? Labels and data only; reads, writes nothing.

Written by the AI (Claude Opus 5.5) on 2026-12-02, before the two clones of that day were deleted under the student's order of entry 510 of the decision record.

A file given to a clone by a hard link shares its bytes with this computer's file; while both links exist its link count is 2 or more. A file of the clone with
link count 1 whose time of last change lies before the clone was made (the time of its .git/HEAD) was not written in the clone: it is a given file whose other link
is gone, or a copy that kept its time (shutil.copy2). For each such file the same path on this computer is looked up: absent (the clone holds the last copy),
present with other bytes (the clone holds the last copy of an earlier version), or present with the same bytes (a copy, not the last one).
Usage: last_copies_in_clones.py VARIANT_OF_THIS_COMPUTER CLONE_ROOT [CLONE_ROOT ...]   (CLONE_ROOT is the clone's repository root)
"""
import hashlib
import os
import sys
import time
from collections import Counter
from pathlib import Path

INSIDE = Path("Final Project/AI-designed Investment Models")


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scan(variant: Path, clone_root: Path) -> None:
    made = (clone_root / ".git" / "HEAD").stat().st_mtime
    clone_variant = clone_root / INSIDE
    links, written, kinds, examples, linked_and_changed = Counter(), 0, Counter(), {}, []
    for folder, dirs, files in os.walk(clone_root):
        dirs[:] = [d for d in dirs if d != ".git"]
        for name in files:
            path = Path(folder) / name
            info = path.lstat()
            if not path.is_file() or path.is_symlink():
                continue
            if info.st_nlink >= 2:
                links["link count 2 or more"] += 1
                if info.st_mtime > made:
                    linked_and_changed.append(str(path.relative_to(clone_root)))
                continue
            if info.st_mtime >= made - 60:
                written += 1
                continue
            try:
                relative = path.relative_to(clone_variant)
            except ValueError:
                kind = "outside the variant"
            else:
                here = variant / relative
                if not here.exists():
                    kind = "absent on this computer: the clone holds the last copy"
                elif here.stat().st_size != info.st_size or sha256_of(here) != sha256_of(path):
                    kind = "on this computer with other bytes: the clone holds the last copy of an earlier version"
                else:
                    kind = "on this computer with the same bytes: a copy"
            kinds[kind] += 1
            examples.setdefault(kind, []).append(str(path.relative_to(clone_root)))
    print(f"clone | {clone_root.name} | made {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(made))} | files with link count 2 or more {links['link count 2 or more']} | files written in the clone (link count 1, changed after it was made) {written}")
    print(f"clone | {clone_root.name} | files with link count 2 or more changed after the clone was made (a write through a hard link would change this computer's file too) | {len(linked_and_changed)}")
    for example in linked_and_changed[:40]:
        print(f"  {example}")
    print(f"clone | {clone_root.name} | files with link count 1 older than the clone | {sum(kinds.values())}")
    for kind, count in sorted(kinds.items()):
        print(f"clone | {clone_root.name} | link count 1, older than the clone | {kind} | {count}")
        for example in examples[kind][:40]:
            print(f"  {example}")


if __name__ == "__main__":
    for root in sys.argv[2:]:
        scan(Path(sys.argv[1]), Path(root))
