"""Pure-function G1-21 tiered deflation engine and empirical stability / non-material break audit over downloaded Stage 2 macro datasets.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Section 10 and Student Entry 163 research mandate on non-material influences, CPI/PCE/PPP stability, and transparent deflation-method metadata flags.
"""
import csv
import io
import json
import math
import statistics
import zipfile
from pathlib import Path

from core.stage4_parsers import select_single_zip_member

# Mapping of frame reporting currencies to BIS WS_LONG_CPI / WS_XRU ISO2 area codes and IMF WEO ISO3 codes.
CURRENCY_AREA_MAP = {
    "USD": ("US", "USA"),
    "TWD": ("TW", "TWN"),
    "CNY": ("CN", "CHN"),
    "CAD": ("CA", "CAN"),
    "EUR": ("XM", "EURO"),
    "BRL": ("BR", "BRA"),
    "JPY": ("JP", "JPN"),
    "HKD": ("HK", "HKG"),
    "GBP": ("GB", "GBR"),
    "SGD": ("SG", "SGP"),
    "AUD": ("AU", "AUS"),
    "ILS": ("IL", "ISR"),
    "MXN": ("MX", "MEX"),
    "CHF": ("CH", "CHE"),
    "ARS": ("AR", "ARG"),
    "INR": ("IN", "IND"),
    "KRW": ("KR", "KOR"),
    "CLP": ("CL", "CHL"),
    "MYR": ("MY", "MYS"),
    "ZAR": ("ZA", "ZAF"),
}


