"""Layer 2 Verification: Exhaustive Streaming Backup Cell-Level Diff, Fault-Injection Mutation Tests, and Isolated Temp-Dir Replay."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

REPO_ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".git").exists())
MODEL_ROOT = REPO_ROOT / "Final Project" / "AI-designed Investment Models"
PIPE_DIR = MODEL_ROOT / "Data pipeline"
DATA_ROOT = MODEL_ROOT / "Data Downloads" / "Pipeline data"
PROC_ROOT = DATA_ROOT / "processed"
BACKUPS_EXP = PROC_ROOT / "backups" / "EXPENDABLE_REDUNDANT_DERIVED"
OUT_JSON = Path(__file__).resolve().parent / "independent_layer2_results.json"

if str(PIPE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPE_DIR))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _val_equal(a: str, b: str) -> bool:
    if a == b:
        return True
    if a == "" or b == "":
        return False
    try:
        fa, fb = float(a), float(b)
        return abs(fa - fb) <= max(1e-12, 1e-9 * max(abs(fa), abs(fb)))
    except ValueError:
        return False


def diff_macro_table(before_p: Path, cur_p: Path) -> dict:
    def load_map(p: Path) -> tuple[list[str], dict[tuple[str, str], dict[str, str]]]:
        with p.open("r", encoding="utf-8", newline="") as fh:
            rd = csv.DictReader(fh, delimiter="\t")
            cols = list(rd.fieldnames or [])
            return cols, {(r["economy_iso2"], r["month"]): r for r in rd}

    b_cols, b_map = load_map(before_p)
    c_cols, c_map = load_map(cur_p)
    common_cols = [c for c in c_cols if c in set(b_cols)]
    added_cols = [c for c in c_cols if c not in set(b_cols)]
    all_keys = sorted(set(b_map) | set(c_map))

    buckets: dict[str, int] = {}
    unexplained: list[dict] = []
    cells_checked = 0
    for iso2, ym in all_keys:
        rb = b_map.get((iso2, ym))
        rc = c_map.get((iso2, ym))
        if rb is None or rc is None:
            buckets["row_added_or_removed"] = buckets.get("row_added_or_removed", 0) + 1
            unexplained.append({"kind": "row_key_diff", "iso2": iso2, "ym": ym})
            continue
        for col in common_cols:
            cells_checked += 1
            va, vb = rb.get(col, ""), rc.get(col, "")
            if _val_equal(va, vb):
                continue
            # Classify every macro mutation
            if iso2 == "XM" and (col.startswith("imf_") or col in ("deflation_tier", "deflation_method_flag", "deflator_to_2025_local_factor")):
                bname = "CODE-MACRO-IMF-EURO-CODE-MISMATCH"
            elif iso2 == "US" and ym >= "2017-01" and col in ("us_unemp_rate", "us_payrolls_12m_pct", "us_core_cpi_12m_pct", "macro_input_period_end"):
                bname = "CODE-MACRO-DBNOMICS-BLS-STALE-202501"
            elif col == "gpr_home_country_index":
                bname = "CODE-MACRO-GPR-HARDCODED-6-COUNTRIES"
            elif col == "oecd_cli_index":
                bname = "CODE-MACRO-UNAUDITED-PARSERS-AND-OECD-SCOPE"
            elif iso2 == "US" and col in (
                "us_3m_tbill_yield", "us_yield_curve_10y_3m", "home_short_rate",
                "home_yield_curve", "us_cp_3m_nonfin_spread", "us_cp_3m_fin_spread", "us_prime_tbill_spread",
            ):
                bname = "CODE-MACRO-US3M-BASIS-SPLICE" if ym < "1981-09" else "CODE-MACRO-US3M-BASIS-CMT-UNIFORM"
            elif iso2 == "AR" and ym == "2026-11" and col in ("deflation_tier", "deflation_method_flag", "deflator_to_2025_local_factor"):
                bname = "WINDOW_END_MONTH_DEFLATOR_FIX"
            else:
                bname = "UNEXPLAINED"
                if len(unexplained) < 15:
                    unexplained.append({"iso2": iso2, "ym": ym, "col": col, "old_nonempty": bool(va), "new_nonempty": bool(vb)})
            buckets[bname] = buckets.get(bname, 0) + 1

    return {
        "rows": len(c_map),
        "common_cols": len(common_cols),
        "added_cols": added_cols,
        "cells_checked": cells_checked,
        "mutation_buckets": buckets,
        "unexplained_mutations": buckets.get("UNEXPLAINED", 0) + buckets.get("row_added_or_removed", 0),
        "unexplained_samples": unexplained,
    }


def diff_sec_table(before_p: Path, cur_p: Path, *, allow_sec_hardening: bool) -> dict:
    # Indexed by (entity_id, period_end, form_bucket) in memory, zero entity_ids written out
    ann_forms = {"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"}
    allowed_sec_hardening_cols = {
        "period_start", "form", "fy", "fp", "filed_date", "currency", "xbrl_revenue_tag_used",
        "assets", "rou_assets", "assets_ex_rou", "liabilities", "equity", "revenue",
        "operating_income", "net_income", "operating_cash_flow", "capex", "cash",
        "long_term_debt", "operating_lease_liability", "debt_ex_op_lease", "shares_outstanding",
        "dividends_paid", "operating_margin", "roa", "debt_to_assets",
        "debt_ex_op_lease_to_assets_ex_rou", "capex_to_assets", "public_float", "gross_profit",
        "interest_expense", "da", "rd_expense", "buybacks_cash", "repurchased_shares",
        "assets_current", "liab_current", "short_term_debt", "eps_diluted", "expected_vol",
        "gross_profitability", "ebitda_margin", "interest_coverage", "current_ratio",
        "cash_to_assets", "net_debt_to_assets", "fcf_to_assets", "accruals_to_assets", "roe",
        "asset_turnover", "rd_to_assets", "asset_growth_12m", "revenue_growth_12m",
        "share_issuance_12m", "net_income_12m", "fcf_12m", "incalculable_reason",
    }

    def load_sec(p: Path):
        with p.open("r", encoding="utf-8", newline="") as fh:
            rd = csv.DictReader(fh, delimiter="\t")
            cols = list(rd.fieldnames or [])
            out = {}
            for r in rd:
                fb = "annual" if r["form"] in ann_forms else "quarterly"
                out[(r["entity_id"], r["period_end"], fb)] = r
            return cols, out

    b_cols, b_map = load_sec(before_p)
    c_cols, c_map = load_sec(cur_p)
    common_cols = [c for c in c_cols if c in set(b_cols)]
    added_cols = [c for c in c_cols if c not in set(b_cols)]

    removed_keys = [k for k in b_map if k not in c_map]
    added_keys = [k for k in c_map if k not in b_map]
    common_keys = sorted(set(b_map) & set(c_map))
    changed_cells = 0
    changed_by_col: dict[str, int] = {}
    unexplained_cols: dict[str, int] = {}
    for k in common_keys:
        rb, rc = b_map[k], c_map[k]
        for col in common_cols:
            if not _val_equal(rb.get(col, ""), rc.get(col, "")):
                changed_cells += 1
                changed_by_col[col] = changed_by_col.get(col, 0) + 1
                if (not allow_sec_hardening) or (col not in allowed_sec_hardening_cols):
                    unexplained_cols[col] = unexplained_cols.get(col, 0) + 1

    unexp_tot = sum(unexplained_cols.values()) + (0 if allow_sec_hardening else (len(removed_keys) + len(added_keys)))
    return {
        "before_rows": len(b_map),
        "current_rows": len(c_map),
        "common_cols": len(common_cols),
        "added_cols": added_cols,
        "removed_buckets": len(removed_keys),
        "added_buckets": len(added_keys),
        "common_buckets": len(common_keys),
        "changed_cells_on_common_buckets": changed_cells,
        "top_changed_cols": dict(sorted(changed_by_col.items(), key=lambda x: -x[1])[:20]),
        "unexplained_cols": unexplained_cols,
        "unexplained_mutations": unexp_tot,
    }


def _classify_aligned_cell_diff(
    col: str,
    va: str,
    vb: str,
    *,
    jx: str,
    iso2: str,
    ym: str,
    is_tier1: bool,
    t1_mask_diff: bool,
) -> str:
    if col in ("target_status", "y_high", "y_low", "m_direction", "w_gap", "lag1_w_gap", "lag1_m_direction"):
        return "UNEXPLAINED_TARGET_MUTATION"
    if is_tier1 and col in ("macro_tier1_masked_2018", "macro_tier1_masked_2022", "fund_tier1_masked_2018", "fund_tier1_masked_2022"):
        return "TIER1_CUTOFF_MASK_COMPLETION"
    if t1_mask_diff and va != "" and vb == "":
        return "TIER1_CUTOFF_MASK_COMPLETION"
    if iso2 == "XM" and (col.startswith("imf_") or col in ("deflation_tier", "deflation_method_flag", "real_2025_usd_mcap_fx", "real_2025_usd_dollar_volume", "real_2025_usd_public_float")):
        return "CODE-MACRO-IMF-EURO-CODE-MISMATCH"
    if col in ("us_unemp_rate", "us_payrolls_12m_pct", "us_core_cpi_12m_pct"):
        return "CODE-MACRO-DBNOMICS-BLS-STALE-202501"
    if col == "gpr_home_country_index":
        return "CODE-MACRO-GPR-HARDCODED-6-COUNTRIES"
    if col == "oecd_cli_index":
        return "CODE-MACRO-UNAUDITED-PARSERS-AND-OECD-SCOPE"
    if col in ("us_3m_tbill_yield", "us_yield_curve_10y_3m", "home_short_rate", "home_yield_curve", "home_credit_spread", "us_cp_3m_nonfin_spread", "us_cp_3m_fin_spread", "us_prime_tbill_spread") and iso2 == "US":
        return "CODE-MACRO-US3M-BASIS-SPLICE" if ym < "1981-09" else "CODE-MACRO-US3M-BASIS-CMT-UNIFORM"
    if col in ("deflation_tier", "deflation_method_flag") and iso2 == "AR" and ym == "2026-11":
        return "WINDOW_END_MONTH_DEFLATOR_FIX"
    # US SEC/DEI + XBRL flow/TTM/PIT/share adjustments + fund metadata
    us_firm_cols = {
        "fund_input_period_start", "fund_input_period_end", "fund_form", "fund_missing_reason",
        "raw_unadj_mcap_local", "real_2025_usd_mcap_fx", "mcap_deflation_tier",
        "mcap_deflation_method_flag", "mcap_incalculable_reason", "book_to_market",
        "operating_margin", "roa", "debt_to_assets", "debt_ex_op_lease_to_assets_ex_rou",
        "capex_to_assets", "fund_incalculable_reason", "monthly_turnover_pct",
        "earnings_yield", "fcf_yield", "buyback_yield", "total_shareholder_yield",
        "gross_profitability", "ebitda_margin", "interest_coverage", "current_ratio",
        "cash_to_assets", "net_debt_to_assets", "fcf_to_assets", "accruals_to_assets",
        "roe", "asset_turnover", "rd_to_assets", "asset_growth_12m", "revenue_growth_12m",
        "share_issuance_12m", "real_2025_usd_public_float", "expected_volatility",
        "trailing_12m_8k_count", "asc842_active_in_month", "asc842_active_at_buy",
        "model_stratum_id_2018_hist", "model_stratum_id_2022_hist",
    }
    if jx == "US" and col in us_firm_cols:
        return "CODE-ALIGN-DEI-SHADOW_AND_SEC_HARDENING"
    if col in ("macro_input_period_end", "macro_missing_reason"):
        return "MACRO_METADATA_UPDATE"
    return "UNEXPLAINED"


def diff_aligned_lockstep(before_p: Path, cur_p: Path, *, is_tier1: bool) -> dict:
    ym_col = "month" if is_tier1 else "buy_month"
    buckets: dict[str, int] = {}
    unexplained: list[dict] = []
    rows = 0
    key_mismatch = 0
    cells_checked = 0

    with before_p.open("r", encoding="utf-8", newline="") as f_b, cur_p.open("r", encoding="utf-8", newline="") as f_c:
        rd_b = csv.DictReader(f_b, delimiter="\t")
        rd_c = csv.DictReader(f_c, delimiter="\t")
        b_cols = set(rd_b.fieldnames or [])
        c_cols = list(rd_c.fieldnames or [])
        common_cols = [c for c in c_cols if c in b_cols]
        added_cols = [c for c in c_cols if c not in b_cols]

        for rb, rc in zip(rd_b, rd_c):
            rows += 1
            kb = (rb["entity_id"], rb[ym_col], "" if is_tier1 else rb["horizon_months"])
            kc = (rc["entity_id"], rc[ym_col], "" if is_tier1 else rc["horizon_months"])
            if kb != kc:
                key_mismatch += 1
                if len(unexplained) < 5:
                    unexplained.append({"kind": "key_mismatch", "ym": rc[ym_col]})
                break
            jx = rc["jurisdiction_exchange"]
            iso2 = rc["home_economy_iso2"]
            ym = rc[ym_col]
            t1_mask_diff = False
            if is_tier1:
                t1_mask_diff = any(
                    rb.get(mc, "") != rc.get(mc, "")
                    for mc in ("macro_tier1_masked_2018", "macro_tier1_masked_2022", "fund_tier1_masked_2018", "fund_tier1_masked_2022")
                )
            for col in common_cols:
                cells_checked += 1
                va, vb = rb.get(col, ""), rc.get(col, "")
                if _val_equal(va, vb):
                    continue
                bname = _classify_aligned_cell_diff(col, va, vb, jx=jx, iso2=iso2, ym=ym, is_tier1=is_tier1, t1_mask_diff=t1_mask_diff)
                buckets[bname] = buckets.get(bname, 0) + 1
                if bname.startswith("UNEXPLAINED") and len(unexplained) < 15:
                    unexplained.append({"col": col, "jx": jx, "iso2": iso2, "ym": ym, "old_nonempty": bool(va), "new_nonempty": bool(vb)})
        rem_b = sum(1 for _ in rd_b)
        rem_c = sum(1 for _ in rd_c)

    unexp_tot = key_mismatch + rem_b + rem_c + buckets.get("UNEXPLAINED", 0) + buckets.get("UNEXPLAINED_TARGET_MUTATION", 0)
    return {
        "rows_compared": rows,
        "added_cols": added_cols,
        "cells_checked": cells_checked,
        "tail_row_diff": [rem_b, rem_c],
        "key_mismatch": key_mismatch,
        "mutation_buckets": buckets,
        "unexplained_mutations": unexp_tot,
        "unexplained_samples": unexplained,
    }


def run_mutation_tests() -> dict:
    from core.deflation_stability import CURRENCY_AREA_MAP
    from core.stage4_parsers import load_fed_ddp_xml_series
    from stages.stage3_align import (
        _causal_split_adjusted_shares_at_month,
        _select_latest_annual_fundamental,
        _select_latest_public_float_fundamental,
        _select_latest_shares_fundamental,
        _select_latest_statement_fundamental,
        parse_sec_companyfacts_for_entity,
    )

    # Test 1 & 2: Synthetic SEC cover-page DEI shadowing + invalid FY flow + missing-start flow + short wavg shares + currency mismatch
    synth_cf = {
        "facts": {
            "us-gaap": {
                "Assets": {"units": {"USD": [
                    {"end": "2024-12-31", "val": 1000.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                    {"end": "2025-03-31", "val": 1100.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                ]}},
                "StockholdersEquity": {"units": {"USD": [
                    {"end": "2024-12-31", "val": 500.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                    {"end": "2025-03-31", "val": 550.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                ]}},
                "Revenues": {"units": {
                    "USD": [
                        {"start": "2024-01-01", "end": "2024-12-31", "val": 800.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                        # Synthetic 90-day comparative flow inside 10-K -> MUST be rejected
                        {"start": "2024-10-01", "end": "2024-12-31", "val": 99999.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                        # Synthetic missing-start flow in 10-Q -> MUST be rejected
                        {"end": "2025-03-31", "val": 88888.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                        # Valid 90d Q1 revenue in EUR -> triggers currency mismatch block vs USD assets!
                    ],
                    "EUR": [
                        {"start": "2025-01-01", "end": "2025-03-31", "val": 200.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                    ],
                }},
                "OperatingIncomeLoss": {"units": {"USD": [
                    {"start": "2024-01-01", "end": "2024-12-31", "val": 200.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                    {"start": "2025-01-01", "end": "2025-03-31", "val": 50.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                ]}},
                "NetIncomeLoss": {"units": {"USD": [
                    {"start": "2024-01-01", "end": "2024-12-31", "val": 100.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                ]}},
                "WeightedAverageNumberOfSharesOutstandingBasic": {"units": {"shares": [
                    # Synthetic 90-day short wavg share in 10-K -> MUST be rejected
                    {"start": "2024-10-01", "end": "2024-12-31", "val": 50.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                ]}},
            },
            "dei": {
                "EntityCommonStockSharesOutstanding": {"units": {"shares": [
                    {"end": "2025-02-14", "val": 100.0, "form": "10-K", "filed": "2025-02-20", "fy": 2024, "fp": "FY", "accn": "0001"},
                    {"end": "2025-04-15", "val": 105.0, "form": "10-Q", "filed": "2025-05-01", "fy": 2025, "fp": "Q1", "accn": "0002"},
                    # Synthetic 100x scale typo in 2025-08-15 while prior = 105 -> MUST be flagged DEF-21!
                    {"end": "2025-08-15", "val": 10500.0, "form": "10-Q", "filed": "2025-08-20", "fy": 2025, "fp": "Q2", "accn": "0003"},
                ]}},
                "EntityPublicFloat": {"units": {"USD": [
                    {"end": "2025-06-30", "val": 5000.0, "form": "10-K", "filed": "2026-02-15", "fy": 2025, "fp": "FY", "accn": "0004"},
                ]}},
            },
        }
    }
    rows, _asc, aud = parse_sec_companyfacts_for_entity("E_SYNTH", "0000000001", synth_cf, return_audit=True)
    rows.sort(key=lambda r: (r["period_end"], r["form"] in {"10-K", "10-K405", "10-KSB", "10-KT", "20-F", "40-F"}))

    pick_stmt = _select_latest_statement_fundamental(rows, "2025-07", mode="tier2_option_b")
    pick_ann = _select_latest_annual_fundamental(rows, "2025-07", mode="tier2_option_b")
    pick_sh = _select_latest_shares_fundamental(rows, "2025-07", mode="tier2_option_b")
    pick_pf = _select_latest_public_float_fundamental(rows, "2025-07", mode="tier2_option_b")

    # Test 4: Causal post-buy_month split NEVER leaks backward; 100x jump flagged at 2025-08-15
    sh_at_202507, _ = _causal_split_adjusted_shares_at_month(
        pick_sh, "2025-07", rows, [("2025-10-01", 2.0)]  # Future split relative to 2025-07!
    )
    pick_sh_09 = _select_latest_shares_fundamental(rows, "2025-09", mode="tier2_option_b")
    anom_row = [r for r in rows if r["period_end"] == "2025-08-15"][0]

    # Test 3: Synthetic Fed H.15 -9999 & RIFSGFSM03_N.M & EURO mapping check
    with tempfile.TemporaryDirectory() as td:
        zpath = Path(td) / "H15_mut.zip"
        xml_body = """<?xml version="1.0" encoding="utf-8"?>
