"""Pure functions for the 9-field unit record, canonical long-table schema, exact Decimal ROUND_HALF_UP counts, ADR conversion, post-cutoff split-invariant market cap, FX/deflator chains, and individual-price stdout redaction.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 0.4, 3.1, 10, 13.1, 13.3, and 18.
"""
from decimal import Decimal, ROUND_HALF_UP
import math

UNIT_RECORD_FIELDS = (
    "quantity_kind",
    "currency",
    "scale",
    "flow_or_level",
    "period_start",
    "period_end",
    "price_basis",
    "seasonal_adjustment",
    "accounting_standard",
)

CANONICAL_LONG_TABLE_COLUMNS = (
    "source",
    "series",
    "entity_kind",
    "entity_code",
    "period_start",
    "period_end",
    "value_as_published",
    "unit_record",
    "publication_date",
    "status_flag",
)

VALID_QUANTITY_KINDS = frozenset({"amount_of_money", "ratio_or_share", "rate_per_period", "index", "count"})
VALID_SCALES = frozenset({"units", "thousands", "millions", "billions", "not_applicable"})
VALID_FLOW_OR_LEVEL = frozenset({"flow", "level"})
VALID_PRICE_BASES = frozenset({"current_nominal", "constant_real", "not_applicable"})
VALID_SEASONAL_ADJ = frozenset({"seasonally_adjusted", "not_seasonally_adjusted", "not_applicable"})
SCALE_FACTORS = {"units": 1.0, "thousands": 1_000.0, "millions": 1_000_000.0, "billions": 1_000_000_000.0, "not_applicable": 1.0}


class UnitValidationError(ValueError):
    """Raised when a unit record, canonical row, FX/deflator chain, or ADR conversion violates Version 4 Section 10."""


class IndividualPriceOutputError(PermissionError):
    """Raised when a reporting helper attempts to print an individual security's price value to stdout."""


