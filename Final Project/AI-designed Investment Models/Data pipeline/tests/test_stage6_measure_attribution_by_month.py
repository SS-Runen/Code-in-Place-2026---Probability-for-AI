"""Tests of `stages/stage6_measure_attribution_by_month.py` on SIMULATED data only: made-up rows and a small simulated frozen Cell 46 network written into a temporary folder by the tests themselves; the Stage 6 loaders are replaced by test doubles, every other function is the pipeline's own.

Written on 2026-12-21 by helper `general-purpose` (Claude Opus 5.5, effort xhigh), standing in for `program-writer`, at the order of the main conversation (Claude Opus 5.5). No real row, no stored model and no locked file is read. Every simulated company identifier has the form `E_TW_9xxxxx` / `E_US_9xxxxx` so that the privacy tests can look for it in the outputs.

Each test class reads the module under test from its class attribute `M`. The class `PlantedDefectTests` copies the module into a temporary folder, plants one defect at a time (text replacements listed in `PLANTED_DEFECTS`), loads the copy under another name and runs the named test class against it: the run must fail, which shows that the class is not vacuous. The project's module is never changed.

Run from `Data pipeline`: `PAI_REQUIRE_SCIENTIFIC_STACK=1 python -I -B -m unittest discover -s tests -t . -p "test_stage6_measure_attribution_by_month.py" -v`.
"""
import contextlib
import copy
import importlib.util
import io
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
PIPELINE_DIR = TESTS_DIR.parent
PROJECT_DIR = PIPELINE_DIR.parent
for _d in (PIPELINE_DIR, PROJECT_DIR / "Data analysis", PROJECT_DIR / "Data analysis" / "cell46_abnormal_gated_nn"):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

MODULE_PATH = PIPELINE_DIR / "stages" / "stage6_measure_attribution_by_month.py"
ECON = ("imf_real_gdp_growth", "home_m2_12m_pct")
COMP = ("share_issuance_12m",)
FEATURES = ECON + COMP
TRAIN_MONTHS = ["%04d-%02d" % (y, m) for y in (2016, 2017, 2018) for m in range(1, 13)]
EVAL_MONTHS = ["%04d-%02d" % (y, m) for y in (2019, 2020) for m in range(1, 13)]
W5 = {"TW": {"imf_real_gdp_growth": (3.0, 1.5), "home_m2_12m_pct": (6.0, 2.0)}, "US": {"imf_real_gdp_growth": (2.0, 1.0), "home_m2_12m_pct": (5.0, 3.0)}}
ENTITY_RE = re.compile(r"\bE_(?:US|TW)_\d+\b")

np = None
sp_stats = None
M_REAL = None


def setUpModule():
    """Fails closed when PAI_REQUIRE_SCIENTIFIC_STACK=1 and numpy or scipy is missing; otherwise skips the module without them."""
    global np, sp_stats, M_REAL
    try:
        import numpy as _np
        from scipy import stats as _sp
    except ImportError as exc:
        if os.environ.get("PAI_REQUIRE_SCIENTIFIC_STACK") == "1":
            raise RuntimeError("PAI_REQUIRE_SCIENTIFIC_STACK=1 but numpy/scipy cannot be imported") from exc
        raise unittest.SkipTest("numpy/scipy missing")
    np, sp_stats = _np, _sp
    M_REAL = load_module_from_path(MODULE_PATH, "stage6_measure_attribution_by_month_under_test")
    for cls in (PlaceboShiftTests, BaselineTests, AggregationTests, StatisticsTests, SensitivityTests, PrivacyTests, WriteupParagraphTests, PipelineRunTests, ReproductionRefusalTests):
        cls.M = M_REAL


def tearDownModule():
    """Removes the temporary folders of the whole-run fixtures."""
    for fx in _RunFixture.cache.values():
        fx["tmp"].cleanup()
    _RunFixture.cache.clear()


def load_module_from_path(path, name):
    """Loads a module from a file path under the given name (no bytecode is written under -B)."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------------------------------------------------
# The simulated world (SIMULATED data).
# ----------------------------------------------------------------------------------------------------------------------

def simulated_economy_values(rng, months, missing_cells=()):
    """SIMULATED: {(economy, month): {measure: text}} for the two economy-level measures; `missing_cells` are (economy, month) pairs left without values."""
    out = {}
    for eco in ("TW", "US"):
        for mo in months:
            vals = {}
            for col in ECON:
                mu, sd = W5[eco][col]
                vals[col] = "" if (eco, mo) in missing_cells else repr(round(rng.gauss(mu, sd * 1.1), 6))
            out[(eco, mo)] = vals
    return out


def next_month(mo):
    y, m = int(mo[:4]), int(mo[5:7])
    return "%04d-%02d" % (y + (m // 12), m % 12 + 1)


def simulated_rows(rng, companies, months, econ_vals, drop_prob):
    """SIMULATED rows of the h1 view: one row per (company, buy month) kept with probability 1 - drop_prob."""
    rows = []
    for eid, eco in companies:
        lag_w = 0.1
        for mo in months:
            if rng.random() < drop_prob:
                continue
            si = "" if rng.random() < 0.1 else repr(round(rng.gauss(0.01, 0.05), 6))
            z_imf = (float(econ_vals[(eco, mo)]["imf_real_gdp_growth"] or W5[eco]["imf_real_gdp_growth"][0]) - W5[eco]["imf_real_gdp_growth"][0]) / W5[eco]["imf_real_gdp_growth"][1]
            m = 0.01 * z_imf + rng.gauss(0.0, 0.05)
            w = 0.0 if rng.random() < 0.03 else math.exp(math.log(0.1) + rng.gauss(0.0, 0.3))
            row = {
                "entity_id": eid, "month": mo, "buy_month": mo, "sell_month": next_month(mo),
                "jurisdiction_exchange": eco, "home_economy_iso2": eco,
                "m_direction": repr(m), "w_gap": repr(w), "lag1_w_gap": repr(lag_w),
                "real_2025_usd_mcap_fx": repr(math.exp(rng.gauss(20.0, 1.0))),
                "share_issuance_12m": si,
            }
            row.update(econ_vals[(eco, mo)])
            rows.append(row)
            lag_w = w if w > 0 else 0.1
    return rows


def build_world(seed=20261221):
    """SIMULATED world: training rows, evaluation rows, entity master rows, the Option 3a pool adjustment and a small frozen Cell 46 network (hidden size 6) whose fields are those of a stored model."""
    import cell46_abnormal_gated_nn as ws
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    train_cos = [("E_TW_8%05d" % i, "TW") for i in range(16)] + [("E_US_8%05d" % i, "US") for i in range(16)]
    tw_eval = [("E_TW_9%05d" % i, "TW") for i in range(12)]
    us_eval = [("E_US_9%05d" % i, "US") for i in range(8)]
    tr_econ = simulated_economy_values(rng, TRAIN_MONTHS)
    ev_econ = simulated_economy_values(rng, EVAL_MONTHS + ["2021-01"], missing_cells={("TW", "2019-05")})
    train_rows = simulated_rows(rng, train_cos, TRAIN_MONTHS, tr_econ, 0.0)
    eval_rows = simulated_rows(rng, tw_eval + us_eval, EVAL_MONTHS, ev_econ, 0.15)
    # A month with only 3 companies (below the floor of 5), and a second row of one company in one buy month (another sell month).
    eval_rows = [r for r in eval_rows if not (r["buy_month"] == "2020-12" and r["entity_id"] not in ("E_TW_900000", "E_TW_900001", "E_US_900000"))]
    extra = dict(next(r for r in eval_rows if r["entity_id"] == "E_TW_900002" and r["buy_month"] == "2019-03"))
    extra["sell_month"] = "2019-05"
    extra["m_direction"] = repr(float(extra["m_direction"]) + 0.02)
    eval_rows.append(extra)
    em = []
    for i, (eid, eco) in enumerate(tw_eval + us_eval):
        sid = ("S_TW_A" if i < 6 else "S_TW_B") if eco == "TW" else "S_US"
        em.append({"entity_id": eid, "sampling_stratum_id": sid, "side": "locked_test_company", "jurisdiction_exchange": eco})
    for sid, n_extra, eco in (("S_TW_A", 14, "TW"), ("S_TW_B", 2, "TW"), ("S_US", 4, "US")):
        for k in range(n_extra):
            em.append({"entity_id": "E_%s_97%04d" % (eco, len(em) * 10 + k), "sampling_stratum_id": sid, "side": "locked_test_company", "jurisdiction_exchange": eco})
    override = {"S_TW_A": {"n_side_pool": 18}}
    win_prep = {"fixed_by_rule": {ws_locked_window(): {eco: {col: W5[eco][col] for col in ECON} for eco in W5}}}
    model = {
        "model_id": ws.MODEL_ID, "topology": "cell46_tanh_128", "feature_columns": FEATURES, "cutoff_month": "2018-12",
        "pooled_cross_market": True, "loss_mode": "option2a_mle", "gate_input_mode": "pre_softsign_z", "tail_mode": "gaussian",
        "win_prep": win_prep, "global_series_by_col": {}, "within_macro_cols": list(ECON),
        "train_rows_ref": train_rows, "cal_rows_ref": train_rows, "is_refit_variant": False, "fixed_m_df": 5.0,
    }
    pre = ws.prepare_locked_fold_feature_matrices(FEATURES, train_rows, eval_rows[:5], win_prep=win_prep, global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
    d_m, d_f, hid = 3, int(pre["X_flags_tr"].shape[1]), 6
    n_par = d_m + (d_m + d_f) * hid + hid + hid * 2 + 2 + 2
    theta = nrng.normal(0.0, 0.6, size=n_par)
    model["fit_obj"] = {
        "theta": theta, "d_metrics": d_m, "d_flags": d_f, "hidden1": 0, "hidden2": hid, "topology": "cell46_tanh_128",
        "loss_mode": "option2a_mle", "tau_p": 0.05, "tau_frac": 0.3, "tail_mode": "gaussian", "max_multiplier": 3.0,
        "mu_m": 0.0, "sd_m": 0.05, "mu_z": math.log(0.1), "sd_z": 0.3, "beta_ne_m": 0.0, "beta_ne_z": 0.0,
        "train_sorted_cols": None, "n_params": n_par,
    }
    pr = ws.predict_frozen_cell46_model_on_rows(model, train_rows)
    m_tr = np.array([float(r["m_direction"]) for r in train_rows])
    w_tr = np.array([float(r["w_gap"]) for r in train_rows])
    pos = w_tr > 0.0
    model.update({
        "cal_r_m": m_tr - pr["pred_m"], "cal_r_z_pos": np.log(w_tr[pos]) - np.asarray(pr["pred_z"])[pos],
        "cal_pos_mask": pos, "cal_w_tr": w_tr, "cal_m_tr": m_tr,
    })
    return {"ws": ws, "train_rows": train_rows, "eval_rows": eval_rows, "em": em, "override": override, "model": model, "flag_names": pre["flag_names"]}


def ws_locked_window():
    from core.stage5_locked_mitigation_and_macro_diagnostics import LOCKED_WINDOW
    return LOCKED_WINDOW


_WORLD = {}


def world():
    """The simulated world, built once per test run."""
    if "w" not in _WORLD:
        _WORLD["w"] = build_world()
    return _WORLD["w"]


def make_backend(M, w):
    """The module's backend with the four Stage 6 loaders replaced by test doubles that hand out the simulated world (scoring stays the module's own Stage 6 call)."""
    b = M.default_backend()

    def load_model(paths, b_, entry):
        return {"model": w["model"], "verification": {"simulated": True}, "artifact_sha256": "simulated", "roster_lock_sha256": "simulated", "roster_lock_version": 0, "code_manifest_files_changed_since_lock": []}

    def load_rows(paths, b_, entry):
        return b_["adapters"].filter_rows_to_entry_market(entry, w["eval_rows"]), w["em"]

    b.update({
        "load_model": load_model, "load_rows": load_rows, "load_override": lambda paths, b_: w["override"],
        "build_paths": lambda root: {"repo_root": str(root)}, "find_repo_root": lambda p: Path(p),
    })
    return b


def build_saved_s2(M, b, w, roles):
    """The saved S2 summary of the simulated world, made as Stage 6 made it: the module's Stage 6 scoring call, `to_json_safe` and `summarize_result_record`."""
    seq = b["seq"]
    records = []
    for role, key in M.ENTRY_ROLES:
        if role not in roles:
            continue
        entry = M.roster_entry(b, key)
        rows, em = b["load_rows"](None, b, entry)
        result = M.score_as_stage6(b, entry, w["model"], rows, em, w["override"])
        rec = {"entry_key": key, "view": "h1", "tw_test_subset": "tw_test_a", "eval_label": "Q4_18", "train_cutoff_month": "2018-12", "status": result["status"], "result": seq.to_json_safe(result, _counter=[0])}
        records.append(seq.summarize_result_record(rec))
    return json.loads(seq.json_text({"results": records}))