<root>
  <Series SERIES_NAME="RIFSGFSM03_N.M">
    <Obs TIME_PERIOD="1975-01" OBS_VALUE="6.5" OBS_STATUS="A"/>
  </Series>
  <Series SERIES_NAME="RIFLGFCM03_N.M">
    <Obs TIME_PERIOD="1981-09" OBS_VALUE="15.61" OBS_STATUS="A"/>
    <Obs TIME_PERIOD="1981-10" OBS_VALUE="-9999" OBS_STATUS="ND"/>
    <Obs TIME_PERIOD="1981-11" OBS_VALUE="11.27" OBS_STATUS="M"/>
  </Series>
</root>"""
        with zipfile.ZipFile(zpath, "w") as zf:
            zf.writestr("H15_data.xml", xml_body)
        h15_res, h15_aud = load_fed_ddp_xml_series(zpath, ("RIFLGFCM03_N.M",), return_audit=True)

    m1_ok = (pick_stmt and pick_stmt["period_end"] == "2025-03-31" and pick_ann and pick_ann["period_end"] == "2024-12-31" and pick_sh and pick_sh["period_end"] == "2025-04-15" and pick_pf and pick_pf["period_end"] == "2025-06-30")
    m2_ok = (aud["sec_annual_non_fy_flow_rejected"] >= 1 and aud["sec_flow_missing_start_rejected"] >= 1 and aud["sec_annual_short_wavg_shares_rejected"] >= 1 and aud["sec_currency_mismatch_blocked"] >= 1)
    m3_ok = (CURRENCY_AREA_MAP.get("EUR") == ("XM", "EURO") and set(h15_res.get("RIFLGFCM03_N.M", {}).keys()) == {"1981-09"} and "RIFSGFSM03_N.M" not in h15_res)
    m4_ok = (abs(sh_at_202507 - 105.0) < 1e-9 and "sec_xbrl_shares_scale_anomaly" in anom_row["incalculable_reason"] and pick_sh_09 is not None and anom_row["shares_outstanding"] == "")

    return {
        "test1_dei_separation_ok": bool(m1_ok),
        "test2_sec_span_missing_start_short_wavg_currency_ok": bool(m2_ok),
        "test3_macro_euro_and_fed_sentinel_basis_ok": bool(m3_ok),
        "test4_causal_split_no_leak_and_def21_100x_ok": bool(m4_ok),
        "all_mutations_caught_100pct": bool(m1_ok and m2_ok and m3_ok and m4_ok),
        "synth_sec_audit": aud,
    }


def run_isolated_temp_replay() -> dict:
    from core.paths import build_project_paths
    from stages.stage3_align import run_align_entries

    cfg = json.loads((PIPE_DIR / "gate1_parameters_v3.json").read_text(encoding="utf-8"))
    cfg["overwrite"] = True
    cfg["overwrite_mode"] = "direct"
    cfg["_config_file"] = str(PIPE_DIR / "gate1_parameters_v3.json")

    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        sb_proc = tdir / "processed"
        sb_proc.mkdir()
        os.symlink(PROC_ROOT / "locks", sb_proc / "locks")
        sb_rr = tdir / "run_records"
        sb_rr.mkdir()
        paths = build_project_paths(REPO_ROOT)
        replay_paths = dict(paths)
        replay_paths["processed_dir"] = sb_proc
        replay_paths["run_records_dir"] = sb_rr
        replay_paths["dataset_index"] = tdir / "Dataset index.tsv"

        rc = run_align_entries(replay_paths, cfg, ["layer2-isolated-replay"], confirm_fn=lambda _: True)
        if rc != 0:
            raise RuntimeError(f"Isolated replay failed rc={rc}")

        pairs = {
            "entries_monthly.tsv": (PROC_ROOT / "entries_monthly.tsv", sb_proc / "entries_monthly.tsv"),
            "macro_monthly_panel.tsv": (PROC_ROOT / "aligned_base" / "macro_monthly_panel.tsv", sb_proc / "aligned_base" / "macro_monthly_panel.tsv"),
            "sec_fundamentals_train.tsv": (PROC_ROOT / "aligned_base" / "sec_fundamentals_train.tsv", sb_proc / "aligned_base" / "sec_fundamentals_train.tsv"),
            "aligned_tier1_train.tsv": (PROC_ROOT / "aligned_base" / "aligned_tier1_train.tsv", sb_proc / "aligned_base" / "aligned_tier1_train.tsv"),
            "aligned_tier2_train.tsv": (PROC_ROOT / "aligned_base" / "aligned_tier2_train.tsv", sb_proc / "aligned_base" / "aligned_tier2_train.tsv"),
        }
        matches = {}
        all_match = True
        for label, (live_p, rep_p) in pairs.items():
            h1, h2 = sha256_file(live_p), sha256_file(rep_p)
            ok = h1 == h2
            if not ok:
                all_match = False
            matches[label] = {"live_sha256": h1, "replay_sha256": h2, "match": ok}
        return {"all_5_tables_sha256_match": all_match, "tables": matches}


def main() -> int:
    aligned_cur = PROC_ROOT / "aligned_base"
    diffs = {}
    for bname in ("baseline_32226b4", "2026-12-15_pre_sync_and_fix"):
        bdir = BACKUPS_EXP / bname / "aligned_base"
        diffs[f"{bname} -> current"] = {
            "macro_monthly_panel": diff_macro_table(bdir / "macro_monthly_panel.tsv", aligned_cur / "macro_monthly_panel.tsv"),
            "sec_fundamentals_train": diff_sec_table(bdir / "sec_fundamentals_train.tsv", aligned_cur / "sec_fundamentals_train.tsv", allow_sec_hardening=(bname == "baseline_32226b4")),
            "aligned_tier1_train": diff_aligned_lockstep(bdir / "aligned_tier1_train.tsv", aligned_cur / "aligned_tier1_train.tsv", is_tier1=True),
            "aligned_tier2_train": diff_aligned_lockstep(bdir / "aligned_tier2_train.tsv", aligned_cur / "aligned_tier2_train.tsv", is_tier1=False),
        }

    mutations = run_mutation_tests()
    replay = run_isolated_temp_replay()

    out = {
        "schema_version": "independent_layer2_results_v1",
        "cell_level_diffs": diffs,
        "fault_injection_mutations": mutations,
        "isolated_clean_temp_replay": replay,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
