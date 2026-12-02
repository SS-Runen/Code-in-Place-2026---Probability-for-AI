# What relies on the 58 set-aside folders that no program names

Written by the AI (Claude Opus 5.5) on 2026-12-02 at 12:35, for the student's question of 12:18:55 (decision record, entries 513 and 514). The groups G1 to G3 are the AI's reading of the search; the student decides what is kept. Nothing was moved or deleted.

The 58 folders are the folders under `Processed data/` at depth 1 or 2 whose name holds "superseded" or "set aside", less the 18 whose name a program holds (entry 512). They hold 1,673.8 MB. Every number below comes from the saved outputs in `Ad hoc/2026-12-02 Set-aside folders that no program names/`, mainly `Ad hoc/2026-12-02 Set-aside folders that no program names/references to the 58 folders, run of 2026-12-02 12.33 (output of find_what_relies_on_the_set_aside_folders.py).txt`.

## 0. The answer

- **Data collection and data filling: none of the 58 is needed.**
  - No program of the variant names one of them, builds the name of one from parts, or walks into them (section 1).
  - The end-to-end run of `General tools/run_pipeline.py` in a clone that held none of them ran all 25 steps. Every table of measures came out with the same bytes as in force (`Data collection pipeline.md`, section 19.7). The steps that fill data were among them: stage 6's values from other filings, the values read from report text that stage 14 places through the picks and orders in git, and C19.
  - 27 of that run's 29 checks passed. The 2 that failed did so for reasons that have nothing to do with these folders (section 19.7).
- **Ad hoc tasks: 5 folders (249.3 MB) are relied on, and 53 (1,424.5 MB) are not.**
  - **G1, the state of four notes of 2026-11-30** (2 folders, 48.4 MB): the coverage of 10:01 and the company tables of 10:06 of that day. The checks of those four notes rebuild that state from the tables in force. They have failed or refused since companies were left out at 20:48 that day (entry 460), and they still do (section 3). To run again, each check would have to be changed to read these two folders, the kept profit table of 2026-11-25 20:06 and the list of the companies given at 13:40, which is in git. `Work in progress.md`, in its section of 21:24 on 2026-11-30, says that this needs the student's word; it is still open.
  - **G2, the tables from which collection decisions were drawn** (4 folders, 248.4 MB):
    - the same two folders, for the keyed draw of 13:40 on 2026-11-30, which ordered the last price fetch;
    - the company tables of 16:15 on 2026-12-01, for the picks of the trials of options E and G (written at 16:20);
    - the company tables of 17:37, for the order of the reading of option C (written at 17:47).

    The picks and orders are files in git, and the readings used them. Only working them out again needs these tables. Which table was in force when each was written is read from the times of the files: the company tables of 16:15 stood from 16:16 to 16:30, those of 17:37 from 17:37 to 17:51, and those of 10:06 from 10:06 to 20:59 on 2026-11-30.
  - **G3, a number in the measures register** (1 folder, 0.9 MB): row P01 of `Measures register.tsv` says that 121 covered companies had a row at 18:21 on 2026-11-27. The only record of that count on disk is the record of the price tables of 18:21, in their folder. No copy of that build's printed output lies elsewhere.
- **The other 53** are earlier builds, trials and the old readable views of the register. Nothing reads them.
  - 50 of them (1,417.4 MB) have at least one saved output under `Ad hoc/` that names them or their build: the printed output of the build itself, or of a check, comparison or count run on it.
  - 48 (1,409.7 MB) are named in helper files: rows of `File index.md`, items of `Folder guide.md`, entries of the decision record.
  - 2 (6.0 MB) have neither: the check files of C19's run from 22:25 and the result of its trial build of 22:25.