def run_main(M, argv, backend):
    """Runs `main` and returns (exit code, printed lines, progress labels)."""
    buf = io.StringIO()
    labels = []
    with contextlib.redirect_stdout(buf):
        rc = M.main(argv, backend=backend, progress=labels.append)
    return rc, buf.getvalue().splitlines(), labels


def out_args(tmp, s2_path, extra=()):
    return ["--repo-root", str(tmp), "--s2-summary", str(s2_path), "--out-json", str(Path(tmp) / "out" / "summary.json"), "--out-report", str(Path(tmp) / "out" / "report.md"), "--figures-dir", str(Path(tmp) / "out" / "figs")] + list(extra)


# ----------------------------------------------------------------------------------------------------------------------
# Placebo shifts.
# ----------------------------------------------------------------------------------------------------------------------

def tiny_rows():
    """SIMULATED: two TW companies with gaps and one US company; one TW economy-month (2019-03) has no row of any TW company."""
    vals = {"2019-01": "1.0", "2019-02": "2.0", "2019-03": "3.0", "2019-04": "4.0", "2019-05": "5.0", "2019-06": "6.0"}
    rows = []
    for eid, months in (("E_TW_900101", ["2019-01", "2019-02", "2019-04", "2019-05"]), ("E_TW_900102", ["2019-01", "2019-02", "2019-04", "2019-06"])):
        for k, mo in enumerate(months):
            rows.append({"entity_id": eid, "buy_month": mo, "month": mo, "sell_month": next_month(mo), "home_economy_iso2": "TW", "jurisdiction_exchange": "TW", "imf_real_gdp_growth": vals[mo], "share_issuance_12m": "%s.%d" % (eid[-1], k)})
    for k, mo in enumerate(["2019-01", "2019-02", "2019-03", "2019-04", "2019-05", "2019-06"]):
        rows.append({"entity_id": "E_US_900201", "buy_month": mo, "month": mo, "sell_month": next_month(mo), "home_economy_iso2": "US", "jurisdiction_exchange": "US", "imf_real_gdp_growth": str(10 + k), "share_issuance_12m": "9.%d" % k})
    return rows


