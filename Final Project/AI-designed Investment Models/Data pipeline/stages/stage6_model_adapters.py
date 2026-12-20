"""Model adapters bridging Stage 6 sequenced opening to the three 2018-12 base workspaces and three separate 2022-12 variant workspaces.

Contains no statistical model math of its own. Routes `Q1_18` (`2018-12`) fits,
loads, predictions, scoring, and artifact folders to the three base workspaces
(`cell46_abnormal_gated_nn`, `cell46_best_practices_nn`, `ai_fs_sequence_model`)
and routes `Q1_22` (`2022-12`) refit variants strictly to their separate
`*_train_to_2022` wrapper workspaces (`Entry 316` isolation). Every loader
ensures `Data analysis/` and `Data pipeline/` are on `sys.path` so spawned
worker processes resolve imports cleanly.
"""
import importlib
import sys
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = PIPELINE_DIR.parent
DATA_ANALYSIS_DIR = PROJECT_DIR / "Data analysis"

BASE_WORKSPACES = (
    "cell46_abnormal_gated_nn",
    "cell46_best_practices_nn",
    "ai_fs_sequence_model",
)
REFIT_2022_WORKSPACES = (
    "cell46_abnormal_gated_nn_train_to_2022",
    "cell46_best_practices_nn_train_to_2022",
    "ai_fs_sequence_model_train_to_2022",
)
TRAIN_QUADRANT_2018 = "Q1_18"
TRAIN_QUADRANT_2022 = "Q1_22"
CUTOFF_2018 = "2018-12"
CUTOFF_2022 = "2022-12"


def _ensure_import_paths(repo_root=None):
    if repo_root is not None:
        proj = Path(repo_root).resolve() / "Final Project" / "AI-designed Investment Models"
        cand_pipe = proj / "Data pipeline"
        cand_da = proj / "Data analysis"
        pipe_d = cand_pipe if (cand_pipe / "core" / "paths.py").is_file() else PIPELINE_DIR
        da_d = cand_da if (cand_da / "cell46_abnormal_gated_nn" / "cell46_abnormal_gated_nn.py").is_file() else DATA_ANALYSIS_DIR
    else:
        pipe_d = PIPELINE_DIR
        da_d = DATA_ANALYSIS_DIR
    for d in (pipe_d, da_d):
        s = str(d)
        if s not in sys.path:
            sys.path.insert(0, s)
    for ws in BASE_WORKSPACES + REFIT_2022_WORKSPACES:
        ws_d = da_d / ws
        s = str(ws_d)
        if ws_d.is_dir() and s not in sys.path:
            sys.path.insert(0, s)
    return da_d


def _load_workspace_module(workspace_name, repo_root=None):
    _ensure_import_paths(repo_root)
    return importlib.import_module(workspace_name)


def _validate_workspace_and_quadrant(entry, train_quadrant):
    ws = str(entry["workspace"]).strip()
    if ws not in BASE_WORKSPACES:
        raise ValueError(f"Unsupported Stage 6 adapter workspace: {ws!r}")
    q_k = str(train_quadrant).strip()
    if q_k not in (TRAIN_QUADRANT_2018, TRAIN_QUADRANT_2022):
        raise ValueError(f"Unsupported Stage 6 training quadrant: {q_k!r}")
    return ws, q_k


def artifact_dir_for_entry(paths, entry, *, train_cutoff_month):
    """Returns distinct cutoff-isolated Stage 6 artifact folders for 2018-12 vs 2022-12 models. Pure function given paths and entry."""
    ws = str(entry["workspace"]).strip()
    if ws not in BASE_WORKSPACES:
        raise ValueError(f"Unsupported Stage 6 adapter workspace: {ws!r}")
    cm = str(train_cutoff_month).strip()
    if cm == CUTOFF_2018:
        return Path(paths["processed_dir"]) / "model_preprocessed" / ws / "stage6_frozen_train_to_2018"
    if cm == CUTOFF_2022:
        mod22 = _load_workspace_module(f"{ws}_train_to_2022", paths.get("repo_root"))
        return Path(mod22.artifact_dir(paths))
    raise ValueError(f"Unsupported train_cutoff_month for Stage 6 artifact directory: {cm!r}")


