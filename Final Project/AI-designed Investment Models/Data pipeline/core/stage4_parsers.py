"""Pure-stdlib, bounded-memory parsers for Stage 4 primary government, central-bank, multilateral, and verified public academic datasets (Fed Board DDP XML zips & TIPS CSV, Taiwan CBC SDMX-JSON, fixed OECD CLI CSV, U.S. Treasury Fiscal Data JSON, ECB CISS CSV, Baker-Bloom-Davis EPU XLSX, Caldara-Iacoviello GPR XLS, Welch-Goyal XLSX excluding FRED/Bloomberg columns, Kenneth French factor CSV zips, and Shiller CAPE XLS).

Written on 2026-12-14 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.5, 10, 13.1, and 20.3 (Option A). Zero third-party dependencies; bounded RAM.
"""
import csv
import datetime
import io
import itertools
import json
import math
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from core.locks import WINDOW_END_MONTH, WINDOW_START_MONTH

# Welch & Goyal compliance guardrail (Entries 202-203): NEVER consume post-2022 FRED/Bloomberg columns
WELCH_GOYAL_FORBIDDEN_COLS = frozenset({"lty", "ltr", "corpr"})


def _parse_finite_float(raw):
    text = str(raw if raw is not None else "").replace(",", "").strip()
    if not text or text in ("--", "-", "NA", "N/A", "NaN", "nan", "None", "null", "ND", "."):
        return None
    try:
        v = float(text)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def read_ole2_workbook_stream(data):
    """Extracts the BIFF8 `Workbook` (or `Book`) binary stream from an OLE2 Compound Binary File (`.xls`). Pure function."""
    if not isinstance(data, (bytes, bytearray)) or len(data) < 512 or data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("Not a valid OLE2 .xls binary stream")
    sec_shift = struct.unpack_from("<H", data, 30)[0]
    sec_size = 1 << sec_shift
    first_dir_sec = struct.unpack_from("<I", data, 48)[0]
    first_difat_sec = struct.unpack_from("<I", data, 68)[0]
    difat = list(struct.unpack_from("<109I", data, 76))

    dsec = first_difat_sec
    seen_d = set()
    while dsec < 0xFFFFFFFA and dsec not in seen_d:
        seen_d.add(dsec)
        off = (dsec + 1) * sec_size
        if off + sec_size > len(data):
            break
        ents = struct.unpack_from(f"<{sec_size // 4}I", data, off)
        difat.extend(ents[:-1])
        dsec = ents[-1]

    fat = []
    for fsec in difat:
        if fsec >= 0xFFFFFFFA:
            break
        off = (fsec + 1) * sec_size
        if off + sec_size <= len(data):
            fat.extend(struct.unpack_from(f"<{sec_size // 4}I", data, off))

    def _read_chain(start_sec):
        chunks = []
        s = start_sec
        seen = set()
        while s < 0xFFFFFFFA and s not in seen and s < len(fat):
            seen.add(s)
            off = (s + 1) * sec_size
            chunks.append(data[off : off + sec_size])
            s = fat[s]
        return b"".join(chunks)

    dir_bytes = _read_chain(first_dir_sec)
    for i in range(0, len(dir_bytes), 128):
        entry = dir_bytes[i : i + 128]
        if len(entry) < 128:
            break
        name_len = struct.unpack_from("<H", entry, 64)[0]
        name = entry[: max(0, name_len - 2)].decode("utf-16-le", errors="ignore")
        if name.lower() in ("workbook", "book"):
            start_s = struct.unpack_from("<I", entry, 116)[0]
            size = struct.unpack_from("<I", entry, 120)[0]
            return _read_chain(start_s)[:size]
    raise ValueError("Workbook stream not found inside OLE2 container")


def _decode_biff8_rk(rk_val):
    is_mul100 = bool(rk_val & 1)
    is_int = bool(rk_val & 2)
    if is_int:
        v = float(struct.unpack("<i", struct.pack("<I", rk_val))[0] >> 2)
    else:
        raw = struct.pack("<II", 0, rk_val & 0xFFFFFFFC)
        v = struct.unpack("<d", raw)[0]
    return v / 100.0 if is_mul100 else v