class PlaceboShiftTests(unittest.TestCase):
    M = None

    def parse(self, v):
        from core.stage5_hazard_mitigation_diagnostics import _parse_float_opt
        return _parse_float_opt(v)

    def test_calendar_shift_of_economy_level_measures_uses_the_economy_table_and_the_calendar_circle(self):
        rows = tiny_rows()
        kinds = {"imf_real_gdp_growth": "economy_level", "share_issuance_12m": "company_level"}
        out, diag = self.M.placebo_shift_rows(rows, kinds, 1, self.parse)
        got = {(r["entity_id"], r["buy_month"]): r["imf_real_gdp_growth"] for r in out}
        # Span 2019-01..2019-06 (6 months); source of t is t-1, of 2019-01 is 2019-06. TW 2019-03 has no row: the TW row of 2019-04 gets a missing value.
        self.assertEqual(got[("E_TW_900101", "2019-01")], repr(6.0))
        self.assertEqual(got[("E_TW_900101", "2019-02")], repr(1.0))
        self.assertEqual(got[("E_TW_900101", "2019-04")], "")
        self.assertEqual(got[("E_TW_900101", "2019-05")], repr(4.0))
        self.assertEqual(got[("E_TW_900102", "2019-06")], repr(5.0))
        self.assertEqual(got[("E_US_900201", "2019-03")], repr(11.0))
        self.assertEqual(diag["calendar_span_months"], 6)
        self.assertEqual(diag["economy_level_cells_missing_after"], 2)
        self.assertEqual(diag["economy_level_cells_missing_before"], 0)

    def test_position_shift_of_company_level_measures_follows_the_companys_own_sorted_rows(self):
        rows = tiny_rows()
        kinds = {"imf_real_gdp_growth": "economy_level", "share_issuance_12m": "company_level"}
        shuffled = list(reversed(rows))
        out, diag = self.M.placebo_shift_rows(shuffled, kinds, 1, self.parse)
        got = {(r["entity_id"], r["buy_month"]): r["share_issuance_12m"] for r in out}
        # Company ...101 positions 0..3 = months 01, 02, 04, 05 with values 1.0, 1.1, 1.2, 1.3; shift 1 by position.
        self.assertEqual(got[("E_TW_900101", "2019-01")], "1.3")
        self.assertEqual(got[("E_TW_900101", "2019-02")], "1.0")
        self.assertEqual(got[("E_TW_900101", "2019-04")], "1.1")
        self.assertEqual(got[("E_TW_900101", "2019-05")], "1.2")
        self.assertEqual(got[("E_US_900201", "2019-01")], "9.5")
        self.assertEqual([(r["entity_id"], r["buy_month"]) for r in out], [(r["entity_id"], r["buy_month"]) for r in shuffled])
        self.assertEqual(diag["companies_with_unshifted_company_level_values"], 0)
        out4, diag4 = self.M.placebo_shift_rows(rows, kinds, 4, self.parse)
        self.assertEqual(diag4["companies_with_unshifted_company_level_values"], 2)
        self.assertEqual({(r["entity_id"], r["buy_month"]): r["share_issuance_12m"] for r in out4 if r["entity_id"] != "E_US_900201"}, {(r["entity_id"], r["buy_month"]): r["share_issuance_12m"] for r in rows if r["entity_id"] != "E_US_900201"})

    def test_shift_zero_is_the_identity_and_leaves_the_input_rows_untouched(self):
        rows = tiny_rows()
        before = copy.deepcopy(rows)
        kinds = {"imf_real_gdp_growth": "economy_level", "share_issuance_12m": "company_level"}
        out, _ = self.M.placebo_shift_rows(rows, kinds, 0, self.parse)
        self.assertEqual(rows, before)
        for a, c in zip(rows, out):
            for col in kinds:
                self.assertEqual(self.parse(a[col]), self.parse(c[col]))
        w = world()
        b = make_backend(self.M, w)
        kinds_w = self.M.classify_measures(w["model"], b)
        shifted, _ = self.M.placebo_shift_rows(w["eval_rows"], kinds_w, 0, b["parse_float"])
        p0 = self.M.predict_rows(w["model"], w["eval_rows"], b)
        p1 = self.M.predict_rows(w["model"], shifted, b)
        self.assertEqual(p0["pred_m"].tobytes(), p1["pred_m"].tobytes())
        self.assertEqual(p0["pred_z"].tobytes(), p1["pred_z"].tobytes())

    def test_refusal_when_companies_of_one_economy_disagree_in_a_month(self):
        rows = tiny_rows()
        rows[1] = dict(rows[1], imf_real_gdp_growth="2.5")
        kinds = {"imf_real_gdp_growth": "economy_level"}
        with self.assertRaises(self.M.EconomyDisagreementError) as ctx:
            self.M.placebo_shift_rows(rows, kinds, 12, self.parse)
        self.assertEqual(ctx.exception.label, "economy_values_disagree:imf_real_gdp_growth:1")
        rows2 = tiny_rows()
        rows2[4] = dict(rows2[4], imf_real_gdp_growth="")
        with self.assertRaises(self.M.EconomyDisagreementError):
            self.M.build_economy_month_tables(rows2, ["imf_real_gdp_growth"], self.parse)


# ----------------------------------------------------------------------------------------------------------------------
# Baseline and identity.
# ----------------------------------------------------------------------------------------------------------------------

class BaselineTests(unittest.TestCase):
    M = None

    def test_all_at_baseline_sets_every_fixed_measure_to_exactly_zero_at_the_network_input(self):
        w = world()
        b = make_backend(self.M, w)
        pr = self.M.predict_rows(w["model"], w["eval_rows"], b, baseline_measures=FEATURES)
        X_in = np.asarray(pr["network_input"])
        d_m = len(pr["metric_names"])
        self.assertTrue(np.all(X_in[:, :d_m] == 0.0))
        for m in FEATURES:
            j = pr["metric_names"].index(m)
            self.assertTrue(np.all(np.asarray(pr["X_tail_z_te"])[:, j] == 0.0))
            self.assertTrue(np.all(np.asarray(pr["obs_mask_te"])[:, j]))
            if f"miss_{m}" in pr["flag_names"]:
                self.assertTrue(np.all(X_in[:, d_m + pr["flag_names"].index(f"miss_{m}")] == 0.0))
        self.assertIn("miss_share_issuance_12m", pr["flag_names"])
        real = self.M.predict_rows(w["model"], w["eval_rows"], b)
        self.assertGreater(int(np.sum(~np.asarray(real["obs_mask_te"])[:, FEATURES.index("share_issuance_12m")])), 0)
        self.assertLess(float(np.std(pr["pred_m"])), 1e-12)

    def test_one_at_baseline_changes_only_that_measures_columns(self):
        w = world()
        b = make_backend(self.M, w)
        real = self.M.predict_rows(w["model"], w["eval_rows"], b)
        one = self.M.predict_rows(w["model"], w["eval_rows"], b, baseline_measures=("home_m2_12m_pct",))
        j = real["metric_names"].index("home_m2_12m_pct")
        for k in range(len(real["metric_names"])):
            if k == j:
                self.assertTrue(np.all(np.asarray(one["X_metrics_te"])[:, k] == 0.0))
            else:
                self.assertEqual(np.asarray(one["X_metrics_te"])[:, k].tobytes(), np.asarray(real["X_metrics_te"])[:, k].tobytes())

    def test_identity_intervention_gives_delta_exactly_zero_in_every_counted_month(self):
        w = world()
        b = make_backend(self.M, w)
        model, rows = w["model"], w["eval_rows"]
        real = self.M.predict_rows(model, rows, b)
        same = self.M.predict_rows(model, rows, b, baseline_measures=())
        ctx = self.M.scale_context(model, rows, b)
        d0 = self.M.row_densities(model, ctx, real["pred_m"], real["pred_z"], b)
        d1 = self.M.row_densities(model, ctx, same["pred_m"], same["pred_z"], b)
        cos, wv, _ = self.M.company_weights(rows, w["em"], w["override"], b)
        idx = self.M.build_pair_index(rows, cos, wv, np)
        for head in self.M.HEADS:
            cols = self.M.monthly_tests(idx, self.M.pair_means(idx, d0[head] - d1[head], np), 5, sp_stats)
            counted = [d for d in cols["delta"] if d is not None]
            self.assertGreater(len(counted), 10)
            self.assertTrue(all(d == 0.0 for d in counted))
            self.assertTrue(all(p is None for p in cols["p_one_sided"]))

    def test_gate_input_at_network_zero(self):
        x = np.array([-2.0, -1.0, 0.5, 1.0, 3.0])
        self.assertEqual(self.M.gate_input_at_network_zero(x, x.copy(), np.ones(5, dtype=bool), np), (0.0, "same_value"))
        t = np.array([-1.0, 0.0, 1.0, 2.0, 3.0])
        v, s = self.M.gate_input_at_network_zero(x, t, np.ones(5, dtype=bool), np)
        self.assertEqual(s, "interpolated")
        self.assertAlmostEqual(v, 1.0 / 1.5 * 1.0 + 0.0, places=12)
        self.assertEqual(self.M.gate_input_at_network_zero(np.array([1.0, -1.0]), np.array([0.0, 1.0]), np.ones(2, dtype=bool), np)[1], "not_monotone")

    def test_constant_predictor_flag(self):
        self.assertTrue(self.M.constant_predictor_flag(np.full(10, 0.1), np.full(10, -2.0) + 1e-9 * np.arange(10), np)["is_constant_predictor"])
        self.assertFalse(self.M.constant_predictor_flag(np.linspace(0, 1, 10), np.zeros(10), np)["is_constant_predictor"])


# ----------------------------------------------------------------------------------------------------------------------
# Monthly aggregation.
# ----------------------------------------------------------------------------------------------------------------------