def code_files_to_freeze(repo_root):
    """Returns sorted repository-relative POSIX paths of all 3 base workspace scripts and 3 separate 2022-12 wrapper scripts (no test files). Pure given repo_root."""
    root = Path(repo_root).resolve()
    da_rel = Path("Final Project") / "AI-designed Investment Models" / "Data analysis"
    rels = []
    for ws in BASE_WORKSPACES + REFIT_2022_WORKSPACES:
        rel = da_rel / ws / f"{ws}.py"
        if not (root / rel).is_file():
            raise FileNotFoundError(f"Missing workspace script required for Stage 6 code manifest: {rel.as_posix()}")
        rels.append(rel.as_posix())
    return sorted(rels)


def filter_rows_to_entry_market(entry, rows):
    """Filters rows to the entry's market subset (`ALL` keeps all rows; `US` keeps `jurisdiction_exchange == 'US'`). Pure function."""
    mkt = str(entry.get("market_subset") or "ALL").strip().upper()
    if mkt == "ALL":
        return list(rows)
    if mkt == "US":
        return [r for r in rows if str(r.get("jurisdiction_exchange") or "").strip().upper() == "US"]
    raise ValueError(f"Unsupported market_subset: {mkt!r}")


def load_training_rows_for_entry(repo_root, entry, *, view_key, train_quadrant):
    """Loads authorized training rows and their SHA-256 row-key hash for one roster entry and training quadrant."""
    ws, q_k = _validate_workspace_and_quadrant(entry, train_quadrant)
    vt = str(entry["variant_or_track"])
    if q_k == TRAIN_QUADRANT_2022:
        mod22 = _load_workspace_module(f"{ws}_train_to_2022", repo_root)
        loaded = mod22.load_training_inputs_train_to_2022(repo_root, variant_or_track=vt, view_key=view_key)
        base_mod = _load_workspace_module(ws, repo_root)
    else:
        base_mod = _load_workspace_module(ws, repo_root)
        if ws == "cell46_abnormal_gated_nn":
            loaded = base_mod.load_cell46_training_inputs_of_authorized_quadrant(repo_root, variant_name=vt, view_key=view_key, train_quadrant=q_k)
        elif ws == "cell46_best_practices_nn":
            loaded = base_mod.load_best_practices_training_inputs_of_authorized_quadrant(repo_root, track_name=vt, view_key=view_key, train_quadrant=q_k)
        else:
            loaded = base_mod.load_sequence_training_inputs_of_authorized_quadrant(repo_root, track_name=vt, view_key=view_key, train_quadrant=q_k)
    train_rows = list(loaded["train_rows"])
    return {
        "train_rows": train_rows,
        "train_row_keys_sha256": base_mod._sha256_of_training_row_keys(train_rows),
    }


def fit_entry_on_training_quadrant(repo_root, entry, *, view_key, train_quadrant, is_refit_variant, fit_parameters):
    """Fits one frozen model on `train_quadrant` via the base workspace (`Q1_18`) or its separate `*_train_to_2022` wrapper (`Q1_22`)."""
    ws, q_k = _validate_workspace_and_quadrant(entry, train_quadrant)
    vt = str(entry["variant_or_track"])
    topo = str(entry["topology"])
    fp = dict(fit_parameters or {})
    if q_k == TRAIN_QUADRANT_2022:
        if not bool(is_refit_variant):
            raise ValueError("Refused: Q1_22 fits must set is_refit_variant=True")
        mod22 = _load_workspace_module(f"{ws}_train_to_2022", repo_root)
        return mod22.fit_frozen_train_to_2022(repo_root, variant_or_track=vt, topology=topo, view_key=view_key, **fp)
    if bool(is_refit_variant):
        raise ValueError("Refused: Q1_18 fits must set is_refit_variant=False")
    base_mod = _load_workspace_module(ws, repo_root)
    if ws == "cell46_abnormal_gated_nn":
        return base_mod.fit_frozen_cell46_on_authorized_training_quadrant(
            repo_root, variant_name=vt, topology=topo, view_key=view_key, train_quadrant=q_k, is_refit_variant=False, **fp,
        )
    if ws == "cell46_best_practices_nn":
        return base_mod.fit_frozen_best_practices_on_authorized_training_quadrant(
            repo_root, track_name=vt, topology=topo, view_key=view_key, train_quadrant=q_k, is_refit_variant=False, **fp,
        )
    return base_mod.fit_frozen_sequence_on_authorized_training_quadrant(
        repo_root, track_name=vt, topology=topo, view_key=view_key, train_quadrant=q_k, is_refit_variant=False, **fp,
    )