def parse_biff8_xls_sheets(wb_bytes, *, target_sheets=None):
    """Parses BIFF8 `Workbook` bytes into `{sheet_name: {row_idx: {col_idx: val}}}` (numbers, RK, MULRK, SST strings, cached IEEE formula results). Pure function."""
    pos = 0
    n = len(wb_bytes)
    sheets_meta = []
    sst = []
    while pos + 4 <= n:
        rec_id, rec_len = struct.unpack_from("<HH", wb_bytes, pos)
        pos += 4
        rec_data = wb_bytes[pos : pos + rec_len]
        pos += rec_len
        if rec_id == 0x0085 and len(rec_data) >= 8:  # BOUNDSHEET
            bs_off = struct.unpack_from("<I", rec_data, 0)[0]
            slen = rec_data[6]
            flags = rec_data[7]
            if flags & 1:
                sname = rec_data[8 : 8 + 2 * slen].decode("utf-16-le", errors="replace")
            else:
                sname = rec_data[8 : 8 + slen].decode("latin-1", errors="replace")
            sheets_meta.append((sname, bs_off))
        elif rec_id == 0x00FC and len(rec_data) >= 8:  # SST + CONTINUE
            segs = [rec_data]
            while pos + 4 <= n:
                nid, nlen = struct.unpack_from("<HH", wb_bytes, pos)
                if nid != 0x003C:
                    break
                pos += 4
                segs.append(wb_bytes[pos : pos + nlen])
                pos += nlen
            num_unique = struct.unpack_from("<I", segs[0], 4)[0]
            si, off = 0, 8

            def _need(k):
                nonlocal si, off
                out = bytearray()
                while k > 0 and si < len(segs):
                    take = min(k, len(segs[si]) - off)
                    out.extend(segs[si][off : off + take])
                    off += take
                    k -= take
                    if off >= len(segs[si]):
                        si += 1
                        off = 0
                return bytes(out)

            def _read_chars(cch, is_u16):
                nonlocal si, off
                parts = []
                rem = cch
                while rem > 0 and si < len(segs):
                    if off >= len(segs[si]):
                        si += 1
                        if si >= len(segs):
                            break
                        is_u16 = bool(segs[si][0] & 1)
                        off = 1
                    bpc = 2 if is_u16 else 1
                    take = min(rem, (len(segs[si]) - off) // bpc)
                    chunk = segs[si][off : off + take * bpc]
                    parts.append(chunk.decode("utf-16-le" if is_u16 else "latin-1", errors="replace"))
                    off += take * bpc
                    rem -= take
                return "".join(parts)

            for _ in range(num_unique):
                if si >= len(segs):
                    break
                if off >= len(segs[si]):
                    si += 1
                    off = 0
                    if si >= len(segs):
                        break
                hdr = _need(3)
                if len(hdr) < 3:
                    break
                cch, fl = struct.unpack("<HB", hdr)
                rt = struct.unpack("<H", _need(2))[0] if (fl & 8) else 0
                ext = struct.unpack("<I", _need(4))[0] if (fl & 4) else 0
                sst.append(_read_chars(cch, bool(fl & 1)))
                if rt:
                    _need(4 * rt)
                if ext:
                    _need(ext)
        elif rec_id == 0x000A:
            break

    allowed = set(target_sheets) if target_sheets is not None else None
    result = {}
    for sname, start_off in sheets_meta:
        if allowed is not None and sname not in allowed:
            continue
        rows = {}
        p = start_off
        while p + 4 <= n:
            rid, rlen = struct.unpack_from("<HH", wb_bytes, p)
            p += 4
            rd = wb_bytes[p : p + rlen]
            p += rlen
            if rid == 0x000A:
                break
            elif rid == 0x0203 and rlen >= 14:  # NUMBER
                r, c = struct.unpack_from("<HH", rd, 0)
                rows.setdefault(r, {})[c] = struct.unpack_from("<d", rd, 6)[0]
            elif rid == 0x027E and rlen >= 10:  # RK
                r, c = struct.unpack_from("<HH", rd, 0)
                rows.setdefault(r, {})[c] = _decode_biff8_rk(struct.unpack_from("<I", rd, 6)[0])
            elif rid == 0x00BD and rlen >= 10:  # MULRK
                r, c_first = struct.unpack_from("<HH", rd, 0)
                c_last = struct.unpack_from("<H", rd, rlen - 2)[0]
                for idx_c in range(c_last - c_first + 1):
                    rk = struct.unpack_from("<I", rd, 4 + idx_c * 6 + 2)[0]
                    rows.setdefault(r, {})[c_first + idx_c] = _decode_biff8_rk(rk)
            elif rid == 0x00FD and rlen >= 10:  # LABELSST
                r, c = struct.unpack_from("<HH", rd, 0)
                sst_i = struct.unpack_from("<I", rd, 6)[0]
                if sst_i < len(sst):
                    rows.setdefault(r, {})[c] = sst[sst_i]
            elif rid == 0x0006 and rlen >= 14:  # FORMULA cached float
                r, c = struct.unpack_from("<HH", rd, 0)
                if rd[12:14] != b"\xff\xff":
                    rows.setdefault(r, {})[c] = struct.unpack_from("<d", rd, 6)[0]
        result[sname] = rows
    return result


def _xlsx_col_ref_to_idx(cell_ref):
    col = 0
    for ch in cell_ref:
        if ch.isalpha():
            col = col * 26 + (ord(ch.upper()) - ord("A") + 1)
        else:
            break
    return max(0, col - 1)


def select_single_zip_member(zf, *, suffix, label=""):
    """Deterministically selects a single ZIP archive member matching `suffix` (excluding `__MACOSX/` entries); fails closed with a descriptive reason on zero or ambiguous matches instead of blind `[0]` indexing. Pure function."""
    sfx = str(suffix or "").lower()
    matches = [
        name for name in zf.namelist()
        if not name.startswith("__MACOSX/") and not name.endswith("/") and name.lower().endswith(sfx)
    ]
    if len(matches) == 1:
        return matches[0], None
    if not matches:
        return None, f"{label or 'zip'}:missing_member_suffix_{suffix}"
    return None, f"{label or 'zip'}:ambiguous_{len(matches)}_members_suffix_{suffix}"


def _resolve_xlsx_sheet_path(zf, *, sheet_name=None, sheet_index_1based=1):
    """Resolves the OOXML worksheet XML path strictly via `xl/workbook.xml` + `xl/_rels/workbook.xml.rels` when `sheet_name` is supplied, failing closed without positional fallback on mismatch. Pure function."""
    names = set(zf.namelist())
    if sheet_name is None:
        sxml = f"xl/worksheets/sheet{int(sheet_index_1based)}.xml"
        if sxml not in names:
            return None, f"missing_worksheet_index:{sheet_index_1based}"
        return sxml, None

    if "xl/workbook.xml" not in names or "xl/_rels/workbook.xml.rels" not in names:
        return None, f"missing_ooxml_workbook_or_rels_for_sheet:{sheet_name}"

    wanted = str(sheet_name).strip()
    try:
        wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
        rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
    except ET.ParseError:
        return None, f"malformed_ooxml_metadata_for_sheet:{wanted}"

    rel_id = None
    for el in wb_root.iter():
        if el.tag.endswith("}sheet") or el.tag == "sheet":
            if str(el.attrib.get("name") or "").strip() == wanted:
                rel_id = (
                    el.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                    or el.attrib.get("r:id")
                    or el.attrib.get("id")
                )
                break
    if not rel_id:
        return None, f"missing_sheet_name:{wanted}"

    target = None
    for el in rels_root.iter():
        if (el.tag.endswith("}Relationship") or el.tag == "Relationship") and el.attrib.get("Id") == rel_id:
            target = str(el.attrib.get("Target") or "").strip()
            break
    if not target:
        return None, f"missing_sheet_relationship:{wanted}:{rel_id}"

    norm = target.lstrip("/")
    sxml = norm if norm.startswith("xl/") else f"xl/{norm}"
    if sxml not in names:
        return None, f"missing_sheet_target_xml:{wanted}:{sxml}"
    return sxml, None


def parse_xlsx_sheet_rows(xlsx_path, *, sheet_name=None, sheet_index_1based=1, return_audit=False):
    """Parses one sheet of a `.xlsx` workbook into a list of `{col_idx: str_value}` rows using pure stdlib (`zipfile` + `ET`), resolving `sheet_name` strictly via `workbook.xml` + `workbook.xml.rels` with zero positional fallback. Bounded memory."""
    p = Path(xlsx_path)
    audit = {"file": p.name, "sheet_name": sheet_name, "schema_mismatches": []}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return ([], audit) if return_audit else []
    with zipfile.ZipFile(p) as zf:
        ss = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss:
                ss.append("".join(t.text or "" for t in si.iter() if t.tag.endswith("t")))
        sxml, err = _resolve_xlsx_sheet_path(zf, sheet_name=sheet_name, sheet_index_1based=sheet_index_1based)
        if err:
            audit["schema_mismatches"].append(err)
            return ([], audit) if return_audit else []
        rows = []
        with zf.open(sxml) as fh:
            for ev, el in ET.iterparse(fh, events=("end",)):
                if el.tag.endswith("}row") or el.tag == "row":
                    rmap = {}
                    for col_pos, c in enumerate(el):
                        ref = c.attrib.get("r", "")
                        cidx = _xlsx_col_ref_to_idx(ref) if ref else col_pos
                        t = c.attrib.get("t", "")
                        if t == "inlineStr":
                            v = "".join(x.text or "" for x in c.iter() if x.tag.endswith("t"))
                        else:
                            v_el = next((ch for ch in c if ch.tag.endswith("}v") or ch.tag == "v"), None)
                            v = v_el.text if (v_el is not None and v_el.text is not None) else ""
                            if t == "s" and v.isdigit():
                                idx = int(v)
                                v = ss[idx] if idx < len(ss) else ""
                        rmap[cidx] = v
                    rows.append(rmap)
                    el.clear()
        return (rows, audit) if return_audit else rows


def load_fed_ddp_xml_series(zip_path, wanted_series_names, *, return_audit=False):
    """Streams a Federal Reserve Board DDP XML zip (`*_data.xml`) with bounded RAM via strict single-member zip selection and extracts `{series_name: {period_key: float}}` strictly for `wanted_series_names`, rejecting any `<Obs>` whose `OBS_STATUS` attribute is present and `!= 'A'`."""
    p = Path(zip_path)
    wanted = set(wanted_series_names)
    out = {}
    audit = {"file": p.name, "schema_mismatches": [], "missing_series": []}
    if not p.is_file() or not wanted:
        if not p.is_file():
            audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    with zipfile.ZipFile(p) as zf:
        xml_member, err = select_single_zip_member(zf, suffix="_data.xml", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (out, audit) if return_audit else out
        with zf.open(xml_member) as fh:
            for ev, el in ET.iterparse(fh, events=("end",)):
                if el.tag.endswith("Series"):
                    sn = el.attrib.get("SERIES_NAME", "")
                    if sn in wanted:
                        ser = {}
                        last_tp = {}
                        for ch in el:
                            if ch.tag.endswith("Obs"):
                                obs_status = str(ch.attrib.get("OBS_STATUS") or "").strip().upper()
                                if obs_status and obs_status != "A":
                                    continue
                                tp = str(ch.attrib.get("TIME_PERIOD") or "").strip()
                                v = _parse_finite_float(ch.attrib.get("OBS_VALUE"))
                                if v is None or len(tp) < 7:
                                    continue
                                if "-Q" in tp and len(tp) == 7:
                                    yr, qn = int(tp[:4]), int(tp[6])
                                    ym = f"{yr:04d}-{qn * 3:02d}"
                                else:
                                    ym = tp[:7]
                                if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                                    if ym not in last_tp or tp >= last_tp[ym]:
                                        last_tp[ym] = tp
                                        ser[ym] = v
                        if len(ser) > len(out.get(sn, {})):
                            out[sn] = ser
                    el.clear()
    missing = sorted(wanted - set(out))
    if missing:
        audit["missing_series"] = missing
        audit["schema_mismatches"].append(f"{p.name}:missing_series:{','.join(missing)}")
    return (out, audit) if return_audit else out


def load_fed_tips_monthly(csv_path, *, return_audit=False):
    """Aggregates daily Fed Board `feds200805.csv` TIPS real yields (`TIPSY10`) & breakeven inflation (`BKEVEN10`) to calendar-month arithmetic averages using exact `math.fsum`. Pure given file."""
    p = Path(csv_path)
    audit = {"file": p.name, "schema_mismatches": [], "tips_months": 0, "bkeven_months": 0}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (({}, {}), audit) if return_audit else ({}, {})
    tips10_b = {}
    bkeven10_b = {}
    with open(p, encoding="utf-8", errors="replace", newline="") as fh:
        header = None
        for line in fh:
            if line.startswith("Date,"):
                header = [c.strip() for c in line.strip().split(",")]
                break
        if not header or "TIPSY10" not in header or "BKEVEN10" not in header:
            audit["schema_mismatches"].append(f"{p.name}:missing_required_columns_Date_TIPSY10_BKEVEN10")
            return (({}, {}), audit) if return_audit else ({}, {})
        dt_i = header.index("Date")
        t10_i = header.index("TIPSY10")
        bk10_i = header.index("BKEVEN10")
        for row in csv.reader(fh):
            if len(row) <= max(dt_i, t10_i, bk10_i):
                continue
            ds = row[dt_i].strip()
            if len(ds) < 7:
                continue
            ym = ds[:7]
            if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
                continue
            tv = _parse_finite_float(row[t10_i])
            if tv is not None:
                tips10_b.setdefault(ym, []).append(tv)
            bv = _parse_finite_float(row[bk10_i])
            if bv is not None:
                bkeven10_b.setdefault(ym, []).append(bv)
    tips_out = {ym: math.fsum(vs) / len(vs) for ym, vs in tips10_b.items() if vs}
    bk_out = {ym: math.fsum(vs) / len(vs) for ym, vs in bkeven10_b.items() if vs}
    audit["tips_months"] = len(tips_out)
    audit["bkeven_months"] = len(bk_out)
    if not tips_out or not bk_out:
        audit["schema_mismatches"].append(f"{p.name}:empty_tips_or_bkeven_series")
    res = (tips_out, bk_out)
    return (res, audit) if return_audit else res


def _natural_sort_key(text):
    """Natural numeric sort key (`Table1 < Table2 < Table10`). Pure function."""
    return tuple((0, int(tok)) if tok.isdigit() else (1, tok) for tok in re.split(r"(\d+)", str(text)))


def load_cbc_taiwan_table(json_path, *, return_audit=False):
    """Parses a Taiwan Central Bank (`cpx.cbc.gov.tw`) JSON file into `(col_names, {col_name: {YYYY-MM: float}})` using natural dimension key order and strict row-width enforcement (`len(row) == len(cols) + 1`). Pure given file."""
    p = Path(json_path)
    audit = {"file": p.name, "schema_mismatches": [], "cbc_row_width_mismatch": 0}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return ([], {}, audit) if return_audit else ([], {})
    doc = json.loads(p.read_text(encoding="utf-8"))
    data = doc.get("data", {})
    st = data.get("structure", {})
    ds = data.get("dataSets", [])
    if not isinstance(st, dict) or not st or not isinstance(ds, list):
        audit["schema_mismatches"].append(f"{p.name}:invalid_structure_or_datasets")
        return ([], {}, audit) if return_audit else ([], {})
    dims = [[str(x.get("data", "")).strip() for x in st[k]] for k in sorted(st.keys(), key=_natural_sort_key)]
    cols = [" | ".join(prod) for prod in itertools.product(*dims)]
    out = {c: {} for c in cols}
    expected_len = len(cols) + 1
    for row in ds:
        if not isinstance(row, list) or len(row) != expected_len:
            audit["cbc_row_width_mismatch"] += 1
            continue
        dt_raw = str(row[0]).strip()
        if "M" in dt_raw and len(dt_raw) == 7 and dt_raw[:4].isdigit() and dt_raw[5:7].isdigit():
            ym = f"{dt_raw[:4]}-{dt_raw[5:7]}"
        elif len(dt_raw) == 6 and dt_raw.isdigit():
            ym = f"{dt_raw[:4]}-{dt_raw[4:6]}"
        else:
            continue
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        for i, col_name in enumerate(cols):
            fv = _parse_finite_float(row[i + 1])
            if fv is not None:
                out[col_name][ym] = fv
    if audit["cbc_row_width_mismatch"]:
        audit["schema_mismatches"].append(f"{p.name}:row_width_mismatch={audit['cbc_row_width_mismatch']}")
    return (cols, out, audit) if return_audit else (cols, out)


def load_oecd_cli_multi(csv_path, *, return_audit=False):
    """Loads OECD SDMX `DF_CLI` CSV into `{iso2: {YYYY-MM: float}}` while strictly enforcing required header columns, expected SDMX dimension tags (`FREQ=M`, `MEASURE=LI`, `ADJUSTMENT=AA`, `UNIT_MEASURE=IX` when present), and duplicate-key conflict detection. Pure given file."""
    p = Path(csv_path)
    out = {}
    audit = {
        "file": p.name,
        "schema_mismatches": [],
        "oecd_rejected_tag_rows": 0,
        "oecd_duplicate_key_rows": 0,
    }
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    iso_map = {
        "USA": "US",
        "CAN": "CA",
        "JPN": "JP",
        "GBR": "GB",
        "KOR": "KR",
        "DEU": "DE",
        "EA19": "XM",
        "EA20": "XM",
        "AUS": "AU",
        "CHE": "CH",
        "CHN": "CN",
        "MEX": "MX",
        "BRA": "BR",
        "IND": "IN",
        "ZAF": "ZA",
        "ISR": "IL",
        "CHL": "CL",
        "ARG": "AR",
        "HKG": "HK",
        "SGP": "SG",
        "MYS": "MY",
        "TWN": "TW",
    }
    seen_ref_area_tp = set()
    required_sdmx_tags = {
        "FREQ": "M",
        "MEASURE": "LI",
        "ADJUSTMENT": "AA",
        "UNIT_MEASURE": "IX",
    }
    with open(p, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        flds = set(reader.fieldnames or [])
        if not {"REF_AREA", "TIME_PERIOD", "OBS_VALUE"} <= flds:
            audit["schema_mismatches"].append(f"{p.name}:missing_required_columns")
            return (out, audit) if return_audit else out
        present_tag_cols = [(c, exp) for c, exp in required_sdmx_tags.items() if c in flds]
        for row in reader:
            tag_ok = True
            for col, exp in present_tag_cols:
                if str(row.get(col) or "").strip().upper() != exp:
                    tag_ok = False
                    break
            if not tag_ok:
                audit["oecd_rejected_tag_rows"] += 1
                continue
            ref_area = str(row.get("REF_AREA") or "").strip().upper()
            area = iso_map.get(ref_area)
            tp = str(row.get("TIME_PERIOD") or "").strip()
            v = _parse_finite_float(row.get("OBS_VALUE"))
            if area and len(tp) == 7 and v is not None and WINDOW_START_MONTH <= tp <= WINDOW_END_MONTH:
                if (ref_area, tp) in seen_ref_area_tp:
                    audit["oecd_duplicate_key_rows"] += 1
                    continue
                seen_ref_area_tp.add((ref_area, tp))
                area_map = out.setdefault(area, {})
                if tp in area_map:
                    # Prefer canonical EA19 over EA20 if both map to XM without counting as duplicate same-series key
                    if ref_area == "EA19":
                        area_map[tp] = v
                    continue
                area_map[tp] = v
    if audit["oecd_rejected_tag_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:rejected_sdmx_tag_rows={audit['oecd_rejected_tag_rows']}")
    if audit["oecd_duplicate_key_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:duplicate_key_rows={audit['oecd_duplicate_key_rows']}")
    return (out, audit) if return_audit else out


def load_ecb_ciss_monthly(csv_path, *, return_audit=False):
    """Aggregates daily ECB CISS systemic stress CSV to monthly averages using exact `math.fsum`. Pure given file."""
    p = Path(csv_path)
    audit = {"file": p.name, "schema_mismatches": [], "months": 0}
    buckets = {}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return ({}, audit) if return_audit else {}
    with open(p, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        flds = set(reader.fieldnames or [])
        if not {"TIME_PERIOD", "OBS_VALUE"} <= flds:
            audit["schema_mismatches"].append(f"{p.name}:missing_required_columns_TIME_PERIOD_OBS_VALUE")
            return ({}, audit) if return_audit else {}
        for row in reader:
            tp = str(row.get("TIME_PERIOD") or "").strip()
            v = _parse_finite_float(row.get("OBS_VALUE"))
            if len(tp) >= 7 and v is not None:
                ym = tp[:7]
                if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                    buckets.setdefault(ym, []).append(v)
    out = {ym: math.fsum(vs) / len(vs) for ym, vs in buckets.items() if vs}
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_series")
    return (out, audit) if return_audit else out


def load_treasury_avg_ir_notes(json_path, *, return_audit=False):
    """Extracts monthly average interest rate on marketable U.S. Treasury Notes from Fiscal Data JSON. Pure given file."""
    p = Path(json_path)
    audit = {"file": p.name, "schema_mismatches": [], "months": 0}
    out = {}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        audit["schema_mismatches"].append(f"{p.name}:invalid_json:{exc}")
        return (out, audit) if return_audit else out
    rows = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(rows, list):
        audit["schema_mismatches"].append(f"{p.name}:missing_data_list")
        return (out, audit) if return_audit else out
    for row in rows:
        if str(row.get("security_desc") or "").strip() != "Treasury Notes":
            continue
        rd = str(row.get("record_date") or "").strip()
        v = _parse_finite_float(row.get("avg_interest_rate_amt"))
        if len(rd) >= 7 and v is not None:
            ym = rd[:7]
            if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                out[ym] = v
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_treasury_notes_series")
    return (out, audit) if return_audit else out


def load_epu_monthly(xlsx_path, *, sheet_name=None, value_col=None, return_audit=False):
    """Loads Baker-Bloom-Davis US or Global monthly EPU XLSX into `{YYYY-MM: float}` strictly by OOXML `sheet_name` and exact header tags (`Year`, `Month`, and `value_col`), failing closed without positional fallback on mismatch. Pure given file."""
    p = Path(xlsx_path)
    audit = {"file": p.name, "sheet_name": sheet_name, "value_col": value_col, "schema_mismatches": []}
    out = {}
    if not value_col:
        audit["schema_mismatches"].append(f"{p.name}:missing_required_value_col")
        return (out, audit) if return_audit else out
    if sheet_name is None:
        if not p.is_file():
            audit["schema_mismatches"].append(f"missing_file:{p.name}")
            return (out, audit) if return_audit else out
        with zipfile.ZipFile(p) as zf:
            if "xl/workbook.xml" not in zf.namelist():
                audit["schema_mismatches"].append(f"{p.name}:missing_workbook_xml")
                return (out, audit) if return_audit else out
            wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
            s_names = [
                str(el.attrib.get("name") or "").strip()
                for el in wb_root.iter()
                if el.tag.endswith("}sheet") or el.tag == "sheet"
            ]
        if len(s_names) != 1 or not s_names[0]:
            audit["schema_mismatches"].append(f"{p.name}:ambiguous_or_missing_sheet_name:{s_names}")
            return (out, audit) if return_audit else out
        resolved_sheet = s_names[0]
    else:
        resolved_sheet = str(sheet_name).strip()

    rows, x_audit = parse_xlsx_sheet_rows(xlsx_path, sheet_name=resolved_sheet, return_audit=True)
    audit["schema_mismatches"].extend(x_audit["schema_mismatches"])
    if not rows:
        return (out, audit) if return_audit else out

    hdr_idx = None
    yr_col = mo_col = val_col = None
    for idx, rmap in enumerate(rows[:15]):
        hdr = {str(v).strip(): c for c, v in rmap.items() if str(v).strip()}
        if "Year" in hdr and "Month" in hdr and value_col in hdr:
            hdr_idx = idx
            yr_col, mo_col, val_col = hdr["Year"], hdr["Month"], hdr[value_col]
            break
    if hdr_idx is None:
        audit["schema_mismatches"].append(f"{p.name}:{resolved_sheet}:missing_expected_tags(Year,Month,{value_col})")
        return (out, audit) if return_audit else out

    for rmap in rows[hdr_idx + 1:]:
        yr_v = _parse_finite_float(rmap.get(yr_col))
        mo_v = _parse_finite_float(rmap.get(mo_col))
        val = _parse_finite_float(rmap.get(val_col))
        if yr_v is None or mo_v is None or val is None:
            continue
        yr, mo = int(round(yr_v)), int(round(mo_v))
        if 1946 <= yr <= 2026 and 1 <= mo <= 12:
            ym = f"{yr:04d}-{mo:02d}"
            if WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH:
                out[ym] = val
    return (out, audit) if return_audit else out


def load_gpr_monthly(xls_path, *, return_audit=False):
    """Loads Caldara & Iacoviello `data_gpr_export.xls` via pure-stdlib BIFF8 parser into `{series_key: {YYYY-MM: float}}` for `GPR`, `GPRH`, and all `GPRC_<ISO3>` columns present in `Sheet1`. Pure given file."""
    p = Path(xls_path)
    audit = {"file": p.name, "schema_mismatches": [], "series_keys": []}
    out = {"GPR": {}, "GPRH": {}}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    wb = read_ole2_workbook_stream(p.read_bytes())
    sheets = parse_biff8_xls_sheets(wb, target_sheets=("Sheet1",))
    rows = sheets.get("Sheet1", {})
    if 0 not in rows:
        audit["schema_mismatches"].append(f"{p.name}:missing_Sheet1_header_row")
        return (out, audit) if return_audit else out
    hdr = {str(v).strip(): c for c, v in rows[0].items() if isinstance(v, str) and str(v).strip()}
    m_col = hdr.get("month")
    if m_col is None:
        audit["schema_mismatches"].append(f"{p.name}:missing_month_column")
        return (out, audit) if return_audit else out
    want_cols = tuple(sorted(k for k in hdr if k in ("GPR", "GPRH") or k.startswith("GPRC_")))
    for req_base in ("GPR", "GPRH"):
        if req_base not in hdr:
            audit["schema_mismatches"].append(f"{p.name}:missing_column_{req_base}")
    for k in want_cols:
        out.setdefault(k, {})
    col_map = {k: hdr[k] for k in want_cols}
    excel_epoch = datetime.date(1899, 12, 30)
    for ridx in sorted(rows):
        if ridx == 0:
            continue
        rmap = rows[ridx]
        serial = _parse_finite_float(rmap.get(m_col))
        if serial is None or serial < 1.0:
            continue
        dt = excel_epoch + datetime.timedelta(days=int(round(serial)))
        ym = f"{dt.year:04d}-{dt.month:02d}"
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        for k, ci in col_map.items():
            fv = _parse_finite_float(rmap.get(ci))
            if fv is not None:
                out[k][ym] = fv
    audit["series_keys"] = sorted(k for k, v in out.items() if v)
    if not audit["series_keys"]:
        audit["schema_mismatches"].append(f"{p.name}:empty_gpr_series")
    return (out, audit) if return_audit else out


def load_welch_goyal_monthly(xlsx_path, *, sheet_name="Monthly", return_audit=False):
    """Loads Welch & Goyal `Monthly` sheet by exact OOXML sheet name strictly EXCLUDING post-2022 FRED/Bloomberg columns (`lty`, `ltr`, `corpr`), returning `{wg_baa_aaa_spread, wg_svar, wg_ntis}` maps `{YYYY-MM: float}`. Pure given file."""
    p = Path(xlsx_path)
    out = {"wg_baa_aaa_spread": {}, "wg_svar": {}, "wg_ntis": {}}
    audit = {"file": p.name, "sheet_name": sheet_name, "schema_mismatches": []}
    rows, x_audit = parse_xlsx_sheet_rows(xlsx_path, sheet_name=sheet_name, return_audit=True)
    audit["schema_mismatches"].extend(x_audit["schema_mismatches"])
    if not rows:
        return (out, audit) if return_audit else out
    hdr = {str(v).strip(): c for c, v in rows[0].items() if str(v).strip()}
    # Enforce compliance guardrail explicitly (exact & case-insensitive column matching)
    for k in list(hdr):
        if k.lower() in WELCH_GOYAL_FORBIDDEN_COLS:
            hdr.pop(k, None)
    ym_c = hdr.get("yyyymm")
    aaa_c = hdr.get("AAA")
    baa_c = hdr.get("BAA")
    svar_c = hdr.get("svar")
    ntis_c = hdr.get("ntis")
    if ym_c is None:
        audit["schema_mismatches"].append(f"{p.name}:{sheet_name}:missing_yyyymm_header")
        return (out, audit) if return_audit else out
    for req_col in ("AAA", "BAA", "svar", "ntis"):
        if req_col not in hdr:
            audit["schema_mismatches"].append(f"{p.name}:{sheet_name}:missing_col_{req_col}")
    for rmap in rows[1:]:
        ym_raw = str(rmap.get(ym_c) or "").strip()
        if ym_raw.endswith(".0"):
            ym_raw = ym_raw[:-2]
        if len(ym_raw) != 6 or not ym_raw.isdigit():
            continue
        ym = f"{ym_raw[:4]}-{ym_raw[4:6]}"
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        aaa = _parse_finite_float(rmap.get(aaa_c)) if aaa_c is not None else None
        baa = _parse_finite_float(rmap.get(baa_c)) if baa_c is not None else None
        if aaa is not None and baa is not None:
            out["wg_baa_aaa_spread"][ym] = (baa - aaa) * 100.0  # decimal -> percentage points matching Fed spreads
        sv = _parse_finite_float(rmap.get(svar_c)) if svar_c is not None else None
        if sv is not None:
            out["wg_svar"][ym] = sv
        nt = _parse_finite_float(rmap.get(ntis_c)) if ntis_c is not None else None
        if nt is not None:
            out["wg_ntis"][ym] = nt
    return (out, audit) if return_audit else out


def load_ken_french_monthly_zip(zip_path, *, return_audit=False):
    """Loads a Kenneth French monthly factor CSV zip (`F-F_Research_Data_5_Factors`, `F-F_Momentum_Factor`, `Asia_Pacific_ex_Japan_5_Factors`) via strict single-member zip selection into `{YYYY-MM: {col_name: float}}`, stopping cleanly before the Annual Factors section and treating `-99.99` as missing. Pure given file."""
    p = Path(zip_path)
    out = {}
    audit = {"file": p.name, "schema_mismatches": []}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    with zipfile.ZipFile(p) as zf:
        csv_name, err = select_single_zip_member(zf, suffix=".csv", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (out, audit) if return_audit else out
        lines = zf.read(csv_name).decode("utf-8-sig", errors="replace").splitlines()
    cols = None
    in_monthly = False
    for line in lines:
        s = line.strip()
        if not s:
            if in_monthly and out:
                break  # End of monthly block (before Annual Factors block)
            continue
        parts = [x.strip() for x in s.split(",")]
        if not in_monthly:
            if len(parts) >= 2 and parts[0] == "" and any(c in ("Mkt-RF", "Mom", "SMB", "HML") for c in parts[1:]):
                cols = [c.strip() for c in parts[1:]]
                in_monthly = True
            continue
        ym_raw = parts[0].strip()
        if len(ym_raw) != 6 or not ym_raw.isdigit():
            if out:
                break
            continue
        ym = f"{ym_raw[:4]}-{ym_raw[4:6]}"
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        rec = {}
        for i, cname in enumerate(cols):
            if i + 1 < len(parts):
                fv = _parse_finite_float(parts[i + 1])
                if fv is not None and fv > -99.0:
                    rec[cname] = fv
        if rec:
            out[ym] = rec
    if not in_monthly or not cols:
        audit["schema_mismatches"].append(f"{p.name}:missing_monthly_factor_header")
    return (out, audit) if return_audit else out


def load_shiller_cape_monthly(xls_path, *, return_audit=False):
    """Loads Robert Shiller `ie_data.xls` (`Data` sheet) via pure-stdlib BIFF8 parser using dynamic stacked header tag lookup (`Date`, `CAPE` w/o `TR`/`Excess`, `Excess CAPE Yield`) instead of hardcoded row/column indices, failing closed on tag mismatch. Pure given file."""
    p = Path(xls_path)
    cape_map = {}
    ecy_map = {}
    audit = {"file": p.name, "schema_mismatches": []}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (cape_map, ecy_map, audit) if return_audit else (cape_map, ecy_map)
    wb = read_ole2_workbook_stream(p.read_bytes())
    sheets = parse_biff8_xls_sheets(wb, target_sheets=("Data",))
    rows = sheets.get("Data", {})
    if not rows:
        audit["schema_mismatches"].append(f"{p.name}:missing_Data_sheet")
        return (cape_map, ecy_map, audit) if return_audit else (cape_map, ecy_map)

    hdr_row = None
    for ridx in sorted(rows):
        if ridx > 25:
            break
        vals = rows[ridx].values()
        if hdr_row is not None and any(
            isinstance(v, (int, float)) and not isinstance(v, bool) and 1800.0 <= float(v) <= 2100.0
            for v in vals
        ):
            break
        if any(str(v).strip() == "Date" for v in vals):
            hdr_row = ridx
    if hdr_row is None:
        audit["schema_mismatches"].append(f"{p.name}:missing_Date_header_row")
        return (cape_map, ecy_map, audit) if return_audit else (cape_map, ecy_map)

    all_cols = sorted({ci for ri in range(hdr_row + 1) if ri in rows for ci in rows[ri]})
    stacked = {}
    leaf = {}
    for ci in all_cols:
        parts = [
            " ".join(str(rows[ri][ci]).strip().split()).lower()
            for ri in range(hdr_row + 1)
            if ri in rows and ci in rows[ri] and str(rows[ri][ci]).strip()
        ]
        stacked[ci] = " ".join(parts)
        leaf[ci] = " ".join(str(rows[hdr_row].get(ci, "")).strip().split())

    date_cols = [ci for ci in all_cols if leaf[ci] == "Date"]
    cape_cols = [
        ci for ci in all_cols
        if leaf[ci] == "CAPE"
        and "p/e10" in stacked[ci]
        and "tr " not in f" {stacked[ci]} "
        and "excess" not in stacked[ci]
    ]
    ecy_cols = [
        ci for ci in all_cols
        if "excess" in stacked[ci] and "cape" in stacked[ci] and "yield" in stacked[ci]
    ]

    if len(date_cols) != 1:
        audit["schema_mismatches"].append(f"{p.name}:date_col_mismatch:{date_cols}")
        return (cape_map, ecy_map, audit) if return_audit else (cape_map, ecy_map)
    if len(cape_cols) != 1:
        audit["schema_mismatches"].append(f"{p.name}:cape_col_mismatch:{cape_cols}")
    if len(ecy_cols) != 1:
        audit["schema_mismatches"].append(f"{p.name}:excess_cape_yield_col_mismatch:{ecy_cols}")

    dt_col = date_cols[0]
    cape_col = cape_cols[0] if len(cape_cols) == 1 else None
    ecy_col = ecy_cols[0] if len(ecy_cols) == 1 else None

    for ridx in sorted(rows):
        if ridx <= hdr_row:
            continue
        rmap = rows[ridx]
        dt_val = _parse_finite_float(rmap.get(dt_col))
        if dt_val is None or dt_val < 1946.0 or dt_val > 2027.0:
            continue
        yr = int(math.floor(dt_val))
        mo = int(round((dt_val - yr) * 100.0))
        if not (1 <= mo <= 12):
            continue
        ym = f"{yr:04d}-{mo:02d}"
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        if cape_col is not None:
            cv = _parse_finite_float(rmap.get(cape_col))
            if cv is not None and cv > 0.0:
                cape_map[ym] = cv
        if ecy_col is not None:
            ev = _parse_finite_float(rmap.get(ecy_col))
            if ev is not None:
                ecy_map[ym] = ev
    return (cape_map, ecy_map, audit) if return_audit else (cape_map, ecy_map)


def load_treasury_mts_deficit_ratio_12m(json_path, *, return_audit=False):
    """Computes trailing 12-month U.S. Treasury Monthly Treasury Statement (MTS Table 1) deficit/surplus as % of gross outlays (`math.fsum(dfct) / math.fsum(outly) * 100.0`) from Fiscal Data JSON. Matches `classification_desc` month name to `record_calendar_month` and keeps the highest `sequence_number_cd` (current FY `2.x` over prior FY `1.x`). Pure given file."""
    p = Path(json_path)
    audit = {"file": p.name, "schema_mismatches": [], "months": 0}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return ({}, audit) if return_audit else {}
    month_name_to_num = {
        "january": 1,
        "february": 2,
        "march": 3,
        "april": 4,
        "may": 5,
        "june": 6,
        "july": 7,
        "august": 8,
        "september": 9,
        "october": 10,
        "november": 11,
        "december": 12,
    }
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        audit["schema_mismatches"].append(f"{p.name}:invalid_json:{exc}")
        return ({}, audit) if return_audit else {}
    rows = doc.get("data") if isinstance(doc, dict) else None
    if not isinstance(rows, list):
        audit["schema_mismatches"].append(f"{p.name}:missing_data_list")
        return ({}, audit) if return_audit else {}
    best_by_ym = {}
    for row in rows:
        cls_name = str(row.get("classification_desc") or "").strip().lower()
        cls_m = month_name_to_num.get(cls_name)
        if cls_m is None:
            continue
        try:
            rec_m = int(str(row.get("record_calendar_month") or "").strip())
        except ValueError:
            continue
        if rec_m != cls_m:
            continue
        rd = str(row.get("record_date") or "").strip()
        if len(rd) < 7 or rd[4] != "-" or not (rd[:4].isdigit() and rd[5:7].isdigit()):
            continue
        ym = rd[:7]
        outly = _parse_finite_float(row.get("current_month_gross_outly_amt"))
        dfct = _parse_finite_float(row.get("current_month_dfct_sur_amt"))
        if outly is None or dfct is None:
            continue
        seq_raw = str(row.get("sequence_number_cd") or "").strip()
        seq_parts = tuple(int(part) for part in seq_raw.split(".") if part.isdigit())
        prev = best_by_ym.get(ym)
        if prev is None or seq_parts >= prev[0]:
            best_by_ym[ym] = (seq_parts, outly, dfct)

    out = {}
    for ym in sorted(best_by_ym):
        if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
            continue
        yr, mo = int(ym[:4]), int(ym[5:7])
        win_outly = []
        win_dfct = []
        complete = True
        for k in range(12):
            ny, nm0 = divmod(yr * 12 + (mo - 1) - k, 12)
            ym_k = f"{ny:04d}-{nm0 + 1:02d}"
            item = best_by_ym.get(ym_k)
            if item is None:
                complete = False
                break
            win_outly.append(item[1])
            win_dfct.append(item[2])
        if not complete:
            continue
        sum_outly = math.fsum(win_outly)
        if sum_outly > 0.0:
            out[ym] = (math.fsum(win_dfct) / sum_outly) * 100.0
    audit["months"] = len(out)
    if not out:
        audit["schema_mismatches"].append(f"{p.name}:empty_mts_12m_series")
    return (out, audit) if return_audit else out


def load_bls_direct_v1_json(json_path, expected_series_ids, *, return_audit=False):
    """Parses BLS Public Data API v1 JSON into `{series_id: {YYYY-MM: float}}`, skipping `M13` annual rows and validating `REQUEST_SUCCEEDED` + expected `seriesID` tags. Pure given file."""
    p = Path(json_path)
    want_ids = tuple(expected_series_ids)
    out = {sid: {} for sid in want_ids}
    audit = {"file": p.name, "schema_mismatches": [], "series_counts": {}}
    if not p.is_file():
        audit["schema_mismatches"].append(f"missing_file:{p.name}")
        return (out, audit) if return_audit else out
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        audit["schema_mismatches"].append(f"{p.name}:invalid_json:{exc}")
        return (out, audit) if return_audit else out
    if not isinstance(doc, dict) or doc.get("status") != "REQUEST_SUCCEEDED":
        audit["schema_mismatches"].append(f"{p.name}:bad_bls_status:{doc.get('status') if isinstance(doc, dict) else type(doc).__name__}")
        return (out, audit) if return_audit else out
    series_list = (doc.get("Results") or {}).get("series")
    if not isinstance(series_list, list):
        audit["schema_mismatches"].append(f"{p.name}:missing_Results_series_list")
        return (out, audit) if return_audit else out
    seen_ids = set()
    for s_obj in series_list:
        if not isinstance(s_obj, dict):
            continue
        sid = str(s_obj.get("seriesID") or "").strip()
        if not sid:
            continue
        seen_ids.add(sid)
        if sid not in out:
            continue
        for item in s_obj.get("data", []):
            yr_s = str(item.get("year") or "").strip()
            per_s = str(item.get("period") or "").strip()
            if not yr_s.isdigit() or len(yr_s) != 4:
                continue
            if per_s == "M13":
                continue
            if not (len(per_s) == 3 and per_s.startswith("M") and per_s[1:].isdigit()):
                audit["schema_mismatches"].append(f"{p.name}:{sid}:unexpected_period:{per_s}")
                continue
            mo = int(per_s[1:])
            if not (1 <= mo <= 12):
                continue
            ym = f"{yr_s}-{mo:02d}"
            if not (WINDOW_START_MONTH <= ym <= WINDOW_END_MONTH):
                continue
            fv = _parse_finite_float(item.get("value"))
            if fv is not None:
                out[sid][ym] = fv
    for sid in want_ids:
        if sid not in seen_ids:
            audit["schema_mismatches"].append(f"{p.name}:missing_seriesID:{sid}")
        audit["series_counts"][sid] = len(out[sid])
    return (out, audit) if return_audit else out