class AggregationTests(unittest.TestCase):
    M = None

    def simulated_index(self, seed):
        rng = np.random.default_rng(seed)
        cos = ["E_TW_9%05d" % i for i in range(9)]
        weights = rng.uniform(0.5, 4.0, size=len(cos))
        rows = []
        for i, c in enumerate(cos):
            for mo in ("2019-01", "2019-02", "2019-03", "2019-04"):
                if rng.random() < 0.25:
                    continue
                for _ in range(1 + int(rng.random() < 0.3)):
                    rows.append({"entity_id": c, "buy_month": mo})
        vals = rng.normal(0.0, 1.0, size=len(rows))
        return rows, cos, weights, vals

    def test_monthly_aggregation_equals_the_stage6_month_series(self):
        import stages.stage6_locked_test as s6
        for seed in (1, 2, 3):
            rows, cos, weights, vals = self.simulated_index(seed)
            idx = self.M.build_pair_index(rows, cos, weights, np)
            mine = self.M.month_weighted_means(idx, vals, np)
            co_idx = np.array([cos.index(r["entity_id"]) for r in rows])
            ref_idx = s6._build_month_series_index(co_idx, [r["buy_month"] for r in rows], weights, len(cos), np)
            ref = s6._month_series_ipw_scores(ref_idx, vals, np)
            self.assertEqual(idx["months"], list(ref_idx["months"]))
            self.assertEqual([int(x) for x in idx["month_company_counts"]], [int(x) for x in ref_idx["month_company_counts"]])
            self.assertLessEqual(max(abs(a - c) for a, c in zip(mine, ref)), 1e-12)

    def test_monthly_aggregation_against_brute_force_and_overall_mean_against_engine_formula(self):
        rows, cos, weights, vals = self.simulated_index(7)
        idx = self.M.build_pair_index(rows, cos, weights, np)
        mine = self.M.month_weighted_means(idx, vals, np)
        for t, mo in enumerate(idx["months"]):
            pairs = {}
            for r, v in zip(rows, vals):
                if r["buy_month"] == mo:
                    pairs.setdefault(r["entity_id"], []).append(v)
            num = sum(weights[cos.index(c)] * (sum(v) / len(v)) for c, v in pairs.items())
            den = sum(weights[cos.index(c)] for c in pairs)
            self.assertAlmostEqual(mine[t], num / den, places=12)
        per_co = {}
        for r, v in zip(rows, vals):
            per_co.setdefault(r["entity_id"], []).append(v)
        wn = {c: weights[i] / weights[[cos.index(k) for k in per_co]].sum() for i, c in enumerate(cos) if c in per_co}
        brute = sum(wn[c] * (sum(v) / len(v)) for c, v in per_co.items())
        present = [c for c in cos if c in per_co]
        idx2 = self.M.build_pair_index(rows, present, np.array([weights[cos.index(c)] for c in present]), np)
        self.assertAlmostEqual(self.M.overall_weighted_mean(idx2, vals, np), brute, places=12)

    def test_company_weights_are_the_engine_option3a_weights(self):
        w = world()
        b = make_backend(self.M, w)
        cos, wv, side = self.M.company_weights(w["eval_rows"], w["em"], w["override"], b)
        self.assertEqual(side, "locked_test_company")
        got = dict(zip(cos, wv))
        self.assertAlmostEqual(got["E_TW_900000"], 18.0 / 6.0, places=12)
        self.assertAlmostEqual(got["E_TW_900006"], 8.0 / 6.0, places=12)
        self.assertAlmostEqual(got["E_US_900000"], 12.0 / 8.0, places=12)


# ----------------------------------------------------------------------------------------------------------------------
# Statistics.
# ----------------------------------------------------------------------------------------------------------------------

def brute_weighted_test(d, w):
    n = len(d)
    sw = sum(w)
    delta = sum(a * c for a, c in zip(w, d)) / sw
    se = math.sqrt(n / (n - 1) * sum((c * c) * (a - delta) ** 2 for a, c in zip(d, w))) / sw
    kish = sw * sw / sum(c * c for c in w)
    return delta, se, kish - 1.0


def brute_bh(p_values, level):
    fam = [Fraction(float(p)) for p in p_values if p is not None]
    m = len(fam)
    thresh = None
    for k, p in enumerate(sorted(fam), start=1):
        if p <= Fraction(k, m) * Fraction(level):
            thresh = p
    return [(p is not None and thresh is not None and Fraction(float(p)) <= thresh) for p in p_values]


class StatisticsTests(unittest.TestCase):
    M = None

    def test_weighted_paired_test_against_brute_force_and_scipy(self):
        rng = random.Random(5)
        for _ in range(25):
            n = rng.randint(2, 30)
            d = [rng.gauss(0.05, 0.3) for _ in range(n)]
            w = [rng.uniform(0.2, 5.0) for _ in range(n)]
            res = self.M.weighted_paired_test(d, w, sp_stats)
            delta, se, df = brute_weighted_test(d, w)
            self.assertAlmostEqual(res["delta"], delta, places=12)
            self.assertAlmostEqual(res["se"], se, places=12)
            self.assertAlmostEqual(res["df"], df, places=10)
            self.assertAlmostEqual(res["p_one_sided"], float(sp_stats.t.sf(delta / se, df)), places=12)
        d = [rng.gauss(0.1, 0.2) for _ in range(12)]
        res = self.M.weighted_paired_test(d, [1.0] * 12, sp_stats)
        ref = sp_stats.ttest_1samp(d, 0.0, alternative="greater")
        self.assertAlmostEqual(res["p_one_sided"], float(ref.pvalue), places=12)
        self.assertAlmostEqual(res["df"], 11.0, places=12)
        self.assertIsNone(self.M.weighted_paired_test([0.3], [2.0], sp_stats)["se"])
        self.assertIsNone(self.M.weighted_paired_test([0.3, 0.3], [1.0, 2.0], sp_stats)["p_one_sided"])

    def test_benjamini_hochberg_with_fractions_against_brute_force_and_scipy(self):
        cases = [[0.01, 0.02, 0.03, 0.04, 0.05], [0.001, None, 0.2, 0.012, 0.04, 0.5], [0.3, 0.4], [None, None], [0.05 / 3.0, 0.1, 0.6]]
        rng = random.Random(9)
        for _ in range(40):
            cases.append([rng.random() ** 3 for _ in range(rng.randint(1, 25))])
        for ps in cases:
            got = self.M.benjamini_hochberg_exact(ps)
            self.assertEqual(got, brute_bh(ps, Fraction(1, 20)))
        self.assertEqual(self.M.benjamini_hochberg_exact([0.01, 0.02, 0.03, 0.04, 0.05]), [True, True, True, False, False])
        rng = random.Random(11)
        for _ in range(30):
            ps = [rng.random() ** 4 for _ in range(rng.randint(2, 30))]
            adj = sp_stats.false_discovery_control(ps, method="bh")
            if any(abs(a - 0.05) < 1e-9 for a in adj):
                continue
            self.assertEqual(self.M.benjamini_hochberg_exact(ps), [bool(a <= 0.05) for a in adj])

    def test_monthly_tests_apply_the_floor_and_the_counts(self):
        rows, cos, weights, vals = AggregationTests.simulated_index(self, 4)
        idx = self.M.build_pair_index(rows, cos, weights, np)
        dp = self.M.pair_means(idx, vals, np)
        cols = self.M.monthly_tests(idx, dp, 5, sp_stats)
        for t, (a, z) in enumerate(idx["month_slices"]):
            if z - a < 5:
                self.assertIsNone(cols["delta"][t])
            else:
                delta, se, df = brute_weighted_test(dp[a:z].tolist(), idx["pair_weight"][a:z].tolist())
                self.assertAlmostEqual(cols["delta"][t], delta, places=12)
                self.assertAlmostEqual(cols["se"][t], se, places=12)
        cols7 = self.M.monthly_tests(idx, dp, 7, sp_stats)
        self.assertTrue(any(d is None for d in cols7["delta"]))
        s = self.M.intervention_summary({"n_companies": [5, 5, 3], "delta": [0.2, -0.1, None], "se": [0.05, 0.05, None], "kish_n": [5.0, 5.0, None], "df": [4.0, 4.0, None], "p_one_sided": [0.008, 0.9, None]}, with_interval=True, sp_stats=sp_stats)
        self.assertEqual(s["counts"], {"counted_months": 2, "months_delta_positive": 1, "months_p_below_0_05": 1, "months_bh_5pct": 1, "counted_months_without_p": 0})
        q = float(sp_stats.t.ppf(0.975, 4.0))
        self.assertAlmostEqual(s["ci95_low"][0], 0.2 - q * 0.05, places=12)


# ----------------------------------------------------------------------------------------------------------------------
# Sensitivity (finite differences).
# ----------------------------------------------------------------------------------------------------------------------

