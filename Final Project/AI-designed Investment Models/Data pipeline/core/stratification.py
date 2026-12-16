"""Pure implementation of Version 4 Section 5.2 deterministic 7-dimension stratum collapsing algorithm, survivorship gauge, balance/skew diagnostics, and uncertainty summaries.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 5.1, 5.2, 6, and 7.3.
"""
import math

STRATIFICATION_DIMENSIONS = (
    "exchange_group",
    "home_economy_group",
    "sec_tagged_reporter",
    "active_or_delisted",
    "listing_era",
    "domestic_vs_foreign_filer",
    "sec_size_class",
)

MODEL_STRATUM_DIMENSIONS = (
    "exchange_group",
    "home_economy_group",
    "sec_tagged_reporter",
    "listing_era",
    "domestic_vs_foreign_filer",
    "sec_size_class",
)


def classify_listing_era(ipo_date_str):
    """Maps a YYYY-MM-DD or YYYY listing date string into ('pre_2000', '2000_2009', '2010_on', 'unknown'). Pure function."""
    text = str(ipo_date_str or "").strip()
    if len(text) >= 4 and text[:4].isdigit():
        year = int(text[:4])
        if year < 2000:
            return "pre_2000"
        if year <= 2009:
            return "2000_2009"
        return "2010_on"
    return "unknown"


def min_stratum_population_for_exact_split(test_share_p, min_per_side=30):
    """Returns ceil(min_per_side / min(p, 1 - p)) per Version 4 Section 5.2 Option (1). Pure function."""
    p = float(test_share_p)
    if not (0.0 < p < 1.0):
        raise ValueError(f"test_share_p must lie strictly in (0, 1), got {p}")
    return int(math.ceil(float(min_per_side) / min(p, 1.0 - p)))


def collapse_seven_dimension_strata(
    entities,
    *,
    min_stratum_population,
    very_complete_flag_field="is_very_complete",
    dimensions=STRATIFICATION_DIMENSIONS,
):
    """Deterministic 7-dimension stratum collapsing algorithm (Version 4 Section 5.2).

    1. Carves out `very_complete` first if count >= min_stratum_population.
    2. Iterates dimensions 1..7 in fixed priority order over remaining leaves,
       partitioning each leaf by sorted unique dimension values and greedily merging
       smallest sibling groups (< min_stratum_population, alphabetical tie-break) until
       all children meet the floor or only 1 child remains (leaving the leaf unsplit on d
       so d+1 is still attempted).
    Returns sorted list of dicts: {stratum_id, rules, count, entity_ids}. Pure function.
    """
    if min_stratum_population <= 0:
        raise ValueError("min_stratum_population must be positive")
    sorted_entities = sorted(entities, key=lambda e: str(e["entity_id"]))
    very_complete = [e for e in sorted_entities if bool(e.get(very_complete_flag_field, False))]
    rest = [e for e in sorted_entities if not bool(e.get(very_complete_flag_field, False))]

    final_leaves = []
    if len(very_complete) >= min_stratum_population:
        final_leaves.append({"label": "very_complete", "rules": {"very_complete": "yes"}, "rows": very_complete})
    else:
        rest = sorted_entities

    leaves = [{"label": "rest", "rules": {}, "rows": rest}] if rest else []

    for dim in dimensions:
        next_leaves = []
        for leaf in leaves:
            groups = {}
            for row in leaf["rows"]:
                val = str(row.get(dim, "") or "unknown").strip() or "unknown"
                groups.setdefault(val, []).append(row)
            # Represent each child as (label_tuple, rows_list)
            children = [((val,), groups[val]) for val in sorted(groups.keys())]
            while len(children) >= 2 and min(len(c[1]) for c in children) < min_stratum_population:
                children.sort(key=lambda c: (len(c[1]), "+".join(c[0])))
                first_lbl, first_rows = children.pop(0)
                second_lbl, second_rows = children.pop(0)
                merged_lbl = tuple(sorted(set(first_lbl) | set(second_lbl)))
                merged_rows = sorted(first_rows + second_rows, key=lambda r: str(r["entity_id"]))
                children.append((merged_lbl, merged_rows))
            if len(children) >= 2:
                children.sort(key=lambda c: "+".join(c[0]))
                for lbl_tuple, child_rows in children:
                    val_str = "+".join(lbl_tuple)
                    new_rules = dict(leaf["rules"])
                    new_rules[dim] = val_str
                    new_label = f"{leaf['label']}|{dim}={val_str}"
                    next_leaves.append({"label": new_label, "rules": new_rules, "rows": child_rows})
            else:
                next_leaves.append(leaf)
        leaves = next_leaves

    all_strata = final_leaves + sorted(leaves, key=lambda x: x["label"])
    output = []
    for idx, leaf in enumerate(all_strata, start=1):
        sid = "S00_very_complete" if leaf["label"] == "very_complete" else f"S{idx:02d}_{leaf['label']}"
        output.append(
            {
                "stratum_id": sid,
                "rules": leaf["rules"],
                "count": len(leaf["rows"]),
                "entity_ids": [str(r["entity_id"]) for r in leaf["rows"]],
            }
        )
    return output