| Group | Folder under `Processed data/` | MB |
|---|---|---|
| G1, G2 | Collection coverage, of 16,171 companies as built 2026-11-30 10.01 (superseded 2026-11-30, 159 companies left out at the student's order of 20.48) | 2.5 |
| G1, G2 | Tables of measures, company tables of the build of 2026-11-30 10.06 for 16,171 companies (superseded 2026-11-30, 159 companies left out at the student's order of 20.48; one value from report text corrected) | 45.9 |
| G2 | Tables of measures, company tables of the build of 2026-12-01 16.15 (superseded 2026-12-01, built on the item values of 16.08, whose approximated split took the date filed of another filing) | 99.9 |
| G2 | Tables of measures, company tables of the build of 2026-12-01 17.37 (superseded 2026-12-01, 407 companies left out under rule R7, and values placed from report text) | 100.1 |
| G3 | Tables of measures, price tables of the build of 2026-11-27 18.21 (superseded 2026-11-30, the prices fetched on 2026-11-30 were added) | 0.9 |

The coverage folder's files carry the time 20:58 because they were copied, not moved, when they were set aside. Its record says it was written at 10:01:59 on 2026-11-30, with 16,171 covered companies.

## 1. How the code was searched

- **Names.** No program holds the name of one of the 58 (entry 512, counted again here: 18 of 76 are named).
- **Names built from parts.** No program builds the name of a set-aside folder from a time stamp, either by a pattern or by a formatted string. The two that build similar names write rather than read: `General tools/run_pipeline.py` (the folder into which it sets outputs aside) and `General tools/find_companies_to_leave_out.py` (the name of its review table).
- **Walks through folders.** Every program that lists a folder's contents or walks a tree was read. They walk the downloads, the download gate's waiting folder, the code, one price provider's folder, `/proc`, or the records under `Processed data/`. The one that walks the records skips every path that holds "superseded". The column check reads only the files directly inside 12 folders in force. None reaches into the 58.
- **Paths given as arguments.** Six ad hoc programs take a folder or table as an argument, and were run on some of the 58: `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/compare_item_values.py`, `Ad hoc/2026-12-01 Items from other reports, values that cannot be converted, and the five companies without a row/compare_company_tables.py`, `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/compare_the_tables_from_report_text.py`, `Ad hoc/2026-12-01 Liabilities filled from the files on disk, and values without a scale/count_values_without_a_scale.py`, `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/count_why_liabilities_are_missing.py` and `Ad hoc/2026-12-01 Redraw of the price queue, liabilities by filing, and the report-text companies/count_scales_of_the_values_read_again.py`.
  - Their printed outputs are kept, and name the folders in their first line or in their file name.
  - The checks of the notes of 2026-12-01 read those outputs, not the tables: they read no file under `Processed data/`.
  - Running those comparisons again would need the folders.

## 2. How the documents were searched

For each folder, the program `Ad hoc/2026-12-02 Set-aside folders that no program names/find_what_relies_on_the_set_aside_folders.py` searched 13,297 text files of the variant: the code, notes, saved outputs and records (section 0 of its docstring names what was left out). It looked for:
- the folder's name (180 lines);
- the core of its name, up to the first parenthesis (1 line);
- file names that hold its time stamp and kind of table (126 files);
- lines of the documents that hold its time stamp and kind of table (431 candidates).

A planted reference was found: 181 lines instead of 180, in `Ad hoc/2026-12-02 Set-aside folders that no program names/references to the 58 folders with a planted reference, run of 2026-12-02 12.33 (output of find_what_relies_on_the_set_aside_folders.py --plant-reference).txt`. The 431 candidates were screened for words that state a dependency ("kept because", "needs", "read by", "would have to", "restore" and others); none stated one for the 53.

The seven documents named in the question:
- `SOURCES.md` and `Measures catalogue.md` name none of the 58.
- `Measures register.tsv` and `Measures register (readable view).md` name none, but row P01 states the count of G3.
- `AI use and decision record.md`, `File index.md` and `Work in progress.md` name many of them, as history of what was set aside and why. They also hold the open point on the four checks of 2026-11-30 (entry 460 and the section of 21:24 on 2026-11-30 of `Work in progress.md`), which is G1.

## 3. The checks of notes, run today on the files of this computer

`Ad hoc/2026-12-02 Set-aside folders that no program names/run_the_checks_of_notes.py` ran the 23 check programs of `Ad hoc/`. It left out the column check, which writes a profile into a file that git holds. 11 checks pass and 12 do not (`Ad hoc/2026-12-02 Set-aside folders that no program names/status of the checks of notes on the files of this computer, run of 2026-12-02 12.32 (output of run_the_checks_of_notes.py).txt`):
- **4 are the checks of the notes of 2026-11-30 of G1:**
  - the description of the information estimates: "refused", because 3 companies of the draw are neither given nor in the frame by the files on disk now;
  - the note and the answer on the keyed draw: both stop on a company that is no longer in the state rebuilt now;
  - the options for a coverage rule: 9 of 150 checks fail, for example 16,171 covered companies stated and 15,755 found.
- **4 are checks of notes of 2026-11-27.** They fail on the company list, the profit table, the key and the prices as they stand now (21,317 companies then, 20,901 now), or on a raw file of DBnomics with a series that has no dimension REF_AREA. The extraction check of that day also needs the argument `--variant`; given it, it stops on company 1281216, which has since been left out (`Companies left out of the collection.tsv`). The company lists of earlier dates are kept as set-aside files in `Processed data/Company list/`, not in the 58 folders. Whether these checks would pass on the tables of that day was not tried.
- **1** needs a setting it was not given: `Ad hoc/2026-11-26 Search methods/check_spot_check_answers.py` reads the environment variable SEARCH_METHODS_DATA.
- **2 checks of notes of 2026-12-01** fail because several saved outputs now begin with a name they look for. They read outputs, not tables.
- **1**, the check of the note on the pipeline recheck, fails on one count: the programs and folders of `Ad hoc/` and the programs of `General tools/`, which grew with today's new programs.

## 4. What a deletion would change

- **The pipeline:** no step, check or test would change (section 0).
- **G1 to G3:** the losses of section 0, for the folders deleted.
- **The helper files:** the rows and items that name a deleted folder would name a path that is no longer on disk. The helper check warns on each path in backticks that is not on disk, so they would need an update saying when and why the folder was deleted. The decision record's entries stay as written.
- **No copy left:** the 58 folders are not in git, so a deletion cannot be undone from the repository.
- **Disk:** the 53 free 1,424.5 MB and all 58 free 1,673.8 MB. This disk had 15.5 GB free at 12:33.

## 5. Options (the student's to choose; the AI recommends none unless asked)

1. Keep all 58.
2. Delete the 53, and keep the 5 folders of G1 to G3 (249.3 MB).
3. Delete all 58. The four checks of 2026-11-30 could then never be run again, the three decisions of G2 could not be worked out again from their tables, and the count of register row P01 would have no record on disk.
4. Another set of folders, named by the student.

Separately, the open point on those checks stays the student's: whether the four checks of 2026-11-30 are changed to read the kept tables. If they are not, G1 no longer gives a reason to keep its two folders, but G2 still does.

## 6. Limits of this answer

- The groups are the AI's reading of the hits, the records and the times of the files.
- A run that was given a folder on its command line, and whose output was not saved, would not be found.
- The search covers the files on this computer, not the history of git.
- The time-stamp candidates were screened by words, not each read in full.

## 7. Added 2026-12-02 at 12:45: the 53 folders moved into the trash (decision record, entry 515)

- **The order:** at the student's order of 12:38:12, "Delete files that are known to be unnecessary.", the 53 folders of section 0 were moved into the user's trash (`~/.local/share/Trash`) between 12:41 and 12:42. The 5 folders of G1 to G3 stay where they were.
- **Before the move:** `Ad hoc/2026-12-02 Set-aside folders that no program names/list_the_folders_to_move_to_the_trash.py` listed the 53 folders by the rules of this note. It wrote the table of their 381 files (1,493,688,880 bytes), each with its SHA-256: `Ad hoc/2026-12-02 Set-aside folders that no program names/files of the 53 set-aside folders before their move to the trash (output of list_the_folders_to_move_to_the_trash.py).tsv`.
- **The check:** `Ad hoc/2026-12-02 Set-aside folders that no program names/check_the_move_to_the_trash.py` passes 5 of 5 checks. Every file is in the trash with the same bytes and SHA-256, and every entry of the trash records the place it came from.
- **One name too long:** one folder's name was too long for the trash's record. It lies in the trash, under its own name, inside the folder "a set-aside folder whose name is too long for the trash (2026-12-02)".
- **Restoring:** the folders can be restored from the trash until it is emptied. Their space is freed only then.
- **The pipeline:** `General tools/run_pipeline.py status` finds every required prerequisite of its 26 steps.
- **The helper files:**
  - the 50 rows of `File index.md` that named the moved folders were taken out and kept word for word in `Ad hoc/2026-12-02 Set-aside folders that no program names/rows of File index.md taken out with the 53 folders moved to the trash (output of remove_the_index_rows_of_the_moved_folders.py).md`;
  - six lines of `File index.md`, `Folder guide.md` and `Collection coverage.md` now say that their folders were moved;
  - six entries of the decision record still name moved folders: entries are not edited, so the helper check warns about them.