def analytic_pred_derivative(w, rows, measure_j, dX_du):
    """Analytic derivative of pred_m and pred_z with respect to the gate input of measure j, by the chain rule through the simulated network (independent of the module): the network input of j is X_j * eff_mult_j, so d pred / d u = sd * sum_k W3[k] (1 - H2_k^2) W2[j, k] * eff_mult_j * dX_j/du."""
    ws = w["ws"]
    model = w["model"]
    fo = model["fit_obj"]
    pre = ws.prepare_locked_fold_feature_matrices(FEATURES, model["train_rows_ref"], rows, win_prep=model["win_prep"], global_series_by_col={}, cutoff_month="2018-12", pooled_cross_market=True, np=np, sp_stats=sp_stats)
    gate = ws.compute_abnormal_gate_mask(pre["X_tail_z_te"], pre["obs_mask_te"], tau_p=fo["tau_p"], tau_frac=fo["tau_frac"], tail_mode="gaussian", np=np, sp_stats=sp_stats)
    d_m, d_f, hid = fo["d_metrics"], fo["d_flags"], fo["hidden2"]
    th = np.asarray(fo["theta"])
    alpha = th[:d_m]
    i = d_m
    W2 = th[i:i + (d_m + d_f) * hid].reshape(d_m + d_f, hid)
    i += (d_m + d_f) * hid
    b2 = th[i:i + hid]
    i += hid
    W3 = th[i:i + hid * 2].reshape(hid, 2)
    mult = 1.0 + (fo["max_multiplier"] - 1.0) / (1.0 + np.exp(-alpha))
    eff = 1.0 + (mult[None, :] - 1.0) * gate["active_boost_mask"]
    X_in = np.concatenate([pre["X_metrics_te"] * eff, pre["X_flags_te"]], axis=1)
    H2 = np.tanh(X_in @ W2 + b2[None, :])
    g = (1.0 - H2 ** 2) * W2[measure_j][None, :]
    dm = fo["sd_m"] * (g @ W3[:, 0]) * eff[:, measure_j] * dX_du
    dz = fo["sd_z"] * (g @ W3[:, 1]) * eff[:, measure_j] * dX_du
    return dm, dz, pre


class SensitivityTests(unittest.TestCase):
    M = None

    def setUp(self):
        self.w = world()
        self.b = make_backend(self.M, self.w)
        self.rows = self.w["eval_rows"]
        self.model = self.w["model"]
        self.ctx = self.M.scale_context(self.model, self.rows, self.b)
        self.real = self.M.predict_rows(self.model, self.rows, self.b)

    def fd(self, measure, kind, step):
        j = FEATURES.index(measure)
        return self.M.finite_difference_rows(self.model, self.rows, self.ctx, measure, kind, step, self.real["obs_mask_te"][:, j], self.b)

    def test_finite_difference_of_an_economy_level_measure_matches_the_analytic_derivative(self):
        fd = self.fd("imf_real_gdp_growth", "economy_level", 1e-4)
        dm, dz, pre = analytic_pred_derivative(self.w, self.rows, 0, np.ones(len(self.rows)))
        same = (fd["gate_plus"] == fd["gate_minus"]) & (fd["gate_plus"] == self.real["gate"]) & fd["obs"]
        self.assertGreater(int(np.sum(same)), 100)
        self.assertTrue(np.allclose(fd["pred_m"][same], dm[same], rtol=1e-5, atol=1e-9))
        self.assertTrue(np.allclose(fd["pred_z"][same], dz[same], rtol=1e-5, atol=1e-9))
        self.assertGreater(float(np.max(np.abs(dm[same]))), 1e-4)

    def test_finite_difference_of_a_company_level_measure_matches_the_analytic_derivative(self):
        from core.stage5_hazard_mitigation_diagnostics import _robust_center_scale
        j = FEATURES.index("share_issuance_12m")
        tr = np.array([float(r["share_issuance_12m"]) if r["share_issuance_12m"] else np.nan for r in self.model["train_rows_ref"]])
        tr = tr[np.isfinite(tr)]
        med = float(np.median(tr))
        q25, q75 = np.percentile(tr, [25.0, 75.0])
        s_gate = float(q75 - q25) / 1.3489795003920134
        _, rscale = _robust_center_scale(tr, np)
        v_tr = (tr - med) / rscale
        sd_s = float(np.std(v_tr / (1.0 + np.abs(v_tr))))
        te = np.array([float(r["share_issuance_12m"]) if r["share_issuance_12m"] else np.nan for r in self.rows])
        v = (te - med) / rscale
        dX_du = np.where(np.isfinite(v), (s_gate / rscale) / (1.0 + np.abs(np.nan_to_num(v))) ** 2 / sd_s, 0.0)
        fd = self.fd("share_issuance_12m", "company_level", 1e-4)
        dm, dz, pre = analytic_pred_derivative(self.w, self.rows, j, dX_du)
        same = (fd["gate_plus"] == fd["gate_minus"]) & (fd["gate_plus"] == self.real["gate"]) & fd["obs"] & np.isfinite(v)
        self.assertGreater(int(np.sum(same)), 100)
        self.assertTrue(np.allclose(fd["pred_m"][same], dm[same], rtol=1e-4, atol=1e-9))
        self.assertTrue(np.all(np.isnan(fd["pred_m"][~np.isfinite(v)])))

    def test_density_derivative_is_the_chain_rule_of_the_prediction_derivatives(self):
        fd = self.fd("home_m2_12m_pct", "economy_level", 1e-4)
        e = 1e-6
        base = self.M.row_densities(self.model, self.ctx, self.real["pred_m"], self.real["pred_z"], self.b)
        dpm = self.M.row_densities(self.model, self.ctx, self.real["pred_m"] + e, self.real["pred_z"], self.b)
        dmm = self.M.row_densities(self.model, self.ctx, self.real["pred_m"] - e, self.real["pred_z"], self.b)
        dpz = self.M.row_densities(self.model, self.ctx, self.real["pred_m"], self.real["pred_z"] + e, self.b)
        dmz = self.M.row_densities(self.model, self.ctx, self.real["pred_m"], self.real["pred_z"] - e, self.b)
        same = (fd["gate_plus"] == fd["gate_minus"]) & fd["obs"]
        for head in self.M.HEADS:
            chain = (dpm[head] - dmm[head]) / (2 * e) * fd["pred_m"] + (dpz[head] - dmz[head]) / (2 * e) * fd["pred_z"]
            self.assertTrue(np.allclose(fd["density"][head][same], chain[same], rtol=1e-3, atol=1e-6))
            self.assertTrue(np.all(np.isfinite(base[head])))
        fd2 = self.fd("home_m2_12m_pct", "economy_level", 1e-3)
        same2 = same & (fd2["gate_plus"] == fd2["gate_minus"])
        self.assertTrue(np.allclose(fd["density"][self.M.PRIMARY_HEAD][same2], fd2["density"][self.M.PRIMARY_HEAD][same2], rtol=1e-3, atol=1e-6))

    def test_monthly_summaries_and_gate_switch_share_against_brute_force(self):
        rows = [{"entity_id": c, "buy_month": mo} for mo in ("2019-01", "2019-02") for c in ("E_TW_900001", "E_TW_900002", "E_TW_900003", "E_US_900001", "E_US_900002", "E_US_900003")]
        rows.append({"entity_id": "E_TW_900001", "buy_month": "2019-01"})
        cos = sorted({r["entity_id"] for r in rows})
        wts = np.array([1.0, 2.0, 3.0, 1.5, 0.5, 4.0])
        idx = self.M.build_pair_index(rows, cos, wts, np)
        n = len(rows)
        rng = np.random.default_rng(3)
        dens = rng.normal(0.0, 1.0, size=n)
        obs = np.ones(n, dtype=bool)
        obs[[2, 9]] = False
        gp = np.zeros(n, dtype=bool)
        gm = np.zeros(n, dtype=bool)
        gp[[0, 4, 9]] = True
        gm[[0]] = True
        gm[[12, 7]] = True
        fd = {"density": {h: np.where(obs, dens, np.nan) for h in self.M.HEADS}, "obs": obs, "gate_plus": gp, "gate_minus": gm}
        out = self.M.sensitivity_for_measure(idx, fd, 5, np)
        for t, mo in enumerate(idx["months"]):
            pairs = {}
            switched = set()
            for i, r in enumerate(rows):
                if r["buy_month"] == mo and obs[i]:
                    pairs.setdefault(r["entity_id"], []).append(dens[i])
                    if gp[i] != gm[i]:
                        switched.add(r["entity_id"])
            wsum = sum(wts[cos.index(c)] for c in pairs)
            signed = sum(wts[cos.index(c)] * np.mean(v) for c, v in pairs.items()) / wsum
            absolute = sum(wts[cos.index(c)] * np.mean(np.abs(v)) for c, v in pairs.items()) / wsum
            self.assertAlmostEqual(out["heads"][self.M.PRIMARY_HEAD]["weighted_mean_signed_derivative"][t], signed, places=12)
            self.assertAlmostEqual(out["heads"][self.M.PRIMARY_HEAD]["weighted_mean_absolute_derivative"][t], absolute, places=12)
            self.assertAlmostEqual(out["gate_switch_share"][t], len(switched) / len(pairs), places=12)
        self.assertEqual(out["gate_switch_company_months_total"], 3)
        lm, counts = self.M.largest_measure_by_month({"a": out, "b": {"heads": {h: {"weighted_mean_absolute_derivative": [0.0, 1e9]} for h in self.M.HEADS}}}, self.M.PRIMARY_HEAD, 2)
        self.assertEqual(lm, ["a", "b"])
        self.assertEqual(counts, {"a": 1, "b": 1})


