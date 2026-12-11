"""Gate-enforced stage stubs for Stages 1 through 6 refusing execution until prerequisite gates, verified terms, and locked manifests exist.

Written on 2026-12-11 (Gemini 4 Neon in Antigravity) implementing approved Version 4 Sections 4, 13.2, 17, and 19.
"""

GATED_STAGE_SPECS = {
    "census-frame": {
        "stage": "Stage 1",
        "requires": "Stage 0 verified terms records and student confirmation of listing sources (Group A PRE-1..PRE-5)",
        "output": "entity_catalog_unsplit.parquet (metadata only; zero side/fold labels)",
    },
    "census-measures": {
        "stage": "Stage 2",
        "requires": "Stage 0 verified terms records for macro/fundamentals sources and primary-literature research register",
        "output": "Stage 2 measure completeness census, research register, and 9-field unit records",
    },
    "lock-splits": {
        "stage": "Gate 1 (End of Stage 2)",
        "requires": "Student Gate 1 lock of Group B choices G1-01..G1-25 and frozen gate1_parameters_v1.json",
        "output": "Frozen entity_master_v1.parquet, calendar_master_v1.parquet, split_manifest_v1.json, opening_ledger.tsv",
    },
    "draw-samples": {
        "stage": "Stage 3 / Stage 4",
        "requires": "Frozen split_manifest_v1.json and Gate 1 (Batch 1) or Gate 2 (Scale-up) student approval",
        "output": "Deterministic stratified sample lists (train-side for Stage 3; test-side at Stage 4)",
    },
    "fetch-batch-1": {
        "stage": "Stage 3",
        "requires": "Frozen lock-splits manifests, Stage 0 verified price-source terms, PRE-3 confirmation, and Gate 1 approval",
        "output": "keep-private raw price/split files and training-side canonical monthly entries",
    },
    "align-entries": {
        "stage": "Stage 3 / Stage 4",
        "requires": "Fetched canonical entries and measure tables passing unit and split-invariance checks",
        "output": "aligned_base/ canonical tables (zero imputation, explicit disjoint status flags)",
    },
    "evaluate-value": {
        "stage": "Stage 3 / Stage 5",
        "requires": "Training-side aligned_base/ loaded strictly via gated loader and frozen gate parameters",
        "output": "Four-state verdicts, pooled/unsampled predictive ranges, and Section 7.5 set-selection tables",
    },
    "scale-up-fetch": {
        "stage": "Stage 4",
        "requires": "Student Gate 2 approval and gate2_parameters_v1.json",
        "output": "Expanded training-side and locked test-side sample fetches (never printed to stdout)",
    },
    "analyze-gaps": {
        "stage": "Stage 5",
        "requires": "Stage 4 completion and student Gate 3 approval",
        "output": "Gap diagnostics, exploration register updates, and targeted widening plan",
    },
    "score-locked-test": {
        "stage": "Stage 6 (One-shot final opening)",
        "requires": "Student final pre-test guess logged, all development models frozen, and explicit typed opening order logged in opening_ledger.tsv",
        "output": "Final Primary Result and labelled secondary locked-test Scores across approved Views/Cutoffs/Quadrants",
    },
}


def run_gated_stage(segment_name, paths, config, argv):
    """Handles dry-run inspection or clean gate refusal for Stages 1 through 6."""
    spec = GATED_STAGE_SPECS[segment_name]
    if config.get("dry_run", False):
        print(f"segment\t{segment_name}\tmode\tdry-run")
        print(f"stage\t{spec['stage']}")
        print(f"prerequisites\t{spec['requires']}")
        print(f"planned_output\t{spec['output']}")
        print("status\tblocked_until_prerequisites_met")
        print("requests_sent\t0")
        return 0
    print(f"refused\t{segment_name} ({spec['stage']}) cannot run yet: requires {spec['requires']}")
    return 2