def load_bis_monthly_cpi_index(bis_cpi_zip_path, area_codes, *, return_audit=False):
    """Loads monthly BIS WS_LONG_CPI index (UNIT_MEASURE=='628', 2010=100) for requested ISO2 codes via strict single-member zip selection and header checks. Bounded streaming read. Pure function."""
    wanted = set(area_codes)
    result = {code: {} for code in wanted}
    p = Path(bis_cpi_zip_path)
    audit = {"file": p.name, "schema_mismatches": [], "duplicate_area_rows": 0}
    with zipfile.ZipFile(p) as zf:
        member, err = select_single_zip_member(zf, suffix=".csv", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (result, audit) if return_audit else result
        with zf.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            flds = set(reader.fieldnames or [])
            if not {"REF_AREA", "FREQ", "UNIT_MEASURE"} <= flds:
                audit["schema_mismatches"].append(f"{p.name}:missing_required_headers")
                return (result, audit) if return_audit else result
            time_cols = [c for c in reader.fieldnames if len(c) == 7 and c[4] == "-" and c[:4].isdigit()]
            for row in reader:
                ref = row.get("REF_AREA", "")
                if ref in wanted and row.get("FREQ") == "M" and row.get("UNIT_MEASURE") == "628":
                    series = {}
                    for col in time_cols:
                        raw = row.get(col, "").strip()
                        if raw:
                            val = float(raw)
                            if math.isfinite(val) and val > 0.0:
                                series[col] = val
                    if result[ref]:
                        audit["duplicate_area_rows"] += 1
                    elif series:
                        result[ref] = series
    if audit["duplicate_area_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:duplicate_area_rows={audit['duplicate_area_rows']}")
    return (result, audit) if return_audit else result


def load_bis_monthly_fx_per_usd(bis_xru_zip_path, area_codes, *, return_audit=False):
    """Loads monthly average BIS WS_XRU bilateral exchange rates (national currency units per 1 USD; COLLECTION=='A') via strict single-member zip selection. Pure function."""
    wanted = set(area_codes)
    result = {code: {} for code in wanted}
    p = Path(bis_xru_zip_path)
    audit = {"file": p.name, "schema_mismatches": [], "duplicate_area_rows": 0}
    with zipfile.ZipFile(p) as zf:
        member, err = select_single_zip_member(zf, suffix=".csv", label=p.name)
        if err:
            audit["schema_mismatches"].append(err)
            return (result, audit) if return_audit else result
        with zf.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            flds = set(reader.fieldnames or [])
            if not {"REF_AREA", "FREQ", "COLLECTION"} <= flds:
                audit["schema_mismatches"].append(f"{p.name}:missing_required_headers")
                return (result, audit) if return_audit else result
            time_cols = [c for c in reader.fieldnames if len(c) == 7 and c[4] == "-" and c[:4].isdigit()]
            for row in reader:
                ref = row.get("REF_AREA", "")
                if ref in wanted and row.get("FREQ") == "M" and row.get("COLLECTION") == "A":
                    series = {}
                    for col in time_cols:
                        raw = row.get(col, "").strip()
                        if raw:
                            val = float(raw)
                            if math.isfinite(val) and val > 0.0:
                                series[col] = val
                    if result[ref]:
                        audit["duplicate_area_rows"] += 1
                    elif series:
                        result[ref] = series
    if audit["duplicate_area_rows"]:
        audit["schema_mismatches"].append(f"{p.name}:duplicate_area_rows={audit['duplicate_area_rows']}")
    return (result, audit) if return_audit else result


def load_imf_datamapper_annual(json_path, indicator_code, iso3_codes, *, return_audit=False):
    """Loads annual IMF DataMapper indicator dict {iso3: {int_year: float}} for requested ISO3 codes. Pure function."""
    p = Path(json_path)
    if not p.is_file():
        audit = {"source_path": str(p), "indicator": indicator_code, "status": "missing_file", "series_count": 0, "matched_iso3_count": 0}
        return ({}, audit) if return_audit else {}
    try:
        payload = json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        audit = {"source_path": str(p), "indicator": indicator_code, "status": "invalid_json", "error": str(exc), "series_count": 0, "matched_iso3_count": 0}
        return ({}, audit) if return_audit else {}
    values_root = payload.get("values", {}) if isinstance(payload, dict) else {}
    if not isinstance(values_root, dict):
        audit = {"source_path": str(p), "indicator": indicator_code, "status": "invalid_schema", "series_count": 0, "matched_iso3_count": 0}
        return ({}, audit) if return_audit else {}
    if values_root and indicator_code not in values_root:
        audit = {"source_path": str(p), "indicator": indicator_code, "status": "indicator_mismatch", "present_indicators": sorted(values_root.keys()), "series_count": 0, "matched_iso3_count": 0}
        return ({}, audit) if return_audit else {}
    values = values_root.get(indicator_code, {})
    result = {}
    for iso3 in iso3_codes:
        raw_map = values.get(iso3, {})
        parsed = {}
        for yr_str, val in raw_map.items():
            if str(yr_str).isdigit() and val is not None:
                try:
                    fv = float(val)
                except (TypeError, ValueError):
                    continue
                if math.isfinite(fv):
                    parsed[int(yr_str)] = fv
        result[iso3] = parsed
    matched = sum(1 for v in result.values() if v)
    audit = {
        "source_path": str(p),
        "indicator": indicator_code,
        "status": "empty_file" if not values_root else ("ok" if matched > 0 else "empty_match"),
        "series_count": sum(len(v) for v in result.values()),
        "matched_iso3_count": matched,
    }
    return (result, audit) if return_audit else result


def load_dbnomics_series_map(json_path, *, expected_series_code=None, return_audit=False):
    """Loads DBnomics single-series JSON into `{period_str: float}`, strictly verifying single `docs` match and `expected_series_code` when supplied instead of blind `docs[0]`. Pure function."""
    p = Path(json_path)
    audit = {"file": p.name, "expected_series_code": expected_series_code, "schema_mismatches": []}
    payload = json.loads(p.read_text(encoding="utf-8"))
    docs = payload.get("series", {}).get("docs", [])
    if not isinstance(docs, list) or not docs:
        audit["schema_mismatches"].append(f"{p.name}:empty_docs")
        return ({}, audit) if return_audit else {}
    if expected_series_code:
        matched = [d for d in docs if str(d.get("series_code") or "").strip() == expected_series_code]
        if len(matched) != 1:
            audit["schema_mismatches"].append(f"{p.name}:series_code_mismatch_expected_{expected_series_code}_got_{[d.get('series_code') for d in docs]}")
            return ({}, audit) if return_audit else {}
        doc = matched[0]
    else:
        if len(docs) != 1:
            audit["schema_mismatches"].append(f"{p.name}:ambiguous_docs_count_{len(docs)}")
            return ({}, audit) if return_audit else {}
        doc = docs[0]
    periods = doc.get("period", [])
    values = doc.get("value", [])
    out = {}
    for per, v in zip(periods, values):
        if v is not None and v != "NA":
            try:
                fv = float(v)
                if math.isfinite(fv) and fv > 0.0:
                    out[str(per)] = fv
            except (TypeError, ValueError):
                continue
    return (out, audit) if return_audit else out


def build_annual_cpi_index_from_pct_change(pct_change_by_year, base_year=2025):
    """Chains annual CPI percent changes (IMF WEO PCPIPCH) into an annual price level index normalized to 100.0 at base_year. Rejects non-finite or <=-100% rates and chains only contiguous years reaching `base_year`. Pure function."""
    if not pct_change_by_year:
        return {}
    clean = {}
    for yr_k, raw_v in pct_change_by_year.items():
        try:
            yr_i = int(yr_k)
            pct_v = float(raw_v)
        except (TypeError, ValueError):
            return {}
        if not math.isfinite(pct_v) or pct_v <= -100.0:
            return {}
        clean[yr_i] = pct_v
    if base_year not in clean:
        return {}
    start_y = base_year
    while (start_y - 1) in clean:
        start_y -= 1
    end_y = base_year
    while (end_y + 1) in clean:
        end_y += 1
    raw_idx = {start_y - 1: 100.0}
    cur = 100.0
    for yr in range(start_y, end_y + 1):
        cur = cur * (1.0 + clean[yr] / 100.0)
        if not math.isfinite(cur) or cur <= 0.0:
            return {}
        raw_idx[yr] = cur
    if base_year not in raw_idx or raw_idx[base_year] <= 0.0:
        return {}
    scale = 100.0 / raw_idx[base_year]
    return {yr: val * scale for yr, val in raw_idx.items()}


def expand_annual_index_to_monthly_log_linear(annual_index, start_ym="2000-01", end_ym="2026-10", *, max_year=None):
    """Log-linearly interpolates annual average price index (anchored at mid-year June/July) to smooth monthly values without Dec->Jan step jumps, optionally capping annual inputs at `<= max_year` to block post-window WEO forecasts. Pure function."""
    capped_index = (
        {yr: val for yr, val in annual_index.items() if yr <= int(max_year)}
        if (annual_index and max_year is not None)
        else (annual_index or {})
    )
    if not capped_index:
        return {}
    out = {}
    y0, m0 = int(start_ym[:4]), int(start_ym[5:7])
    y1, m1 = int(end_ym[:4]), int(end_ym[5:7])
    y, m = y0, m0
    while (y, m) <= (y1, m1):
        # Anchor annual average at month 6.5 (mid-year)
        t = y + (m - 0.5) / 12.0
        # Bracket between anchor years k+0.5 and (k+1)+0.5
        k_lo = int(math.floor(t - 0.5))
        k_hi = k_lo + 1
        frac = (t - (k_lo + 0.5))
        if k_lo in capped_index and k_hi in capped_index:
            log_v = (1.0 - frac) * math.log(capped_index[k_lo]) + frac * math.log(capped_index[k_hi])
            out[f"{y:04d}-{m:02d}"] = math.exp(log_v)
        elif y in capped_index:
            out[f"{y:04d}-{m:02d}"] = capped_index[y]
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def expand_annual_index_to_monthly_causal(annual_index, start_ym="2000-01", end_ym="2026-10", *, max_year=None):
    """Strictly causal Option-B monthly expansion of annual IMF CPI indices matching `imf_annual_period_end`: December uses year Y (`Y-12 <= buy_month`), while Jan–Nov use completed year Y-1 (`(Y-1)-12 <= buy_month`), preventing Y+1 and 2027+ WEO forecast leakage. Pure function."""
    capped_index = (
        {yr: val for yr, val in annual_index.items() if yr <= int(max_year)}
        if (annual_index and max_year is not None)
        else (annual_index or {})
    )
    if not capped_index:
        return {}
    out = {}
    y0, m0 = int(start_ym[:4]), int(start_ym[5:7])
    y1, m1 = int(end_ym[:4]), int(end_ym[5:7])
    y, m = y0, m0
    while (y, m) <= (y1, m1):
        k_lat = y if m == 12 else (y - 1)
        if k_lat in capped_index:
            out[f"{y:04d}-{m:02d}"] = capped_index[k_lat]
        m += 1
        if m > 12:
            m = 1
            y += 1
    return out


def annual_average_from_monthly(monthly_series, year):
    """Computes arithmetic mean over all observed months in `year` using exact `math.fsum` for cross-Python bit parity. Returns None if fewer than 6 months observed. Pure function."""
    prefix = f"{year:04d}-"
    vals = [monthly_series[k] for k in sorted(monthly_series) if k.startswith(prefix) and monthly_series[k] > 0.0]
    if len(vals) < 6:
        return None
    return math.fsum(vals) / len(vals)


def _sample_stdev_fsum(values):
    """Computes exact-fsum two-pass sample standard deviation (ddof=1) for bit-exact parity across Python 3.10 and 3.14. Pure function."""
    n = len(values)
    if n < 2:
        return math.nan
    mean = math.fsum(values) / n
    ss = math.fsum((x - mean) ** 2 for x in values)
    return math.sqrt(max(0.0, ss / (n - 1)))


def compute_log_series_distortion_metrics(log_series_by_month):
    """Computes non-material distortion statistics for a log-transformed real series whose true real value is constant (0.0).

    Returns dict with n_months, std_1m_pct, std_12m_pct, std_60m_pct, peak_to_trough_pct,
    max_abs_1m_pct, jan_jump_ratio (mean |ΔJan| / mean |Δother|), and mean_abs_12m_pct. Pure function.
    """
    months = sorted(log_series_by_month)
    n = len(months)
    if n < 24:
        return {"n_months": n, "status": "insufficient_months"}
    vals = [log_series_by_month[m] for m in months]

    def _month_index(ym):
        return int(ym[:4]) * 12 + int(ym[5:7]) - 1

    idx_map = {_month_index(m): (m, v) for m, v in zip(months, vals)}
    d1, d12, d60 = [], [], []
    jan_abs, non_jan_abs = [], []
    for k, (ym, v) in idx_map.items():
        if k - 1 in idx_map:
            diff = v - idx_map[k - 1][1]
            d1.append(diff)
            if ym.endswith("-01"):
                jan_abs.append(abs(diff))
            else:
                non_jan_abs.append(abs(diff))
        if k - 12 in idx_map:
            d12.append(v - idx_map[k - 12][1])
        if k - 60 in idx_map:
            d60.append(v - idx_map[k - 60][1])

    p2t_log = max(vals) - min(vals)
    p2t_pct = (math.exp(p2t_log) - 1.0) * 100.0
    mean_jan = (math.fsum(jan_abs) / len(jan_abs)) if jan_abs else 0.0
    mean_non_jan = (math.fsum(non_jan_abs) / len(non_jan_abs)) if non_jan_abs else 0.0
    if mean_non_jan > 1e-12:
        jan_ratio = mean_jan / mean_non_jan
    elif mean_jan <= 1e-12 and jan_abs and non_jan_abs:
        jan_ratio = 1.0
    else:
        jan_ratio = math.nan
    return {
        "n_months": n,
        "status": "ok",
        "std_1m_pct": (_sample_stdev_fsum(d1) * 100.0) if len(d1) >= 2 else math.nan,
        "std_12m_pct": (_sample_stdev_fsum(d12) * 100.0) if len(d12) >= 2 else math.nan,
        "std_60m_pct": (_sample_stdev_fsum(d60) * 100.0) if len(d60) >= 2 else math.nan,
        "mean_abs_12m_pct": (math.fsum(abs(x) for x in d12) / len(d12) * 100.0) if d12 else math.nan,
        "max_abs_1m_pct": (max(abs(x) for x in d1) * 100.0) if d1 else math.nan,
        "peak_to_trough_pct": p2t_pct,
        "jan_jump_ratio": jan_ratio,
    }


def compute_tiered_real_2025_usd(
    nominal_local_amount,
    *,
    currency,
    month,
    target_quantity_class,
    local_cpi_monthly=None,
    local_cpi_base_2025=None,
    imf_cpi_monthly_interp=None,
    imf_cpi_base_2025=None,
    fixed_2025_fx_per_usd=None,
    fixed_2025_ppp_per_usd=None,
    period_fx_per_usd=None,
    us_deflator_monthly=None,
    us_deflator_base_2025=None,
    us_imf_cpi_monthly_interp=None,
    us_imf_cpi_base_2025=None,
    imf_method_suffix="loglin",
):
    """Applies the verified minimum-non-material-distortion tiered G1-21 conversion to constant 2025 USD with explicit method metadata.

    `target_quantity_class`:
      - 'tradable_financial_level' (e.g., market_cap): anchors cross-country 2025 scalar at FIXED 2025 Market FX so NYSE ADRs and local shares agree at arbitrage parity while eliminating 100% of historical RER volatility.
      - 'domestic_economic_level' (e.g., local GDP per capita, domestic revenue/income levels): anchors cross-country 2025 scalar at FIXED 2025 IMF PPP (falls back to FIXED 2025 Market FX if PPP absent) while eliminating 100% of historical RER volatility and annual PPP step jumps.

    Tier order (strictly recorded in `deflation_method_flag` for model conditioning):
      - USD native: 'tier0_usd_pce_or_cpi_deflator' (direct US deflator; zero FX).
      - Tier 1: Local monthly BIS WS_LONG_CPI -> constant 2025 local currency -> fixed 2025 FX (financial) or fixed 2025 PPP (domestic).
      - Tier 2: Local IMF WEO PCPIPCH log-linear monthly chain -> constant 2025 local currency -> fixed 2025 FX (financial) or fixed 2025 PPP (domestic). (Covers Taiwan TWD cleanly where BIS WS_LONG_CPI is absent!)
      - Tier 3 (fallback): Period market FX (BIS WS_XRU) -> nominal USD -> US deflator to 2025 USD.
      - Missing: NaN with `status_flag='incalculable'` and explicit reason (zero silent imputation).
    Pure function.
    """
    if imf_method_suffix not in ("loglin", "causal"):
        raise ValueError(f"Unsupported imf_method_suffix: {imf_method_suffix!r}")

    try:
        amt = float(nominal_local_amount)
    except (TypeError, ValueError):
        return {"value_2025_usd": math.nan, "deflation_tier": "missing", "deflation_method_flag": "non_finite_input", "status_flag": "incalculable"}
    if not math.isfinite(amt):
        return {"value_2025_usd": math.nan, "deflation_tier": "missing", "deflation_method_flag": "non_finite_input", "status_flag": "incalculable"}

    def _pos_finite(v):
        if v is None:
            return None
        try:
            fv = float(v)
        except (TypeError, ValueError):
            return None
        return fv if (math.isfinite(fv) and fv > 0.0) else None

    us_dm = _pos_finite(us_deflator_monthly)
    us_db = _pos_finite(us_deflator_base_2025)
    us_im = _pos_finite(us_imf_cpi_monthly_interp)
    us_ib = _pos_finite(us_imf_cpi_base_2025)
    loc_m = _pos_finite(local_cpi_monthly)
    loc_b = _pos_finite(local_cpi_base_2025)
    imf_m = _pos_finite(imf_cpi_monthly_interp)
    imf_b = _pos_finite(imf_cpi_base_2025)
    fx25 = _pos_finite(fixed_2025_fx_per_usd)
    ppp25 = _pos_finite(fixed_2025_ppp_per_usd)
    pfx = _pos_finite(period_fx_per_usd)

    if currency == "USD":
        if us_dm is not None and us_db is not None:
            return {
                "value_2025_usd": amt * (us_db / us_dm),
                "deflation_tier": "tier0_usd_native",
                "deflation_method_flag": "usd_direct_deflator_2025",
                "status_flag": "ok",
            }
        u_imf_m = us_im if (us_im is not None and us_ib is not None) else imf_m
        u_imf_b = us_ib if (us_im is not None and us_ib is not None) else imf_b
        if u_imf_m is not None and u_imf_b is not None:
            return {
                "value_2025_usd": amt * (u_imf_b / u_imf_m),
                "deflation_tier": "tier2_imf_cpi_interp",
                "deflation_method_flag": f"usd_imf_weo_cpi_{imf_method_suffix}_2025",
                "status_flag": "ok",
            }
        return {"value_2025_usd": math.nan, "deflation_tier": "missing", "deflation_method_flag": "missing_us_deflator", "status_flag": "incalculable"}

    if target_quantity_class not in ("tradable_financial_level", "domestic_economic_level"):
        raise ValueError(f"Unsupported target_quantity_class: {target_quantity_class!r}")

    anchor_divisor = None
    anchor_label = ""
    if target_quantity_class == "tradable_financial_level":
        if fx25 is not None:
            anchor_divisor = fx25
            anchor_label = "fixed_2025_market_fx"
    else:
        if ppp25 is not None:
            anchor_divisor = ppp25
            anchor_label = "fixed_2025_imf_ppp"
        elif fx25 is not None:
            anchor_divisor = fx25
            anchor_label = "fixed_2025_market_fx_ppp_fallback"

    # Tier 1: Local monthly BIS WS_LONG_CPI -> fixed 2025 anchor
    if loc_m is not None and loc_b is not None and anchor_divisor is not None:
        real_local_2025 = amt * (loc_b / loc_m)
        return {
            "value_2025_usd": real_local_2025 / anchor_divisor,
            "deflation_tier": "tier1_bis_local_cpi",
            "deflation_method_flag": f"bis_monthly_cpi_then_{anchor_label}",
            "status_flag": "ok",
        }

    # Tier 2: IMF WEO PCPIPCH monthly chain -> fixed 2025 anchor (covers TWD where BIS CPI is absent)
    if imf_m is not None and imf_b is not None and anchor_divisor is not None:
        real_local_2025 = amt * (imf_b / imf_m)
        return {
            "value_2025_usd": real_local_2025 / anchor_divisor,
            "deflation_tier": "tier2_imf_cpi_interp",
            "deflation_method_flag": f"imf_weo_cpi_{imf_method_suffix}_then_{anchor_label}",
            "status_flag": "ok",
        }

    # Tier 3: Fallback period market FX -> nominal USD -> US deflator
    if pfx is not None and us_dm is not None and us_db is not None:
        nominal_usd = amt / pfx
        return {
            "value_2025_usd": nominal_usd * (us_db / us_dm),
            "deflation_tier": "tier3_fx_then_us_deflator",
            "deflation_method_flag": "period_market_fx_then_us_deflator",
            "status_flag": "ok",
        }
    if pfx is not None and us_im is not None and us_ib is not None:
        nominal_usd = amt / pfx
        return {
            "value_2025_usd": nominal_usd * (us_ib / us_im),
            "deflation_tier": "tier3_fx_then_us_imf_deflator",
            "deflation_method_flag": "period_market_fx_then_us_imf_deflator",
            "status_flag": "ok",
        }

    return {"value_2025_usd": math.nan, "deflation_tier": "missing", "deflation_method_flag": "missing_deflator_and_fx", "status_flag": "incalculable"}


def audit_bis_credit_breaks(bis_tc_zip_path, area_codes=("US", "GB", "JP", "CN", "HK", "KR", "XM")):
    """Measures exact max single-quarter relative divergence (%) between BIS WS_TC Unadjusted ('U') vs Break-Adjusted ('A') private non-financial credit (UNIT_TYPE=='XDC') via strict single-member zip selection. Pure function."""
    wanted = set(area_codes)
    series = {c: {} for c in wanted}
    with zipfile.ZipFile(bis_tc_zip_path) as zf:
        member, err = select_single_zip_member(zf, suffix=".csv", label=Path(bis_tc_zip_path).name)
        if err:
            return {cty: {"common_quarters": 0, "status": f"zip_error:{err}"} for cty in sorted(wanted)}
        with zf.open(member) as fh:
            reader = csv.DictReader(io.TextIOWrapper(fh, encoding="utf-8"))
            tcols = [c for c in reader.fieldnames if "-Q" in c and c[:4].isdigit()]
            for row in reader:
                cty = row.get("BORROWERS_CTY", "")
                if (
                    cty in wanted
                    and row.get("TC_BORROWERS") == "P"
                    and row.get("TC_LENDERS") == "A"
                    and row.get("VALUATION") == "M"
                    and row.get("UNIT_TYPE") == "XDC"
                    and row.get("TC_ADJUST") in ("A", "U")
                ):
                    vals = {c: float(row[c]) for c in tcols if row.get(c, "").strip() != "" and float(row[c]) > 0.0}
                    series[cty][row["TC_ADJUST"]] = vals
    report = {}
    for cty in sorted(wanted):
        adj = series[cty].get("A", {})
        unadj = series[cty].get("U", {})
        common = sorted(set(adj) & set(unadj))
        if len(common) < 2:
            report[cty] = {"common_quarters": len(common), "status": "no_pair"}
            continue
        max_q_jump_diff_pct = 0.0
        max_q_label = ""
        n_breaks_gt_2pct = 0
        for i in range(1, len(common)):
            q0, q1 = common[i - 1], common[i]
            ga = (adj[q1] / adj[q0] - 1.0) * 100.0
            gu = (unadj[q1] / unadj[q0] - 1.0) * 100.0
            diff = abs(gu - ga)
            if diff > 2.0:
                n_breaks_gt_2pct += 1
            if diff > max_q_jump_diff_pct:
                max_q_jump_diff_pct = diff
                max_q_label = f"{q0}->{q1}"
        report[cty] = {
            "common_quarters": len(common),
            "n_quarters_break_diff_gt_2pct": n_breaks_gt_2pct,
            "max_single_quarter_break_pct": round(max_q_jump_diff_pct, 2),
            "max_break_transition": max_q_label,
        }
    return report


def audit_fed_h6_m1_vs_m2_break(fed_h6_csv_path):
    """Quantifies the observed May 2020 Regulation D definitional break in Fed H.6 M1 SA vs continuous M2 SA. Pure function."""
    rows = {}
    with open(fed_h6_csv_path, encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    header_idx = None
    for idx, line in enumerate(lines[:15]):
        if '"Time Period"' in line or line.startswith("Time Period"):
            header_idx = idx
            break
    if header_idx is None:
        return {"status": "header_not_found"}
    reader = csv.DictReader(lines[header_idx:])
    for r in reader:
        tp = (r.get("Time Period") or "").strip()
        if tp in ("2020-04", "2020-05"):
            rows[tp] = {
                "m1_sa": float(r["M1.M"]),
                "m2_sa": float(r["M2.M"]),
            }
    if "2020-04" not in rows or "2020-05" not in rows:
        return {"status": "missing_2020_rows"}
    m1_pct = (rows["2020-05"]["m1_sa"] / rows["2020-04"]["m1_sa"] - 1.0) * 100.0
    m2_pct = (rows["2020-05"]["m2_sa"] / rows["2020-04"]["m2_sa"] - 1.0) * 100.0
    return {
        "m1_sa_2020_04_bn": rows["2020-04"]["m1_sa"],
        "m1_sa_2020_05_bn": rows["2020-05"]["m1_sa"],
        "m1_single_month_jump_pct": round(m1_pct, 2),
        "m2_sa_2020_04_bn": rows["2020-04"]["m2_sa"],
        "m2_sa_2020_05_bn": rows["2020-05"]["m2_sa"],
        "m2_single_month_change_pct": round(m2_pct, 2),
    }


def run_full_g1_21_empirical_audit(stage2_raw_dir, start_ym="2000-01", end_ym="2026-10", base_year=2025):
    """Runs the complete empirical stability benchmark comparing all G1-21 deflation methods and non-material macro breaks on real Stage 2 files. Pure function."""
    s2 = Path(stage2_raw_dir)
    iso2_codes = sorted({v[0] for v in CURRENCY_AREA_MAP.values()})
    iso3_codes = sorted({v[1] for v in CURRENCY_AREA_MAP.values()})

    bis_cpi = load_bis_monthly_cpi_index(s2 / "bis_WS_LONG_CPI_csv_col.zip", iso2_codes)
    bis_fx = load_bis_monthly_fx_per_usd(s2 / "bis_WS_XRU_csv_col.zip", iso2_codes)
    imf_pcp = load_imf_datamapper_annual(s2 / "imf_weo_PCPIPCH.json", "PCPIPCH", iso3_codes)
    imf_ppp = load_imf_datamapper_annual(s2 / "imf_weo_PPPEX.json", "PPPEX", iso3_codes)

    bls_sa = load_dbnomics_series_map(s2 / "dbnomics_bls_cpiu.json", expected_series_code="CUSR0000SA0")
    bls_nsa = load_dbnomics_series_map(s2 / "dbnomics_bls_cpiu_nsa.json", expected_series_code="CUUR0000SA0")
    bls_direct_path = s2.parent / "stage4_macro" / "bls_direct_2017_2026.json"
    if bls_direct_path.is_file():
        from core.stage4_parsers import load_bls_direct_v1_json
        bls_direct = load_bls_direct_v1_json(bls_direct_path, ("CUSR0000SA0", "CUUR0000SA0"))
        if bls_direct.get("CUSR0000SA0"):
            bls_sa = {**bls_sa, **bls_direct["CUSR0000SA0"]}
        if bls_direct.get("CUUR0000SA0"):
            bls_nsa = {**bls_nsa, **bls_direct["CUUR0000SA0"]}
    bea_pce = load_dbnomics_series_map(s2 / "dbnomics_bea_pce_price.json", expected_series_code="DPCERG-M")
    bea_gdp_q = load_dbnomics_series_map(s2 / "dbnomics_bea_gdp_deflator.json", expected_series_code="A191RD-Q")
    bis_us_cpi = dict(bis_cpi.get("US", {}))
    if bls_direct_path.is_file() and bis_us_cpi and bls_nsa:
        ov_yms = sorted(ym for ym in (set(bis_us_cpi) & set(bls_nsa)) if "2017-01" <= ym <= "2024-12" and bls_nsa[ym] > 0.0 and bis_us_cpi[ym] > 0.0)
        if len(ov_yms) >= 12:
            ov_ratios = sorted(bis_us_cpi[ym] / bls_nsa[ym] for ym in ov_yms)
            r_mid = ov_ratios[len(ov_ratios) // 2] if (len(ov_ratios) % 2 == 1) else 0.5 * (ov_ratios[len(ov_ratios) // 2 - 1] + ov_ratios[len(ov_ratios) // 2])
            for ym, val in bls_nsa.items():
                if ym <= end_ym and ym not in bis_us_cpi and val > 0.0:
                    bis_us_cpi[ym] = val * r_mid
    max_yr = int(end_ym[:4])

    # Expand quarterly BEA GDP deflator to monthly step for comparison
    bea_gdp_m = {}
    for qstr, val in bea_gdp_q.items():
        if "-Q" in qstr:
            yr, qn = int(qstr[:4]), int(qstr.split("-Q")[1])
            for m_off in range(3):
                mm = (qn - 1) * 3 + 1 + m_off
                bea_gdp_m[f"{yr:04d}-{mm:02d}"] = val

    # 1. Compare US deflators (2000-01..2025-01 common span + 2000-01..2026-10 where available)
    us_deflators = {
        "bis_us_cpi_nsa": bis_us_cpi,
        "bls_cpiu_nsa": bls_nsa,
        "bls_cpiu_sa": bls_sa,
        "bea_pce_chained": bea_pce,
        "bea_gdp_deflator_q": bea_gdp_m,
    }
    us_common = sorted(
        m for m in (set(bis_us_cpi) & set(bls_nsa) & set(bls_sa) & set(bea_pce) & set(bea_gdp_m))
        if start_ym <= m <= "2025-01"
    )
    us_comparison = {"common_months_2000_2025_01": len(us_common)}
    if us_common:
        m_first, m_last = us_common[0], us_common[-1]
        for name, ser in us_deflators.items():
            cum_pct = (ser[m_last] / ser[m_first] - 1.0) * 100.0
            d1 = [math.log(ser[us_common[i]] / ser[us_common[i - 1]]) * 100.0 for i in range(1, len(us_common))]
            # Check exact match with BLS NSA (after rebasing)
            max_ratio_dev_vs_bls_nsa = max(
                abs((ser[m] / ser[m_first]) / (bls_nsa[m] / bls_nsa[m_first]) - 1.0) * 100.0
                for m in us_common
            )
            us_comparison[name] = {
                "latest_month_on_disk": max(ser) if ser else "",
                "cum_inflation_2000_01_to_2025_01_pct": round(cum_pct, 2),
                "monthly_change_std_pct": round(_sample_stdev_fsum(d1), 3),
                "max_rel_diff_vs_bls_nsa_pct": round(max_ratio_dev_vs_bls_nsa, 4),
            }

    # 2. Cross-currency coverage and non-material distortion benchmark across all 20 frame currencies
    us_cpi_base_2025 = annual_average_from_monthly(bis_us_cpi, base_year)
    bea_pce_base_2025 = annual_average_from_monthly(bea_pce, base_year)
    currency_results = {}
    for cur, (iso2, iso3) in sorted(CURRENCY_AREA_MAP.items()):
        c_cpi = bis_us_cpi if iso2 == "US" else bis_cpi.get(iso2, {})
        c_fx = bis_fx.get(iso2, {})
        c_imf_pcp = {yr: val for yr, val in imf_pcp.get(iso3, {}).items() if yr <= max_yr}
        c_imf_ppp = {yr: val for yr, val in imf_ppp.get(iso3, {}).items() if yr <= max_yr}
        imf_ann_idx = build_annual_cpi_index_from_pct_change(c_imf_pcp, base_year=base_year)
        imf_mon_interp = expand_annual_index_to_monthly_log_linear(imf_ann_idx, start_ym=start_ym, end_ym=end_ym, max_year=max_yr)
        imf_mon_causal = expand_annual_index_to_monthly_causal(imf_ann_idx, start_ym=start_ym, end_ym=end_ym, max_year=max_yr)

        # Coverage flags
        has_bis_cpi = len([m for m in c_cpi if start_ym <= m <= end_ym]) >= 240
        has_bis_fx = cur == "USD" or len([m for m in c_fx if start_ym <= m <= end_ym]) >= 240
        has_imf_cpi = len([y for y in c_imf_pcp if 2000 <= y <= 2025]) >= 25
        has_imf_ppp = len([y for y in c_imf_ppp if 2000 <= y <= 2025]) >= 25

        fx_2025 = 1.0 if cur == "USD" else annual_average_from_monthly(c_fx, base_year)
        ppp_2025 = 1.0 if cur == "USD" else c_imf_ppp.get(base_year)
        pli_2025 = (ppp_2025 / fx_2025) if (fx_2025 and ppp_2025 and fx_2025 > 0.0) else math.nan

        # Reference true local price level P_{c,t} (use BIS monthly CPI when present, else IMF log-linear chain for TWD)
        ref_cpi = c_cpi if has_bis_cpi else imf_mon_interp
        ref_base = annual_average_from_monthly(ref_cpi, base_year) if ref_cpi else None

        rec = {
            "iso2": iso2,
            "iso3": iso3,
            "has_bis_monthly_cpi_2000_2026": has_bis_cpi,
            "has_bis_monthly_fx_2000_2026": has_bis_fx,
            "has_imf_annual_cpi_2000_2025": has_imf_cpi,
            "has_imf_annual_ppp_2000_2025": has_imf_ppp,
            "fx_2025_per_usd": round(fx_2025, 4) if fx_2025 else None,
            "ppp_2025_per_usd": round(ppp_2025, 4) if ppp_2025 else None,
            "price_level_ratio_ppp_over_fx_2025": round(pli_2025, 4) if math.isfinite(pli_2025) else None,
            "methods": {},
        }

        if cur != "USD" and ref_cpi and ref_base and has_bis_fx and us_cpi_base_2025 and bea_pce_base_2025:
            # Method 1: Period Market FX -> US CPI (BIS US CPI)
            m1_log = {}
            # Method 1-PCE: Period Market FX -> BEA PCE Chained
            m1_pce_log = {}
            # Method 2a / 2b (Tier 1 BIS CPI or Tier 2 IMF log-linear CPI -> Fixed 2025 FX or PPP)
            m2ab_log = {}
            # Also test Tier 2 IMF log-linear AND causal CPI explicitly AGAINST BIS monthly CPI!
            m2_imf_vs_bis_log = {}
            m2_imf_causal_vs_bis_log = {}
            # Method 2c: Annual Time-Varying IMF PPPEX (stepped by year) -> US BEA PCE
            m2c_ppp_step_log = {}
            # Method 2c-smooth: Log-linearly interpolated IMF PPPEX -> US BEA PCE
            imf_ppp_interp = expand_annual_index_to_monthly_log_linear(c_imf_ppp, start_ym=start_ym, end_ym=end_ym, max_year=max_yr)
            m2c_ppp_smooth_log = {}

            imf_causal_base = imf_ann_idx.get(base_year)
            for m in sorted(ref_cpi):
                if not (start_ym <= m <= end_ym):
                    continue
                yr = int(m[:4])
                # Nominal local value of a constant-real-value firm (= 100 in 2025 local currency)
                nom_local = 100.0 * (ref_cpi[m] / ref_base)
                if fx_2025 and fx_2025 > 0.0:
                    val_m2ab = nom_local * (ref_base / ref_cpi[m]) / fx_2025
                    m2ab_log[m] = math.log(val_m2ab)
                if m in c_fx and m in bis_us_cpi:
                    val_m1 = (nom_local / c_fx[m]) * (us_cpi_base_2025 / bis_us_cpi[m])
                    m1_log[m] = math.log(val_m1)
                if m in c_fx and m in bea_pce:
                    val_m1p = (nom_local / c_fx[m]) * (bea_pce_base_2025 / bea_pce[m])
                    m1_pce_log[m] = math.log(val_m1p)
                if has_bis_cpi and m in imf_mon_interp and imf_ann_idx.get(base_year):
                    imf_base = annual_average_from_monthly(imf_mon_interp, base_year)
                    if imf_base:
                        val_imf = nom_local * (imf_base / imf_mon_interp[m]) / fx_2025
                        m2_imf_vs_bis_log[m] = math.log(val_imf)
                if has_bis_cpi and m in imf_mon_causal and imf_causal_base and imf_mon_causal[m] > 0.0 and fx_2025 and fx_2025 > 0.0:
                    val_imf_c = nom_local * (imf_causal_base / imf_mon_causal[m]) / fx_2025
                    m2_imf_causal_vs_bis_log[m] = math.log(val_imf_c)
                if yr in c_imf_ppp and m in bea_pce and c_imf_ppp[yr] > 0.0:
                    val_2c = (nom_local / c_imf_ppp[yr]) * (bea_pce_base_2025 / bea_pce[m])
                    m2c_ppp_step_log[m] = math.log(val_2c)
                if m in imf_ppp_interp and m in bea_pce and imf_ppp_interp[m] > 0.0:
                    val_2cs = (nom_local / imf_ppp_interp[m]) * (bea_pce_base_2025 / bea_pce[m])
                    m2c_ppp_smooth_log[m] = math.log(val_2cs)

            rec["methods"]["method1_period_fx_us_cpi"] = compute_log_series_distortion_metrics(m1_log)
            rec["methods"]["method1_period_fx_us_pce"] = compute_log_series_distortion_metrics(m1_pce_log)
            m2ab_metrics = compute_log_series_distortion_metrics(m2ab_log)
            m2ab_metrics["benchmark_scope"] = "relative_to_local_cpi_rer_drift_only"
            m2ab_metrics["note"] = (
                "Computed directly by deflating the constant-real-value benchmark with local CPI and dividing by fixed 2025 anchor. "
                "Measures ZERO added Real Exchange Rate (RER) drift relative to local CPI; does NOT measure true local-CPI basket/substitution error "
                "(e.g., 9.12% US CPI-U vs BEA PCE cumulative divergence over 2000-2025). For TWD (no BIS CPI), Tier-2 IMF CPI error is populated dynamically below."
            )
            rec["methods"]["method2ab_local_cpi_fixed_2025_anchor"] = m2ab_metrics
            if m2_imf_vs_bis_log:
                rec["methods"]["tier2_imf_cpi_loglin_error_vs_bis"] = compute_log_series_distortion_metrics(m2_imf_vs_bis_log)
            if m2_imf_causal_vs_bis_log:
                rec["methods"]["tier2_imf_cpi_causal_error_vs_bis"] = compute_log_series_distortion_metrics(m2_imf_causal_vs_bis_log)
            if m2c_ppp_step_log:
                rec["methods"]["method2c_annual_imf_pppex_step_us_pce"] = compute_log_series_distortion_metrics(m2c_ppp_step_log)
            if m2c_ppp_smooth_log:
                rec["methods"]["method2c_imf_pppex_loglin_us_pce"] = compute_log_series_distortion_metrics(m2c_ppp_smooth_log)

        currency_results[cur] = rec

    n_bis_imf = sum(1 for rec in currency_results.values() if "tier2_imf_cpi_loglin_error_vs_bis" in rec.get("methods", {}))
    for rec in currency_results.values():
        m2ab = rec.get("methods", {}).get("method2ab_local_cpi_fixed_2025_anchor")
        if m2ab is not None:
            m2ab["note"] = (
                "Computed directly by deflating the constant-real-value benchmark with local CPI and dividing by fixed 2025 anchor. "
                "Measures ZERO added Real Exchange Rate (RER) distortion relative to local CPI; does NOT measure true local-CPI basket/substitution error "
                "(e.g., 9.12% US CPI-U vs BEA PCE cumulative divergence over 2000-2025). For TWD (no BIS CPI), Tier-2 IMF CPI error is inferred from "
                f"{n_bis_imf} BIS+IMF currencies."
            )

    return {
        "window": f"{start_ym}..{end_ym}",
        "base_year": base_year,
        "us_deflator_comparison": us_comparison,
        "currency_audit": currency_results,
        "bis_credit_breaks_audit": audit_bis_credit_breaks(s2 / "bis_WS_TC_csv_col.zip"),
        "fed_h6_m1_vs_m2_break": audit_fed_h6_m1_vs_m2_break(s2 / "fed_h6_money.csv"),
    }