# ----------------------------------------------------------------------------------------------------------------------
# Privacy, the paragraph for the write-up, the whole run and its refusals.
# ----------------------------------------------------------------------------------------------------------------------

class PrivacyTests(unittest.TestCase):
    M = None

    def test_privacy_check_finds_forbidden_keys_identifiers_home_paths_and_long_lists(self):
        self.assertEqual(self.M.privacy_problems({"a": [1, 2], "b": {"c": "text"}}), [])
        self.assertTrue(any(p.startswith("forbidden_key") for p in self.M.privacy_problems({"x": {"ticker": "A"}})))
        self.assertTrue(any(p.startswith("forbidden_key") for p in self.M.privacy_problems({"x": [{"price": 1.0}]})))
        self.assertTrue(any(p.startswith("entity_like_text") for p in self.M.privacy_problems({"x": "E_TW_123456"})))
        self.assertTrue(any(p.startswith("home_path") for p in self.M.privacy_problems({"x": "/home/someone/file"})))
        self.assertTrue(any(p.startswith("long_list") for p in self.M.privacy_problems({"x": list(range(self.M.MAX_SUMMARY_LIST_ITEMS + 1))})))
        self.assertTrue(any(p.startswith("forbidden_label") for p in self.M.privacy_problems("text with " + "Gain" + " shown")))
        self.assertEqual(self.M.sanitize_label("bad E_US_123 at /home/x/y z"), "bad_<entity>_at_<path>_z")


class _RunFixture:
    """One full run of `main` on the simulated world for the module `M`, kept per module."""

    cache = {}

    @classmethod
    def get(cls, M):
        key = id(M)
        if key not in cls.cache:
            tmp = tempfile.TemporaryDirectory()
            w = world()
            b = make_backend(M, w)
            s2 = build_saved_s2(M_REAL, make_backend(M_REAL, w), w, ("fixed_8", "fixed_14"))
            s2_path = Path(tmp.name) / "s2.json"
            s2_path.write_text(json.dumps(s2), encoding="utf-8")
            rc, lines, labels = run_main(M, out_args(tmp.name, s2_path), b)
            cls.cache[key] = {"tmp": tmp, "b": b, "s2_path": s2_path, "rc": rc, "lines": lines, "labels": labels, "s2": s2}
        return cls.cache[key]


class WriteupParagraphTests(unittest.TestCase):
    M = None

    def setUp(self):
        self.fx = _RunFixture.get(self.M)
        self.assertEqual(self.fx["rc"], 0, self.fx["lines"])
        self.out = Path(self.fx["tmp"].name) / "out"
        self.summary = json.loads((self.out / "summary.json").read_text(encoding="utf-8"))

    def test_paragraph_numbers_are_the_computed_counts(self):
        par = self.M.build_writeup_paragraph(self.summary)
        self.assertEqual(par, self.summary["writeup_paragraph"])
        e = self.summary["entries"]["fixed_8"]
        c2 = e["heads"][self.M.COMPANION_HEAD]["counts"]
        c1 = e["heads"][self.M.PRIMARY_HEAD]["counts"]
        m = re.search(r"(\d+) calendar months had at least (\d+) scored companies and were counted\. In (\d+) of these (\d+) months, the measures as they were gave a higher.*?below 0\.05 in (\d+) of the (\d+) months and passed the Benjamini-Hochberg correction at 5% over the counted months in (\d+) of the (\d+) months\. In (\d+) of the (\d+) months, no single measure", par)
        self.assertIsNotNone(m)
        g = [int(x) for x in m.groups()]
        n2 = c2["counted_months"]
        self.assertEqual(g, [n2, e["min_companies_for_a_value"], c2["all_at_baseline"]["months_delta_positive"], n2, c2["all_at_baseline"]["months_p_below_0_05"], n2, c2["all_at_baseline"]["months_bh_5pct"], n2, c2["one_at_baseline"]["failure_months_unadjusted"], n2])
        self.assertIn("network with the %d fixed measures" % len(e["measures"]), par)
        m1 = re.search(r"the four counts were (\d+), (\d+), (\d+) and (\d+) of (\d+) counted months", par)
        self.assertEqual([int(x) for x in m1.groups()], [c1["all_at_baseline"]["months_delta_positive"], c1["all_at_baseline"]["months_p_below_0_05"], c1["all_at_baseline"]["months_bh_5pct"], c1["one_at_baseline"]["failure_months_unadjusted"], c1["counted_months"]])
        self.assertIn("frozen model only", par)
        self.assertIn("exploratory", par)
        self.assertIn(self.M.LABEL_FRAME if e["n_eff_kish_3a"] < 30 else "effective number", par)

    def test_paragraph_gives_the_totals_and_the_placebo_counts(self):
        """Added on 2026-12-21 by the main conversation (Claude Opus 5.5, effort max): the totals over all counted months, their one-sided p-values and the placebo counts in the paragraph are those of the summary, in the order setting 2, setting 1."""
        par = self.M.build_writeup_paragraph(self.summary)
        e = self.summary["entries"]["fixed_8"]
        t2 = e["interventions"]["all_at_baseline"][self.M.COMPANION_HEAD]["total_over_all_months"]
        t1 = e["interventions"]["all_at_baseline"][self.M.PRIMARY_HEAD]["total_over_all_months"]
        m = re.search(r"was ([+-]\d+\.\d{5}) \(setting 2\) and ([+-]\d+\.\d{5}) \(setting 1\) log10 density per company-month, with one-sided p-values for a gain of (\d\.\d\d) and (\d\.\d\d)\.", par)
        self.assertIsNotNone(m, par)
        self.assertEqual(m.groups(), ("%+.5f" % t2["delta"], "%+.5f" % t1["delta"], "%.2f" % t2["p_one_sided"], "%.2f" % t1["p_one_sided"]))
        p2 = e["heads"][self.M.COMPANION_HEAD]["counts"]["placebo"]
        p1 = e["heads"][self.M.PRIMARY_HEAD]["counts"]["placebo"]
        m = re.search(r"beat all (\d+) versions of themselves shifted by (\d+) to (\d+) months in (\d+) \(setting 2\) and (\d+) \(setting 1\) of the counted months, against (\d+\.\d) expected", par)
        self.assertIsNotNone(m, par)
        shifts = self.summary["constants"]["placebo_shifts_months"]
        self.assertEqual(m.groups(), (str(len(shifts)), str(min(shifts)), str(max(shifts)), str(p2["months_real_beats_all_7_shifts"]), str(p1["months_real_beats_all_7_shifts"]), "%.1f" % p2["expected_months_if_real_and_shifts_were_exchangeable"]))
        self.assertIn("can also happen by chance", par)
        self.assertNotEqual("%+.5f" % t2["delta"], "%+.5f" % t1["delta"], "the fixture must give the two settings different totals for the planted swap of the totals to be detectable")

    def test_report_ends_with_the_offered_paragraph(self):
        report = (self.out / "report.md").read_text(encoding="utf-8")
        tail = report.rstrip("\n").split("\n")
        self.assertEqual(tail[-1], self.summary["writeup_paragraph"])
        self.assertEqual(tail[-3], self.M.WRITEUP_SECTION_HEADING)
        self.assertEqual(report.rfind("\n## ") + 1, report.find(self.M.WRITEUP_SECTION_HEADING))
        self.assertTrue(report.startswith("**This report was written by an AI"))
        self.assertIn("It is not the student's write-up", report.split("\n")[0])

    def test_compare_with_writeup_reports_verbatim_occurrence_and_writes_nothing(self):
        tmp = Path(self.fx["tmp"].name)
        doc_yes = tmp / "writeup_yes.md"
        doc_no = tmp / "writeup_no.md"
        doc_yes.write_text("# Draft\n\nSome text.\n\n" + self.summary["writeup_paragraph"] + "\n\nMore.\n", encoding="utf-8")
        doc_no.write_text("# Draft\n\n" + self.summary["writeup_paragraph"].replace("exploratory", "tentative") + "\n", encoding="utf-8")
        before = sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in self.out.rglob("*"))
        rc, lines, labels = run_main(self.M, out_args(tmp, self.fx["s2_path"], ["--compare-with-writeup", str(doc_yes)]), self.fx["b"])
        self.assertEqual(rc, 0)
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("WRITEUP_PARAGRAPH occurs_verbatim=True"))
        rc, lines, labels = run_main(self.M, out_args(tmp, self.fx["s2_path"], ["--compare-with-writeup", str(doc_no)]), self.fx["b"])
        self.assertEqual(rc, 0)
        self.assertTrue(lines[0].startswith("WRITEUP_PARAGRAPH occurs_verbatim=False"))
        self.assertEqual(labels, [])
        after = sorted((p.name, p.stat().st_size, p.stat().st_mtime_ns) for p in self.out.rglob("*"))
        self.assertEqual(before, after)