def compute_binary_smd(group_a_flags, group_b_flags):
    """Computes standardized mean difference (SMD) between two binary indicator lists for balance diagnostics (Version 4 Section 3.4 & 7.3). Pure function."""
    if not group_a_flags or not group_b_flags:
        return 0.0
    p_a = sum(1.0 for x in group_a_flags if x) / len(group_a_flags)
    p_b = sum(1.0 for x in group_b_flags if x) / len(group_b_flags)
    denom = math.sqrt(0.5 * (p_a * (1.0 - p_a) + p_b * (1.0 - p_b)))
    if denom <= 0.0:
        if p_a == p_b:
            return 0.0
        return math.copysign(math.inf, p_a - p_b)
    return (p_a - p_b) / denom


def compute_frame_balance_table(entities, *, very_complete_flag_field="is_very_complete"):
    """Compares `very_complete` companies against the full frame on binary availability/exchange/era attributes, flagging SMD > 0.1. Pure function."""
    vc = [e for e in entities if bool(e.get(very_complete_flag_field, False))]
    if not vc or not entities:
        return []
    checks = [
        ("exchange_is_US", lambda e: e.get("exchange_group") == "US"),
        ("exchange_is_TW", lambda e: e.get("exchange_group") == "TW"),
        ("is_active", lambda e: e.get("active_or_delisted") == "active"),
        ("is_delisted", lambda e: e.get("active_or_delisted") == "delisted"),
        ("sec_tagged_reporter", lambda e: e.get("sec_tagged_reporter") == "yes"),
        ("listing_pre_2000", lambda e: e.get("listing_era") == "pre_2000"),
        ("listing_2000_2009", lambda e: e.get("listing_era") == "2000_2009"),
        ("listing_2010_on", lambda e: e.get("listing_era") == "2010_on"),
        ("domestic_filer", lambda e: e.get("domestic_vs_foreign_filer") == "domestic"),
        ("foreign_filer", lambda e: e.get("domestic_vs_foreign_filer") == "foreign"),
    ]
    rows = []
    for name, fn in checks:
        vc_flags = [bool(fn(e)) for e in vc]
        all_flags = [bool(fn(e)) for e in entities]
        vc_share = sum(vc_flags) / len(vc_flags)
        all_share = sum(all_flags) / len(all_flags)
        smd = compute_binary_smd(vc_flags, all_flags)
        rows.append(
            {
                "attribute": name,
                "very_complete_share": round(vc_share, 4),
                "full_frame_share": round(all_share, 4),
                "smd": round(smd, 4) if math.isfinite(smd) else smd,
                "imbalanced_smd_gt_0_1": "yes" if abs(smd) > 0.1 else "no",
            }
        )
    return rows