def predict_training_rows(entry, model, *, view_key):
    """Recomputes training-row predictions for fingerprint verification using the exact cutoff-matched module. Pure function."""
    ws = str(entry["workspace"]).strip()
    if ws not in BASE_WORKSPACES:
        raise ValueError(f"Unsupported Stage 6 adapter workspace: {ws!r}")
    cm = str(model.get("cutoff_month") or "")
    train_rows = model["train_rows_ref"]
    if cm == CUTOFF_2022:
        mod22 = _load_workspace_module(f"{ws}_train_to_2022")
        return mod22.predict_frozen_train_to_2022(model, train_rows, causal_context_rows=None, view_key=view_key)
    base_mod = _load_workspace_module(ws)
    if ws == "cell46_abnormal_gated_nn":
        return base_mod.predict_frozen_cell46_model_on_rows(model, train_rows)
    if ws == "cell46_best_practices_nn":
        return base_mod.predict_frozen_best_practices_model_on_rows(model, train_rows)
    return base_mod.predict_frozen_sequence_model_on_rows(model, train_rows, causal_context_rows=None, view_key=view_key)


def score_entry_on_rows(
    entry,
    model,
    eval_rows,
    entity_master_rows,
    *,
    causal_context_rows,
    eval_label,
    view_key,
    feasible_pool_overrides,
    option3b_overrides,
    tw_test_subset,
    result_entry_id,
    complexity_rank,
    is_refit_variant,
):
    """Scores one frozen model forward on `eval_rows` via the exact cutoff-matched module (`base` for 2018-12, `*_train_to_2022` for 2022-12). Pure function."""
    ws = str(entry["workspace"]).strip()
    if ws not in BASE_WORKSPACES:
        raise ValueError(f"Unsupported Stage 6 adapter workspace: {ws!r}")
    common_kw = {
        "eval_quadrant": str(eval_label),
        "view_key": str(view_key),
        "feasible_pool_overrides": feasible_pool_overrides,
        "option3b_overrides": option3b_overrides,
        "tw_test_subset": str(tw_test_subset),
        "entry_id": str(result_entry_id),
        "complexity_rank": int(complexity_rank),
        "include_pai_diagnostics": True,
    }
    if bool(is_refit_variant):
        mod22 = _load_workspace_module(f"{ws}_train_to_2022")
        return mod22.score_frozen_train_to_2022(
            model, eval_rows, entity_master_rows, causal_context_rows=causal_context_rows, **common_kw,
        )
    base_mod = _load_workspace_module(ws)
    if ws == "cell46_abnormal_gated_nn":
        return base_mod.score_frozen_cell46_model_on_rows(model, eval_rows, entity_master_rows, is_refit_variant=False, **common_kw)
    if ws == "cell46_best_practices_nn":
        return base_mod.score_frozen_best_practices_model_on_rows(model, eval_rows, entity_master_rows, is_refit_variant=False, **common_kw)
    return base_mod.score_frozen_sequence_model_on_rows(
        model, eval_rows, entity_master_rows, causal_context_rows=causal_context_rows, is_refit_variant=False, **common_kw,
    )