class PipelineRunTests(unittest.TestCase):
    M = None

    @classmethod
    def setUpClass(cls):
        cls.fx = _RunFixture.get(cls.M)
        if cls.fx["rc"] != 0:
            raise AssertionError("main exit code %s: %s" % (cls.fx["rc"], cls.fx["lines"]))
        cls.out = Path(cls.fx["tmp"].name) / "out"
        cls.json_text = (cls.out / "summary.json").read_text(encoding="utf-8")
        cls.summary = json.loads(cls.json_text)
        cls.report = (cls.out / "report.md").read_text(encoding="utf-8")

    def test_outputs_written_and_both_entries_present(self):
        self.assertTrue((self.out / "figs" / self.M.FIGURE_NAME).read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))
        self.assertEqual(sorted(self.summary["entries"]), ["fixed_14", "fixed_8"])
        self.assertTrue(any(l.startswith("WROTE_JSON") for l in self.fx["lines"]))
        e14 = self.summary["entries"]["fixed_14"]
        self.assertEqual(e14["n_companies"], 8)
        self.assertEqual(self.summary["entries"]["fixed_8"]["n_companies"], 20)

    def test_reproduction_gate_passed_with_own_path_agreeing(self):
        for e in self.summary["entries"].values():
            self.assertTrue(e["reproduction"]["passed"])
            for h in self.M.HEADS:
                d = e["reproduction"]["own_path_differences"][h]
                self.assertLessEqual(max(d.values()), 1e-9)

    def test_totals_equal_engine_score_differences_and_months_below_floor_are_not_counted(self):
        e = self.summary["entries"]["fixed_8"]
        for name, by_head in e["interventions"].items():
            for h in self.M.HEADS:
                self.assertLessEqual(by_head[h]["total_over_all_months"]["abs_difference_to_engine"], 1e-9)
        t_last = e["months"].index("2020-12")
        self.assertLess(e["n_companies_by_month"][t_last], 5)
        self.assertIsNone(e["interventions"]["all_at_baseline"][self.M.PRIMARY_HEAD]["delta"][t_last])
        n_counted = sum(1 for c in e["n_companies_by_month"] if c >= 5)
        self.assertEqual(e["heads"][self.M.PRIMARY_HEAD]["counts"]["counted_months"], n_counted)
        ob = e["heads"][self.M.PRIMARY_HEAD]["counts"]["one_at_baseline"]
        self.assertEqual(ob["months_with_a_measure_p_below_0_05"] + ob["failure_months_unadjusted"], n_counted)
        self.assertEqual(ob["months_with_a_measure_bh_5pct_over_months_x_measures"] + ob["failure_months_bh"], n_counted)
        self.assertEqual(sorted(e["interventions"]), sorted(["all_at_baseline"] + ["one_at_baseline:%s" % m for m in FEATURES] + ["placebo_shift:%d" % k for k in self.M.PLACEBO_SHIFTS_MONTHS]))
        self.assertEqual(sorted(e["sensitivity"]), sorted(repr(float(h)) for h in self.M.FD_STEPS))

    def test_outputs_hold_no_identifier_home_path_or_forbidden_key(self):
        for text in (self.json_text, self.report):
            self.assertIsNone(ENTITY_RE.search(text))
            self.assertNotIn("/home/", text)
            self.assertNotIn("Gain" + " shown", text)

        def walk(node):
            if isinstance(node, dict):
                for k, v in node.items():
                    self.assertNotIn(str(k), {"entity_id", "ticker", "symbol", "price", "company_score_vec", "draw_prob_vec_3a", "y_high", "y_low"})
                    walk(v)
            elif isinstance(node, list):
                self.assertLessEqual(len(node), self.M.MAX_SUMMARY_LIST_ITEMS)
                for v in node:
                    walk(v)
        walk(self.summary)

    def test_labels(self):
        for e in self.summary["entries"].values():
            self.assertEqual(e["frame_label"], "not established for the frame" if e["n_eff_kish_3a"] < 30 else "established")
            self.assertEqual(e["unadjusted_label"], "Exploratory signal (unadjusted)")
        self.assertIn("Exploratory signal (unadjusted)", self.report)
        self.assertIn("not established for the frame", self.report)

    def test_check_mode_recomputes_equal_outputs_and_writes_nothing(self):
        before = sorted((p.name, p.read_bytes()) for p in self.out.rglob("*") if p.is_file())
        rc, lines, labels = run_main(self.M, out_args(self.fx["tmp"].name, self.fx["s2_path"], ["--check"]), self.fx["b"])
        self.assertEqual(rc, 0, lines)
        self.assertIn("CHECK json_equal=True report_equal=True figure_equal=True", lines)
        after = sorted((p.name, p.read_bytes()) for p in self.out.rglob("*") if p.is_file())
        self.assertEqual(before, after)

    def test_existing_outputs_are_refused_before_any_computation(self):
        before = sorted((p.name, p.read_bytes()) for p in self.out.rglob("*") if p.is_file())
        rc, lines, labels = run_main(self.M, out_args(self.fx["tmp"].name, self.fx["s2_path"]), self.fx["b"])
        self.assertEqual(rc, 2)
        self.assertEqual(labels, [])
        self.assertTrue(lines[0].startswith("REFUSED outputs_exist_without_overwrite"))
        after = sorted((p.name, p.read_bytes()) for p in self.out.rglob("*") if p.is_file())
        self.assertEqual(before, after)


class ReproductionRefusalTests(unittest.TestCase):
    M = None

    def test_reproduction_differences_respect_the_tolerance(self):
        fx = _RunFixture.get(M_REAL)
        rec = self.M.find_saved_record(fx["s2"], self.M.FIXED8)
        result = {"n_rows": rec["result_scalars"]["n_rows"], "n_companies": rec["result_scalars"]["n_companies"], "entity_universe_sha256": rec["result_scalars"]["entity_universe_sha256"], "scale_heads": copy.deepcopy(rec["scale_heads"])}
        mask = fx["b"]["mask_month_series"]
        self.assertEqual(self.M.reproduction_differences(result, rec, mask), [])
        t = next(i for i, v in enumerate(rec["scale_heads"][self.M.PRIMARY_HEAD]["month_series"]["ipw_score"]) if v is not None)
        r2 = copy.deepcopy(result)
        r2["scale_heads"][self.M.PRIMARY_HEAD]["month_series"]["ipw_score"][t] += 5e-10
        self.assertEqual(self.M.reproduction_differences(r2, rec, mask), [])
        r2["scale_heads"][self.M.PRIMARY_HEAD]["month_series"]["ipw_score"][t] += 2e-9
        diffs = self.M.reproduction_differences(r2, rec, mask)
        self.assertEqual(len(diffs), 1)
        self.assertIn("month_series.ipw_score[", diffs[0][0])
        r3 = copy.deepcopy(result)
        r3["scale_heads"][self.M.COMPANION_HEAD]["null_ref_ipw_score_option3a"] = None
        self.assertEqual(self.M.reproduction_differences(r3, rec, mask)[0][0], "%s.null_ref_ipw_score_option3a" % self.M.COMPANION_HEAD)

    def test_mismatch_with_the_saved_summary_exits_nonzero_and_writes_nothing(self):
        fx = _RunFixture.get(M_REAL)
        s2 = copy.deepcopy(fx["s2"])
        rec = next(r for r in s2["results"] if r["entry_key"] == self.M.FIXED8)
        vals = rec["scale_heads"][self.M.COMPANION_HEAD]["month_series"]["ipw_score"]
        t = next(i for i, v in enumerate(vals) if v is not None)
        vals[t] += 1e-6
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "s2.json"
            p.write_text(json.dumps(s2), encoding="utf-8")
            rc, lines, labels = run_main(self.M, out_args(tmp, p, ["--entries", "fixed_8"]), make_backend(self.M, world()))
            self.assertEqual(rc, 3)
            self.assertEqual(len(lines), 1)
            self.assertTrue(lines[0].startswith("REFUSED reproduction_mismatch first_difference=fixed_8:%s.month_series.ipw_score[" % self.M.COMPANION_HEAD), lines)
            self.assertFalse((Path(tmp) / "out").exists())

    def test_missing_scientific_stack_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = Path(tmp) / "run_without_numpy.py"
            script.write_text(
                "import sys, importlib.abc, importlib.util\n"
                "class Block(importlib.abc.MetaPathFinder):\n"
                "    def find_spec(self, name, path, target=None):\n"
                "        if name.split('.')[0] in ('numpy', 'scipy'):\n"
                "            raise ImportError('blocked by the test')\n"
                "        return None\n"
                "sys.meta_path.insert(0, Block())\n"
                "spec = importlib.util.spec_from_file_location('m', sys.argv[1])\n"
                "m = importlib.util.module_from_spec(spec)\n"
                "spec.loader.exec_module(m)\n"
                "sys.exit(m.main(sys.argv[2:]))\n", encoding="utf-8")
            dummy = Path(tmp) / "s2.json"
            dummy.write_text("{}", encoding="utf-8")
            proc = subprocess.run([sys.executable, "-I", "-B", str(script), str(Path(self.M.__file__)), "--s2-summary", str(dummy), "--out-json", str(Path(tmp) / "o" / "s.json"), "--out-report", str(Path(tmp) / "o" / "r.md"), "--figures-dir", str(Path(tmp) / "o" / "f")], capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 4, proc.stdout + proc.stderr)
            self.assertTrue(proc.stdout.startswith("REFUSED scientific_stack_missing"))
            self.assertFalse((Path(tmp) / "o").exists())