def exact_decimal_round_half_up_count(proportion, size):
    """Computes round-half-up(Decimal(str(proportion)) * Decimal(size)) avoiding IEEE-754 floor underflow (e.g., (0.35, 90) -> 32). Pure function."""
    if not isinstance(size, int) or size < 0:
        raise ValueError(f"size must be a non-negative integer, got {size!r}")
    p_dec = Decimal(str(proportion))
    if p_dec < Decimal("0") or p_dec > Decimal("1"):
        raise ValueError(f"proportion must lie in [0, 1], got {proportion!r}")
    return int((p_dec * Decimal(size)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def validate_unit_record(unit_record):
    """Validates a 9-field unit_record dict per Section 0.4; returns list of errors (empty if valid). Pure function."""
    if not isinstance(unit_record, dict):
        return ["unit_record must be a dict"]
    errors = []
    for field in UNIT_RECORD_FIELDS:
        if field not in unit_record or not str(unit_record[field]).strip():
            errors.append(f"missing or empty unit_record field: {field}")
    if errors:
        return errors
    if unit_record["quantity_kind"] not in VALID_QUANTITY_KINDS:
        errors.append(f"invalid quantity_kind: {unit_record['quantity_kind']!r}")
    if unit_record["scale"] not in VALID_SCALES:
        errors.append(f"invalid scale: {unit_record['scale']!r}")
    if unit_record["flow_or_level"] not in VALID_FLOW_OR_LEVEL:
        errors.append(f"invalid flow_or_level: {unit_record['flow_or_level']!r}")
    if unit_record["price_basis"] not in VALID_PRICE_BASES:
        errors.append(f"invalid price_basis: {unit_record['price_basis']!r}")
    if unit_record["seasonal_adjustment"] not in VALID_SEASONAL_ADJ:
        errors.append(f"invalid seasonal_adjustment: {unit_record['seasonal_adjustment']!r}")
    return errors


def validate_canonical_long_row(row):
    """Validates a canonical long-table row against Section 13.1 fixed columns and Section 0.4 unit_record. Returns list of errors. Pure function."""
    if not isinstance(row, dict):
        return ["row must be a dict"]
    errors = []
    for col in CANONICAL_LONG_TABLE_COLUMNS:
        if col not in row:
            errors.append(f"missing canonical column: {col}")
    if errors:
        return errors
    errors.extend(validate_unit_record(row["unit_record"]))
    return errors


def convert_amount_to_common_unit(
    value_as_published,
    *,
    scale,
    chain,
    period_fx_to_common=None,
    common_deflator_period=None,
    common_deflator_base=None,
    home_deflator_period=None,
    home_deflator_base=None,
    base_year_fx_or_ppp_to_common=None,
):
    """Converts a monetary amount using one of the three dimensionally valid chains in Section 10 (Option '1', '2a', or '2b'). Refuses double-deflation chains. Pure function."""
    if scale not in SCALE_FACTORS:
        raise UnitValidationError(f"Unsupported scale: {scale!r}")
    base_amount = float(value_as_published) * SCALE_FACTORS[scale]
    if not math.isfinite(base_amount):
        raise UnitValidationError(f"Non-finite amount value: {value_as_published!r}")
    if chain == "1":
        if period_fx_to_common is None or common_deflator_period is None or common_deflator_base is None:
            raise UnitValidationError("Option 1 requires period_fx_to_common, common_deflator_period, and common_deflator_base")
        fx_v, dp_v, db_v = float(period_fx_to_common), float(common_deflator_period), float(common_deflator_base)
        if not (math.isfinite(fx_v) and math.isfinite(dp_v) and math.isfinite(db_v)) or fx_v <= 0 or dp_v <= 0 or db_v <= 0:
            raise UnitValidationError("FX and deflator values must be finite and strictly positive")
        nominal_common = base_amount * fx_v
        return nominal_common * (db_v / dp_v)
    if chain in ("2a", "2b"):
        if home_deflator_period is None or home_deflator_base is None or base_year_fx_or_ppp_to_common is None:
            raise UnitValidationError(f"Option {chain} requires home_deflator_period, home_deflator_base, and base_year_fx_or_ppp_to_common")
        hdp_v, hdb_v, bfx_v = float(home_deflator_period), float(home_deflator_base), float(base_year_fx_or_ppp_to_common)
        if not (math.isfinite(hdp_v) and math.isfinite(hdb_v) and math.isfinite(bfx_v)) or hdp_v <= 0 or hdb_v <= 0 or bfx_v <= 0:
            raise UnitValidationError("Deflator and FX/PPP values must be finite and strictly positive")
        real_local = base_amount * (hdb_v / hdp_v)
        return real_local * bfx_v
    raise UnitValidationError(f"Invalid or forbidden conversion chain {chain!r}; only '1', '2a', and '2b' are valid")


def compute_adr_market_cap(adr_price, adr_ratio_r, total_ordinary_shares, prior_implied_ratio=None):
    """Computes ordinary_share_price = adr_price / r and market_cap = (adr_price / r) * total_ordinary_shares per Section 10.4.

    Returns dict(ordinary_share_price, market_cap, status_flag, incalculable_reason, ratio_jump_flagged).
    Missing/invalid `adr_ratio_r` yields NaN with `incalculable_reason='missing_adr_ratio'`. Pure function.
    """
    if adr_ratio_r is None or not math.isfinite(float(adr_ratio_r)) or float(adr_ratio_r) <= 0.0:
        return {
            "ordinary_share_price": math.nan,
            "market_cap": math.nan,
            "status_flag": "incalculable",
            "incalculable_reason": "missing_adr_ratio",
            "ratio_jump_flagged": False,
        }
    if (
        adr_price is None
        or total_ordinary_shares is None
        or not math.isfinite(float(adr_price))
        or not math.isfinite(float(total_ordinary_shares))
        or float(adr_price) < 0.0
        or float(total_ordinary_shares) < 0.0
    ):
        return {
            "ordinary_share_price": math.nan,
            "market_cap": math.nan,
            "status_flag": "incalculable",
            "incalculable_reason": "invalid_price_or_shares",
            "ratio_jump_flagged": False,
        }
    r = float(adr_ratio_r)
    ord_price = float(adr_price) / r
    mcap = ord_price * float(total_ordinary_shares)
    jump_flagged = False
    if prior_implied_ratio is not None and math.isfinite(float(prior_implied_ratio)) and float(prior_implied_ratio) > 0.0:
        rel = max(r / float(prior_implied_ratio), float(prior_implied_ratio) / r)
        jump_flagged = rel > 5.0
    return {
        "ordinary_share_price": ord_price,
        "market_cap": mcap,
        "status_flag": "ok",
        "incalculable_reason": "",
        "ratio_jump_flagged": jump_flagged,
    }


def compute_split_invariant_market_cap(share_class_entries):
    """Computes total equity market_cap at month t strictly from raw unadjusted closes and share counts: sum_k raw_close_k * shares_k.

    Each item in `share_class_entries` is a dict with `raw_unadjusted_close` and `shares_outstanding` (refusing backward split-adjusted price levels). Pure function.
    """
    total = 0.0
    for idx, entry in enumerate(share_class_entries):
        if "adj_close" in entry and "raw_unadjusted_close" not in entry:
            raise UnitValidationError(f"Entry {idx} uses split-adjusted price for market_cap; only raw_unadjusted_close is permitted")
        raw_close = float(entry["raw_unadjusted_close"])
        shares = float(entry["shares_outstanding"])
        if not (math.isfinite(raw_close) and math.isfinite(shares)) or raw_close < 0.0 or shares < 0.0:
            raise UnitValidationError(f"Non-finite or negative price/shares at entry {idx}")
        total += raw_close * shares
    return total


def compute_log_envelope_target(adj_high, adj_low, adj_anchor):
    """Computes split-invariant paired log-envelope target ratios (log(adj_high/adj_anchor), log(adj_low/adj_anchor)). Pure function."""
    h, lo, a = float(adj_high), float(adj_low), float(adj_anchor)
    if not (math.isfinite(h) and math.isfinite(lo) and math.isfinite(a)) or h <= 0.0 or lo <= 0.0 or a <= 0.0 or lo > h:
        raise UnitValidationError(f"Invalid positive envelope prices: low={lo}, high={h}, anchor={a}")
    return math.log(h / a), math.log(lo / a)


def detect_scale_jump_indices(values, jump_factors=(1_000.0, 1_000_000.0), rel_tol=0.15):
    """Flags consecutive positive series indices where abs(v[i]/v[i-1]) or its inverse is within `rel_tol` of 1,000x or 1,000,000x. Pure function."""
    flagged = []
    for i in range(1, len(values)):
        prev_v, cur_v = values[i - 1], values[i]
        if prev_v is None or cur_v is None:
            continue
        pf, cf = float(prev_v), float(cur_v)
        if not (math.isfinite(pf) and math.isfinite(cf)) or pf <= 0.0 or cf <= 0.0:
            continue
        ratio = max(cf / pf, pf / cf)
        for factor in jump_factors:
            if abs(ratio - factor) / factor <= rel_tol:
                flagged.append(i)
                break
    return flagged


def format_safe_aggregate_summary(summary_dict):
    """Formats aggregate counts/statistics for terminal stdout, refusing any dict containing individual security price fields per Section 13.3. Pure function."""
    forbidden_keys = frozenset({
        "price",
        "open",
        "high",
        "low",
        "close",
        "adj_open",
        "adj_high",
        "adj_low",
        "adj_close",
        "raw_open",
        "raw_high",
        "raw_low",
        "raw_close",
        "raw_unadjusted_close",
        "individual_prices",
        "price_series",
    })
    for key in summary_dict:
        if str(key).lower() in forbidden_keys:
            raise IndividualPriceOutputError(f"Refused: stdout summary contains forbidden individual price field {key!r} (Section 13.3)")
    return "\n".join(f"{k}\t{summary_dict[k]}" for k in sorted(summary_dict))
