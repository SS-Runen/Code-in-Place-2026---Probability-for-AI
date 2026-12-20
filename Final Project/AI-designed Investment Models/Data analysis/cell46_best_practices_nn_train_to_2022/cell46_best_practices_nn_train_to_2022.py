"""Separate 2022-12 training-range variant workspace for Best-Practices Feature-Selected Cell 46 NN (Entry 316 isolation).

Imports the unchanged model math, fold-internal feature selection, and scoring
functions from `Data analysis/cell46_best_practices_nn/cell46_best_practices_nn.py`
without modifying any 2018-12 file or artifact. Fixes the training quadrant to
`Q1_22` (cutoff `2022-12`), forces automated Stage A+B re-selection on `Q1_22`,
stores frozen artifacts under its own directory
`processed/model_preprocessed/cell46_best_practices_nn_train_to_2022/stage6_frozen_train_to_2022`,
and stamps `model_id = "cell46_best_practices_nn_train_to_2022"` and
`is_refit_variant = True` on fitted models and scored results.
"""
import argparse
import json
import sys
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent
DATA_ANALYSIS_DIR = WORKSPACE_DIR.parent
PROJECT_DIR = DATA_ANALYSIS_DIR.parent
PIPELINE_DIR = PROJECT_DIR / "Data pipeline"
BASE_WORKSPACE = "cell46_best_practices_nn"
BASE_DIR = DATA_ANALYSIS_DIR / BASE_WORKSPACE

for _p in (str(PIPELINE_DIR), str(BASE_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cell46_best_practices_nn as _base
from core.paths import build_project_paths, find_repo_root
from core.stage5_hazard_mitigation_diagnostics import inspect_authorized_open_quadrants

MODEL_ID = "cell46_best_practices_nn_train_to_2022"
TRAIN_QUADRANT = "Q1_22"
CUTOFF_MONTH = "2022-12"
IS_REFIT_VARIANT = True


def artifact_dir(paths):
    """Returns the dedicated Stage 6 artifact folder for 2022-12 best-practices Cell 46 models, strictly separate from 2018-12. Pure function."""
    return Path(paths["processed_dir"]) / "model_preprocessed" / MODEL_ID / "stage6_frozen_train_to_2022"


def _require_cutoff_2022(frozen_model):
    cm = str((frozen_model or {}).get("cutoff_month") or "")
    if cm != CUTOFF_MONTH:
        raise ValueError(
            f"Refused: {MODEL_ID} accepts only cutoff_month={CUTOFF_MONTH!r} models; got {cm!r}"
        )


def load_training_inputs_train_to_2022(repo_root, *, variant_or_track, view_key):
    """Loads authorized Q1_22 (<= 2022-12) training inputs via the base best-practices loader, failing closed while Q1_22 is sealed."""
    return _base.load_best_practices_training_inputs_of_authorized_quadrant(
        repo_root,
        track_name=variant_or_track,
        view_key=view_key,
        train_quadrant=TRAIN_QUADRANT,
    )


def fit_frozen_train_to_2022(repo_root, *, variant_or_track, topology="bp_fs_cell46_tanh_128", view_key, **kwargs):
    """Fits a frozen 2022-12 best-practices Cell 46 refit variant on authorized Q1_22, re-running Stage A+B selection, smoothing, ECDF gates, and inner CV."""
    if "train_quadrant" in kwargs and str(kwargs.pop("train_quadrant")) != TRAIN_QUADRANT:
        raise ValueError(f"Refused: {MODEL_ID} trains strictly on {TRAIN_QUADRANT}")
    if "is_refit_variant" in kwargs and not bool(kwargs.pop("is_refit_variant")):
        raise ValueError(f"Refused: {MODEL_ID} always sets is_refit_variant=True")
    if kwargs.get("selected_features") is not None:
        raise ValueError(f"Refused: {MODEL_ID} must re-fit feature selection automatically on {TRAIN_QUADRANT} (selected_features must be None)")
    kwargs.pop("selected_features", None)
    frozen = _base.fit_frozen_best_practices_on_authorized_training_quadrant(
        repo_root,
        track_name=variant_or_track,
        topology=topology,
        view_key=view_key,
        train_quadrant=TRAIN_QUADRANT,
        is_refit_variant=IS_REFIT_VARIANT,
        **kwargs,
    )
    out = dict(frozen)
    out["model_id"] = MODEL_ID
    out["is_refit_variant"] = IS_REFIT_VARIANT
    return out


def predict_frozen_train_to_2022(frozen_model, eval_rows, *, causal_context_rows=None, view_key="h1"):
    """Predicts forward with a verified 2022-12 best-practices Cell 46 frozen model using only Q1_22-fitted scalers, gates, and weights. Pure function."""
    del causal_context_rows, view_key
    _require_cutoff_2022(frozen_model)
    return _base.predict_frozen_best_practices_model_on_rows(frozen_model, eval_rows)


def score_frozen_train_to_2022(frozen_model, eval_rows, entity_master_rows, *, causal_context_rows=None, **kwargs):
    """Scores a verified 2022-12 best-practices Cell 46 frozen model forward and stamps this variant's model_id and is_refit_variant=True. Pure function."""
    del causal_context_rows
    _require_cutoff_2022(frozen_model)
    kwargs.pop("is_refit_variant", None)
    out = dict(
        _base.score_frozen_best_practices_model_on_rows(
            frozen_model,
            eval_rows,
            entity_master_rows,
            is_refit_variant=IS_REFIT_VARIANT,
            **kwargs,
        )
    )
    out["model_id"] = MODEL_ID
    out["is_refit_variant"] = IS_REFIT_VARIANT
    return out


def main(argv=None):
    """CLI entry point supporting zero-read --dry-run status inspection."""
    parser = argparse.ArgumentParser(description="Separate 2022-12 best-practices Cell 46 refit variant workspace.")
    parser.add_argument("--repo-root", default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    root = find_repo_root(args.repo_root)
    paths = build_project_paths(root)
    ledger_path = paths["processed_dir"] / "locks" / "opening_ledger.tsv"
    ledger = inspect_authorized_open_quadrants(ledger_path) if ledger_path.is_file() else {
        "authorized_open": [], "closed_open": [], "sealed_locked_test": [],
    }
    doc = {
        "model_id": MODEL_ID,
        "base_workspace": BASE_WORKSPACE,
        "train_quadrant": TRAIN_QUADRANT,
        "cutoff_month": CUTOFF_MONTH,
        "is_refit_variant": IS_REFIT_VARIANT,
        "artifact_dir_rel": f"Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/model_preprocessed/{MODEL_ID}/stage6_frozen_train_to_2022",
        "q1_22_authorized": TRAIN_QUADRANT in ledger["authorized_open"],
        "authorized_open_quadrants": list(ledger["authorized_open"]),
        "sealed_locked_test_quadrants": list(ledger["sealed_locked_test"]),
        "mode": "dry_run_ready" if args.dry_run else "status_only",
        "locked_test_rows_read": 0,
        "post_2018_value_rows_read": 0,
        "requests_sent": 0,
    }
    print(json.dumps(doc, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