# ----------------------------------------------------------------------------------------------------------------------
# Planted defects (non-vacuity of every test class).
# ----------------------------------------------------------------------------------------------------------------------

PLANTED_DEFECTS = {
    "PlaceboShiftTests": [
        ("source_month = span[(pos[month_of_row(r, view_key)] - int(k)) % n_span]", "source_month = span[(pos[month_of_row(r, view_key)] + int(k)) % n_span]"),
        ("            src[i] = idxs[(p - k) % n]\n", "            src[i] = idxs[(p + k) % n]\n"),
        ("                if cell[mo] != v:\n", "                if cell[mo] != v and v is not None and cell[mo] is not None:\n"),
    ],
    "BaselineTests": [
        ("        X[:, j] = 0.0\n", "        X[:, j] = 1e-3\n"),
        ('            F[:, flags.index(f"miss_{m}")] = 0.0\n', '            F[:, flags.index(f"miss_{m}")] = F[:, flags.index(f"miss_{m}")]\n'),
    ],
    "AggregationTests": [
        ('    month_sum = np.bincount(index["pair_month_idx"], weights=index["pair_weight"] * pm, minlength=len(index["months"]))\n', '    month_sum = np.bincount(index["pair_month_idx"], weights=pm, minlength=len(index["months"]))\n'),
        ('    dp = {c: 1.0 / float(ipw["ipw_weight_by_company"][c]) for c in cos_sorted}\n', '    dp = {c: 1.0 for c in cos_sorted}\n'),
    ],
    "StatisticsTests": [
        ("        se = math.sqrt(n / (n - 1.0) * ss) / sw\n", "        se = math.sqrt(ss) / sw\n"),
        ("        if p <= Fraction(rank, m) * Fraction(level):\n", "        if float(p) <= rank * float(level) / m:\n"),
        ('    out.update({"delta": delta, "kish_n": kish, "df": kish - 1.0})\n', '    out.update({"delta": delta, "kish_n": kish, "df": float(n - 1)})\n'),
    ],
    "SensitivityTests": [
        ("    two_h = 2.0 * float(step)\n", "    two_h = float(step)\n"),
        ("    switch_row = (np.asarray(gate_plus, dtype=bool) != np.asarray(gate_minus, dtype=bool)) & obs\n", "    switch_row = np.asarray(gate_plus, dtype=bool) & obs\n"),
        ("    s = robust_gate_scale(raw_tr, np, b[\"ws\"].IQR_TO_NORMAL_SIGMA)\n", "    s = robust_gate_scale(raw_tr, np, 1.0)\n"),
    ],
    "PrivacyTests": [
        ("                if str(k) in FORBIDDEN_OUTPUT_KEYS:\n", "                if False:\n"),
        ('            if HOME_PATH_RE.search(node) or "/home/" in node:\n', "            if False:\n"),
    ],
    "WriteupParagraphTests": [
        ("    ) % (n_meas, TRAIN_CUTOFF, first, last, n_meas, n2, floor, pos2, n2, p2, n2, bh2, n2, f2, n2, pos1, p1, bh1, f1, n1, across, scope)\n", "    ) % (n_meas, TRAIN_CUTOFF, first, last, n_meas, n2, floor, p2, n2, pos2, n2, bh2, n2, f2, n2, pos1, p1, bh1, f1, n1, across, scope)\n"),
        # Added on 2026-12-21 by the main conversation (Claude Opus 5.5, effort max) with the totals and placebo counts of the paragraph: the two settings swapped.
        ('    ) % (totals[0]["delta"], totals[1]["delta"], totals[0]["p_one_sided"], totals[1]["p_one_sided"], len(PLACEBO_SHIFTS_MONTHS)', '    ) % (totals[1]["delta"], totals[0]["delta"], totals[1]["p_one_sided"], totals[0]["p_one_sided"], len(PLACEBO_SHIFTS_MONTHS)'),
        # The expected count under exchangeability replaced by a placebo count (the SIMULATED fixture gives both settings the same placebo count, so a swap of the two settings could not be detected there).
        ('placebo[0]["months_real_beats_all_7_shifts"], placebo[1]["months_real_beats_all_7_shifts"], expected)', 'placebo[0]["months_real_beats_all_7_shifts"], placebo[1]["months_real_beats_all_7_shifts"], placebo[0]["months_real_beats_all_7_shifts"])'),
        ("    return bool(paragraph) and paragraph in str(text)\n", "    return bool(paragraph)\n"),
    ],
    "PipelineRunTests": [
        ('            engine_diff = engine_real["heads"][head]["ipw_score_option3a"] - eng["heads"][head]["ipw_score_option3a"]\n', '            engine_diff = eng["heads"][head]["ipw_score_option3a"] - engine_real["heads"][head]["ipw_score_option3a"]\n'),
        ("    if not args.check and not args.overwrite:\n", "    if False:\n"),
    ],
    "ReproductionRefusalTests": [
        ("    if diffs:\n        raise ReproductionMismatchError(diffs[0][0])\n", "    if False:\n        raise ReproductionMismatchError(diffs[0][0])\n"),
        ("        raise ScientificStackMissingError(\"scientific_stack_missing numpy_or_scipy_cannot_be_imported\") from exc\n", "        return None, None\n"),
    ],
}


def run_class_against(module, cls):
    """Runs test class `cls` with `M = module` and returns whether every test passed."""
    sub = type(cls.__name__ + "WithPlantedDefect", (cls,), {"M": module})
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(sub)
    res = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    return res.wasSuccessful()


class PlantedDefectTests(unittest.TestCase):
    """Every planted defect must make its test class fail (each defect is planted alone in a temporary copy of the module)."""

    def check(self, class_name, i):
        old, new = PLANTED_DEFECTS[class_name][i]
        src = MODULE_PATH.read_text(encoding="utf-8")
        self.assertEqual(src.count(old), 1, "the text to replace must occur once: %r" % old[:80])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("planted_%s_%d.py" % (class_name, i))
            path.write_text(src.replace(old, new), encoding="utf-8")
            mod = load_module_from_path(path, "planted_%s_%d" % (class_name, i))
            ok = run_class_against(mod, globals()[class_name])
        self.assertFalse(ok, "planted defect %d of %s was not detected" % (i, class_name))

    def test_the_unmodified_module_passes_every_class(self):
        for name in PLANTED_DEFECTS:
            self.assertTrue(run_class_against(M_REAL, globals()[name]), name)


def _add_planted_tests():
    for name, defects in PLANTED_DEFECTS.items():
        for i in range(len(defects)):
            def t(self, _n=name, _i=i):
                self.check(_n, _i)
            t.__name__ = "test_planted_defect_%s_%d_is_detected" % (name, i)
            setattr(PlantedDefectTests, t.__name__, t)


_add_planted_tests()


if __name__ == "__main__":
    unittest.main()
