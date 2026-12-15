# Defect Audit, Root-Cause Traceability, and Verification Register (Stage 4 Pre-Day-2 Audit)

**Generated:** `2026-12-15` · **Pipeline Runtime:** Python `3.14.10 -I -B` (Linux `x86_64`) · **Master Seed:** `20261211` · **Active Gate 1 Config:** `gate1_parameters_v3.json` (`Option 3a`, `213` open training companies = `177` TW + `36` US; `0` `locked_test_company` rows read or aligned; `0` Alpha Vantage / `hf_data_library` requests used).

---

## 1. Executive Verification Summary

Before manually executing sealed **AV-4 Day 2** (`>= 2026-12-16 00:00:00 UTC`), a comprehensive deterministic audit checked **100% column bijection** from every canonical output schema (`258` distinct columns = `180` mapped measure columns + `78` canonical metadata/flag columns, `0` unmapped, `0` overlap) back through `19` active `terms_verified_ready` entries in [Source registry.tsv](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20pipeline/Source%20registry.tsv), [Data Sources.md](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20Sources.md), and raw files on disk, implemented in [source_mapping_and_sanity_audit.py](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20pipeline/core/source_mapping_and_sanity_audit.py).

After fixing all validated pipeline, macro, SEC/DEI, allocation, and audit-metric defects, syncing two free uncapped endpoints (`bls` API v1 direct `2017–2026` + expanded `oecd_sdmx` `DF_CLI` v4.1 + `7` polite `HEAD` probes = `9` total requests), and deterministically rebuilding all aligned tables (`align-entries --overwrite --overwrite-mode direct`, `0`-difference `replay-run`):

| Metric Category / Comparison Pair | `IMPROVED` | `EQUAL` | `DOCUMENTED_BUG_ARTIFACT_CORRECTION` | `REGRESSION` | `all_valid_metrics_better_or_equal` |
| :- | -: | -: | -: | -: | :-: |
| **`baseline_32226b4 -> current`** (`git archive 32226b4`, `5/5` SHA-256 matched) | `209` | `238` | `2` | `0` | **`True`** |
| **`2026-12-15_pre_sync_and_fix -> current`** (`109`-file pre-fix SHA-256 backup) | `71` | `377` | `2` | `0` | **`True`** |

All safety invariants pass with zero violations in both [pipeline_sanity_and_before_after_audit.json](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20pipeline/Replication%20snapshots/pipeline_sanity_and_before_after_audit.json) (`sha256: d9c79c65d2ca4498d481adc539bbf77e147d018bcf2f0014d470571d6390f9da`) and [align-entries_run_record.json](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20Downloads/Pipeline%20data/processed/run_records/align-entries_run_record.json):
- `locked_test_rows_total = 0` (`locked_test_companies_aligned = 0`)
- `lookahead_violations_total = 0` (strict Tier 2 causal Option-B `period_end[:7] <= buy_month`)
- `tier1_mask_violations_total = 0` (`28` masked rows at `2018-12`, `37` masked rows at `2022-12`)
- `macro_schema_mismatch_count = 0` (`tw_mi_taiex_header_mismatches = 0`, `twt49u_json_parse_errors = 0`)

---

## 2. Master Defect Traceability Matrix

| Code & Short Title | Severity | Origin Layer & Commit / Reference | Exact Code / Doc Location | Root Cause | Fix Applied & Verification Proof |
| :- | :-: | :- | :- | :- | :- |
| **`CODE-ALIGN-DEI-SHADOW`**<br>*SEC DEI cover-page rows shadowing quarterly & annual financial statements + SEC flow/TTM/currency hardening* | **CRITICAL** | Code bug (`a5f1f9e` -> `098ce9c` -> `c21f2dc`) | `stages/stage1.py#L112-L119`; `stages/stage3_align.py#L1431-L1915`, `#L2940-L3030` | `dei:EntityCommonStockSharesOutstanding` (`1,497` shares-only rows) and `dei:EntityPublicFloat` (`391` PF-only rows) bucketed into the same fundamental rows picked by `_select_latest_fundamental` / `_select_latest_annual_fundamental`, blanking ratios in non-statement filing months (10/12 months/year on 10-K). | Split independent causal selectors: `_select_latest_statement_fundamental` (`L2980`), `_select_latest_annual_fundamental` (`L2991`), `_select_latest_shares_fundamental` (`L3000`), `_select_latest_public_float_fundamental` (`L3021`), `_select_latest_expected_vol_fundamental` (`L3030`). Added FY-span/quarter-span/currency/TTM guards (`sec_annual_non_fy_flow_rejected=5,467`, `sec_annual_short_wavg_shares_rejected=110`, `sec_quarterly_invalid_span_rejected=172`, `sec_flow_missing_start_rejected=46`, `sec_currency_mismatch_blocked=2`, `sec_ttm_computed_rows=1,250`, `gp_key` `L1870`). US `Q3` `h=1` calendar spreads dropped from `43.70–74.35 pp` to **`0.45–2.36 pp`**. |
| **`CODE-ALLOC-SEC-SCHEMA-DRIFT`**<br>*Allocation checked raw XBRL tags absent from `aligned_tier2_train.tsv`* | **HIGH** | Code bug (`12c5ce3`) | `core/precollection_and_ablation_diagnostics.py#L1004-L1026`, `#L1414-L1424` | `US8_SEC_FAMILIES` listed `7` raw names absent from aligned Tier 2 and checked permissive whole-window OR existence. | Replaced with canonical `US8_SEC_ALIGNED_FAMILIES` (`L1004`), enforced compile-time subset check against `ALIGNED_TIER2_COLUMNS` (`L1022`), and scored causal per-quadrant `count_us8_sec_aligned_families_in_window` (`L1422`). Reconciled `ALT_U_S14` to `full_4q_8sec=12` (`Q1_18=16, Q1_22=16, Q3_18=14, Q3_22=13`); US `h=1` median aligned completeness `50.96% / 61.63% / 98.75% / 98.28%`. |
| **`CODE-ALLOC-QUOTA-SPLIT-OPTIMISM`**<br>*Hardcoded `18`-co yield projection & uncalibrated XBRL split hints ignoring `used + 2 <= 24`* | **HIGH** | Code + chat amplifier (`5cd57a8` -> `12c5ce3`; `MSG-9F4A`) | `core/precollection_and_ablation_diagnostics.py#L403-L454`, `#L1444-L1504`, `#L1628-L1648` | Projected full-queue `18`-company metrics while uncalibrated XBRL `StockSplit` hints had only `7/16 = 43.75%` recall (`fn=9`, `fp=5`, precision `58.33%`; empirical split rate `16/36 = 44.44%`, 95% Wilson CI `[0.2954, 0.6042]`). | Added exact DP stopping distribution `compute_adaptive_quota_stopping_distribution` (`L403`). Reports `expected_k_under_24_cap=16.0808`, `prob_all_queued_fit=0.157936`, `expected_avg4Q_h1=66.4929` (vs `68.6708` conditional) for `n=18`, and `expected_k=16.1361`, `max_k_zero_splits=23` (`prob_all_queued_fit=0.0`) for `n=24`. |
| **`PLAN+CODE-ALLOC-KISH-UNCOVERED-BLIND`**<br>*Covered-only Kish `n_eff` blind to `56.71%` uncovered feasible pool* | **HIGH** | Plan rule + code (`3d476af` -> `f14dbb2` -> `12c5ce3`) | `Data collection plan v4 §3.4`; `core/precollection_and_ablation_diagnostics.py#L365-L400`, `#L1830-L1867` | `_compute_kish_from_stratum_counts` skipped zero-observation strata (`5,271 / 9,294 = 56.71%` train pool), and `core6_keys` (`44` non-dominated) excluded `q1_pool` and `q3_pool`. | Added pool-aware `frame_effective_n = covered_pool_share * n_eff` (`23.6386` open `Q1` train `3a`, `23.6777` frame, `24.3584` `3b`; `ALT_U_S14 avg4Q_frame_eff_n=32.9790`) plus `core8_pool_aware_pareto_objectives_all_maximized` (`3,013/10,626` non-dominated). |
| **`PLAN+CODE-ALLOC-UNIFORM-SH-PROXY`**<br>*Uniform `S_h = 1` proxy ignoring `4.8205x` empirical outcome dispersion* | **MED-HIGH** | Plan §5.3 gap when `n_h <= 1` (`3d476af` -> `12c5ce3`) | `Data collection plan v4 §5.3`; `core/precollection_and_ablation_diagnostics.py#L455-L565` | Plan §5.3 $n_h \propto N_h^\alpha S_h / \sqrt{c_h}$ substituted uniform `S_h = 1` when non-S00 US strata had `n <= 1`. | Added `compute_plan53_empirical_bayes_sh_allocation` (`shrinkage_kappa=5.0`, `grand_median_s_raw=0.067855`): empirical `max/min` dispersion ratio across `7` multi-obs strata is **`4.8205x`**, shifting shares by up to `0.040788` (`alpha=1`) / `0.027726` (`alpha=0.5`, `us_target_share_eb_sh=0.823432` vs `0.808846` uniform). |
| **`CODE-MACRO-IMF-EURO-CODE-MISMATCH`**<br>*`EUR` mapped to `XEM` instead of IMF DataMapper `"EURO"`* | **HIGH** | Code mapping bug (`a5f1f9e` -> `098ce9c`) | `core/deflation_stability.py#L16`; `stages/stage3_align.py#L2263`; `stages/stage0.py#L904` | IMF DataMapper JSON uses key `"EURO"` (not `"XEM"`) for the Euro area, yielding `0` populated XM IMF indicators on Eurozone issuers. | Fixed `CURRENCY_AREA_MAP["EUR"] = ("XM", "EURO")` and added `Stage 0` gate `currency_area_map_imf_euro_ok`. Populated XM IMF indicators rose **`0 -> 9`** (`359–431` mo each), lifting `imf_cpi_annual_pct` Q1–Q4 to **`100.0%`**, Q1 `gov_debt_gdp`/`housing_trade_money_fx`/`inflation` **`168 -> 170` cos** (`n_eff` `50.1633 -> 54.6489`), and G1-21 to **`17` currencies** (`min=0.3773%`, `median=0.6649%`, `max=2.1455%`). |
| **`CODE-MACRO-DBNOMICS-BLS-STALE-202501`**<br>*DBnomics BLS mirror stale at `2025-01` vs `2026-11`* | **HIGH** | Upstream mirror staleness + missing direct fallback (`a5f1f9e` -> `c21f2dc`) | `core/stage4_parsers.py#L1000`; `stages/stage3_align.py#L2423-L2469`; `core/deflation_stability.py#L517` | `dbnomics_bls_*` stopped at `2025-01`, cutting `Q4 h=1` US labor/core-CPI coverage to **`8.32%`** (`2017–2025-01` overlap only). | Added `load_bls_direct_v1_json` + `--sync-free-remote` fetching BLS API v1 POST (`2017–2026-11`, `bls_direct_2017_2026.json`) with automated 96-month 2017–2024 parity bounds (`LNS14000000 0.10 pp`, `CUUR0000SA0 0.000%`, `CUSR0000SA0 0.0763%`, `CUSR0000SA0L1E 0.0321%`, `CES0000000001 0.3838%`). Months lifted to **`946 / 971 / 825`**; Q4 `h=1` jumped `8.32% ->` **`15.36% / 15.71% / 15.00%`**. |
| **`CODE-MACRO-GPR-HARDCODED-6-COUNTRIES`**<br>*Hardcoded 6-country GPR whitelist skipped `CA`, `HK`, `IL` (`GPRC_*`)* | **MEDIUM** | Code hardcoding (`c21f2dc`) | `core/stage4_parsers.py#L679`; `stages/stage3_align.py#L2533` | `load_gpr_monthly` extracted only `USA, TWN, JPN, CHN, KOR, GBR` despite `data_gpr_export.xls` containing `GPRC_CAN`, `GPRC_HKG`, `GPRC_ISR`, etc. | Dynamically extract every `GPRC_*` column and map `f"GPRC_{iso3}"` from `iso2_to_meta`. Non-null `gpr_home_country_index` expanded **`6 -> 18` economies × `503` mo**, lifting Q1 `uncertainty_epu_gpr_stage4` `167 -> 168` (`n_eff` `48.5509 -> 50.1633`) and Q4 `gpr_home_country_index` `97.88% -> 99.36%`. |
| **`CODE-MACRO-US3M-BASIS-SPLICE`**<br>*Pre-1981-09 discount-basis `RIFSGFSM03_N.M` spliced onto 3M CMT `RIFLGFCM03_N.M`* | **MEDIUM** | Code splice (`a5f1f9e` -> `c21f2dc`) | `stages/stage3_align.py#L2385-L2391`; `stages/stage2.py#L397` | Mixed `1934–1981` 3M secondary-market discount rate (`RIFSGFSM03_N.M`) with `1981-09–2026-11` 3M CMT (`RIFLGFCM03_N.M`), conflating discount vs bond-equivalent CMT bases pre-1981-09 (`971 -> 543` panel rows). | Standardized strictly on `RIFLGFCM03_N.M` (`543` panel rows, `1981-09..2026-11`), preserving **100%** of `Q1–Q4` `1999–2026` rows (`us_yield_curve_10y_3m` Q1–Q4 shares unchanged). Documented explicitly as the sole guarded `DOCUMENTED_BUG_ARTIFACT_CORRECTION=2` (`>= 543`). |
| **`CODE-MACRO-UNAUDITED-PARSERS-AND-OECD-SCOPE`**<br>*Silent macro parsers without schema audit + 6-economy OECD `DF_CLI` URL* | **MEDIUM** | Code omission (`098ce9c` -> `c21f2dc`) | `core/stage4_parsers.py#L335-L1000`; `core/deflation_stability.py#L40-L185`; `stages/stage3_align.py#L2019-L2248`; `stages/stage4_scale_up.py#L221` | Macro loaders silently skipped/returned dicts without schema tracking, and `oecd_stes_cli_fixed` requested only 6 countries (`4` in `iso_map`). | Added `return_audit=True` across all Stage 2–4 macro loaders (`macro_schema_mismatch_count=0`); expanded `iso_map` to 22 codes (`EA19` preferred over `EA20`) and OECD URL to 15 covered economies -> **`11` panel economies (`6,954` rows vs `2,949`)**, lifting `oecd_ecb_stress_stage4` Q1 `28 -> 29` (`n_eff` `27.40 -> 28.33`). |
| **`CODE-AUDIT-NON-TIER2-COL` & `CODE-AUDIT-MACRO-COUNT-MASK`**<br>*Audit script checked non-Tier-2 `us_3m_tbill_yield` & omitted 3 macro series from comparison* | **HIGH (caught in self-review)** | New audit script bug (`source_mapping_and_sanity_audit.py`) | `core/source_mapping_and_sanity_audit.py#L897-L934`, `#L1405-L1411`, `#L1687-L1699` | `tracked_measures` included `us_3m_tbill_yield` (`8` bogus `0.0 -> 0.0` `EQUAL` rows), while `compare_data_quality_metrics` skipped `oecd_cli_index`, `us_3m_tbill_yield`, `us_yield_curve_10y_3m`. | Removed `us_3m_tbill_yield` + added `_non_t2` runtime bijection guard vs `ALIGNED_TIER2_COLUMNS`; expanded comparison to all `6` `macro_non_null_months` keys with conditional `before > 543 and after >= 543` attribution (`regressions=0`, `doc_artifact=2`). |
| **`DEF-19..24`**<br>*Stage 4b Fed `-9999`, TWSE `-8000.0`, SEC `50x` share jumps, TWSE `274/274`, error-record isolation, order guard* | **HIGH (resolved in `42ac893`)** | Verified intact in current rebuild | `core/stage4_parsers.py#L335`; `stages/stage3_align.py#L1256`; `stages/stage4_scale_up.py` | Pre-`42ac893` vendor sentinels, share-unit typos, missing GFC/2025-01 TWSE files, and unisolated refusal tests. | Re-verified in live `align-entries` (`0` `-9999` macro, `378` TWSE `-8000.0` nulled / `0` negative turnover left, `28` `DEF-21` SEC share anomalies flagged / `0` unflagged `>= 50x` jumps, `274/274` `MI_INDEX`, `255/255` `BWIBBU_d`, `0` live `*_error_run_record.json`). |
| **`EXT+AMP-SAMPLE-CAP-FLOOR-GAP`**<br>*Residual Plan §3.4 / §7.3 balance & sample-size floors* | **MEDIUM (structural)** | External AV `<= 24`/day cap (`G1-08` + `42ac893`), partially amplified pre-fix | Open `Q1` `S00=27<30`, `TW=81.55%>75%`, `8/23` families `<30`, `6/6` unweighted & `5/6` IPW `\|SMD\| > 0.1` | Free TWSE (`177` TW cos) vs capped AV (`36` US cos); DEI shadowing had artificially suppressed SEC families below `30`. | Separating DEI cover-page rows restored US `Q3` SEC coverage (`>= 92%`–`99.7%`); residual `Q1` SEC floor gaps (`profitability=26`, `debt_leverage=27`, `investment=25`, `sec_profitability_growth_stage4=22`) reflect pre-2009 SEC XBRL history limits & AV cap (`ALT_U_S14` `S00` stops after `27` open `Q1` cos without paid/extra AV quota). |
| **`EXT-XBRL-NONVC-SCALE-NOISE`**<br>*Raw EDGAR XBRL share-unit jumps outside `S00`* | **LOW-MED (external)** | Raw `companyfacts.zip` issuer tagging | `stages/stage3_align.py#L1256` | Non-`S00` US issuers carry higher raw share-scaling XBRL errors (`28` flagged anomalies after AV-4 Day 1 vs `18` prior `S00`-skewed). | Causal `resolve_sec_shares_scale_anomalies` caught **100%** of `>= 50x` jumps (`0` unflagged). |

---

## 3. Verified Before-vs-After 3-Way Quantitative Comparison

All figures below are read directly from [pipeline_sanity_and_before_after_audit.json](file:///home/joachim/Documents/GitHub/Code-in-Place-2026---Probability-for-AI/Final%20Project/AI-designed%20Investment%20Models/Data%20pipeline/Replication%20snapshots/pipeline_sanity_and_before_after_audit.json):

### 3.1 Safety, Schema, Macro Freshness & Cross-Economy Expansion

| Metric | `baseline_32226b4` | `2026-12-15_pre_sync_and_fix` | `current` (`2026-12-15` fixed) | Status vs `32226b4` |
| :- | -: | -: | -: | :- |
| **Aligned canonical columns mapped / unmapped** | N/A (pre-contract) | N/A (pre-contract) | **`180 / 0`** (`+78` meta) | **Contract Enforced** |
| **`locked_test_rows_total` / `lookahead_violations_total` / `tier1_mask_violations_total`** | `0 / 0 / 0` | `0 / 0 / 0` | **`0 / 0 / 0`** | `EQUAL` (`0`) |
| **`tier1_cutoff_masked_rows_2018` / `_2022`** | `3 / 2` *(under-masked)* | `28 / 37` | **`28 / 37`** | Complete Masking |
| **`macro_schema_mismatch_count`** | `null` | `0` | **`0`** | Verified Zero |
| **`xm_imf_populated_indicators`** | `0` | `0` | **`9`** (`359–431` mo each) | **`IMPROVED`** |
| **`oecd_cli_economies_with_data_count` (`panel rows`)** | `4` (`2,949`) | `4` (`2,949`) | **`11` (`6,954`)** *(+`DE` in CSV)* | **`IMPROVED`** |
| **`gpr_home_country_non_null_months_by_iso2` (economies × mo)** | `6 × 503` | `6 × 503` | **`18 × 503`** *(incl. `CA, HK, IL`)* | **`IMPROVED`** |
| **`us_unemp_rate` non-null months (latest)** | `925` (`2025-01`) | `925` (`2025-01`) | **`946` (`2026-11`)** | **`IMPROVED`** |
| **`us_payrolls_12m_pct` non-null months (latest)** | `949` (`2025-01`) | `949` (`2025-01`) | **`971` (`2026-11`)** | **`IMPROVED`** |
| **`us_core_cpi_12m_pct` non-null months (latest)** | `805` (`2025-01`) | `805` (`2025-01`) | **`825` (`2026-11`)** | **`IMPROVED`** |
| **`us_3m_tbill_yield` / `us_yield_curve_10y_3m` non-null months** | `971 / 884` *(mixed basis)* | `971 / 884` *(mixed basis)* | **`543 / 543`** *(pure CMT `1981-09..2026-11`)* | **`DOC_ARTIFACT`** (`2`) |

### 3.2 US `Q3` (`2019–2026`) `h=1` Calendar-Month Shadowing Collapse & Quadrant Coverage

| Measure (`share_h1` / `spread_pp`) | `baseline_32226b4` | `current` (`2026-12-15` fixed) | Quadrant `Q1 / Q2 / Q3 / Q4` `share_h1`: `32226b4` -> `current` |
| :- | -: | -: | :- |
| **`roa`** *(min%–max%, spread pp)* | `15.04%–89.39%` (`74.35 pp`) | **`99.55%–100.00%` (`0.45 pp`)** | `0.0367/0.0794/0.0832/0.0867` -> **`0.1131/0.2027/0.1895/0.1772`** |
| **`book_to_market`** *(spread pp)* | `13.72%–85.86%` (`72.14 pp`) | **`95.58%–96.92%` (`1.34 pp`)** | `0.7612/0.8679/0.8852/0.9016` -> **`0.8372/0.9880/0.9899/0.9916`** |
| **`earnings_yield`** *(spread pp)* | `22.67%–81.82%` (`59.15 pp`) | **`97.79%–98.68%` (`0.89 pp`)** | `0.7072/0.7640/0.7656/0.7672` -> **`0.7449/0.8849/0.8852/0.8855`** |
| **`fcf_yield`** *(spread pp)* | `9.33%–53.03%` (`43.70 pp`) | **`64.16%–66.52%` (`2.36 pp`)** | `0.0245/0.0378/0.0365/0.0353` -> **`0.0788/0.1393/0.1247/0.1110`** |
| **`buyback_yield`** *(spread pp)* | `0.89%–53.54%` (`52.65 pp`) | **`63.13%–64.60%` (`1.47 pp`)** | `0.0183/0.0204/0.0205/0.0206` -> **`0.0745/0.1259/0.1210/0.1163`** |
| **`real_2025_usd_public_float`** *(spread pp)* | `5.31%–68.00%` (`62.69 pp`) | **`86.61%–88.94%` (`2.33 pp`)** | `0.0357/0.0775/0.0644/0.0520` -> **`0.1004/0.1864/0.1673/0.1493`** |
| **`imf_cpi_annual_pct`** *(all cos `Q1..Q4`)* | `0.9887/0.9929/0.9932/0.9936` | **`1.0000/1.0000/1.0000/1.0000`** | `gov_debt_gdp`, `housing_trade_money_fx`, `inflation` Q1 `n_eff` `50.1633 -> 54.6489` |
| **`us_unemp_rate` / `us_payrolls` / `us_core_cpi` `Q4`** | `0.0832 / 0.0832 / 0.0832` | **`0.1536 / 0.1571 / 0.1500`** | Restored `2025-02..2026-11` BLS coverage in `Q3` (`0.1695/0.1713/0.1676`) & `Q4` |
| **`oecd_cli_index`** *(Q1..Q4)* | `0.2112/0.1864/0.1713/0.1571` | **`0.2133/0.1935/0.1781/0.1635`** | `oecd_ecb_stress_stage4` Q1 `28 -> 29` cos (`n_eff 27.3993 -> 28.3334`) |
| **`gpr_home_country_index`** *(Q1..Q4)* | `0.9866/0.9837/0.9812/0.9788` | **`0.9887/0.9929/0.9932/0.9936`** | `uncertainty_epu_gpr_stage4` Q1 `167 -> 168` cos (`n_eff 48.5509 -> 50.1633`) |

---

## 4. Exact Offline & Free-Sync Replication Commands (Python `3.14.X -I -B`)

Run from the repository root after activating the project Python `3.14.X` virtual environment (`source ~/Downloads/python_venv/.venv-3.14/bin/activate`):

```bash
source ~/Downloads/python_venv/.venv-3.14/bin/activate

# 1. Contract audit + full 3-way comparison against reconstructed 32226b4 & pre-sync backup (0 network calls)
python -I -B "Final Project/AI-designed Investment Models/Data pipeline/core/source_mapping_and_sanity_audit.py" \
  --audit-all --compare-backups baseline_32226b4 2026-12-15_pre_sync_and_fix \
  --write-report "Final Project/AI-designed Investment Models/Data pipeline/Replication snapshots/pipeline_sanity_and_before_after_audit.json"

# 2. Optional live free-source refresh (0 AV, 0 hf_data_library; BLS v1 POST + OECD DF_CLI GET + 7 HEAD checks)
python -I -B "Final Project/AI-designed Investment Models/Data pipeline/core/source_mapping_and_sanity_audit.py" --sync-free-remote --dry-run

# 3. Full unit & SIMULATED calibration test suite (96 tests)
python -I -B -m unittest discover -s "Final Project/AI-designed Investment Models/Data pipeline/tests" -t "Final Project/AI-designed Investment Models/Data pipeline" -p "test_*.py" -v

# 4. Stage 0–4 safety gates (26 checks) + exact catalog bijection + zero-diff replay-run
python -I -B "Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py" --segments verify-pipeline,build-catalog --check
python -I -B "Final Project/AI-designed Investment Models/Data pipeline/run_data_pipeline.py" --segments replay-run --run-record "Final Project/AI-designed Investment Models/Data Downloads/Pipeline data/processed/run_records/align-entries_run_record.json"
python -I -B "Final Project/AI-designed Investment Models/Data pipeline/verify_reproducible_claims.py" --verify-snapshot
```

---

## 5. Independent Layers 0–4 Verification Archive & Redundant-Data Cleanup (`2026-12-15`)

### 5.1 Git Archival of Standalone Independent Verification Suite (`9ac42aa`)
To preserve all independent verification artifacts generated after `ed76a6f` without consuming permanent working-tree disk space, all `20` sanitized verification scripts, extracted inline terminal verification checks, Layer 4 blind adversarial audit output, JSON summaries, and earlier 2026-12-14/15 pre-commit audit scripts/baselines (`1,273,844` bytes total, `0` local home-directory paths, `0` `entity_id`/`sec_cik`/price/key leaks) were committed to local Git history at commit **`9ac42aa`** (`9ac42aa8a4c8aedbe62a291ac3e7bea16a99b18d`) under `Final Project/AI-designed Investment Models/Independent Verification Archive (2026-12-15)/`, then removed from the working tree in the cleanup commit. Any archived file can be inspected or restored via:
```bash
git show 9ac42aa:"Final Project/AI-designed Investment Models/Independent Verification Archive (2026-12-15)/README.md"
```

### 5.2 Summary of Corroborated Findings from Independent Layers 2 & 4 (`11` Items Pending Before AV-4 Day 2)
While Layers 0, 1 (`15,930/15,930` SEC raw XBRL fact traces, `10,894` Tier 1 + `38,221` Tier 2 targets, DP/Kish/EB parity), and 3 (`100%` live SEC EDGAR, BLS v1, IMF `EURO`, OECD CLI, and Fed H.15 spot-checks) confirmed faithful execution of `ed76a6f`, Layers 2 (streaming cell diff) and 4 (blind adversarial audit) uncovered **`11` corroborated specification/implementation defects** (`0` AV calls required to fix; currently awaiting student Priority 1/2 fix selection before executing AV-4 Day 2):
- **Priority 1 (High-Severity Causal, Scale, & Macro/Deflation Integrity — `#1`–`#6`):**
  1. `stages/stage3_align.py` (`_select_latest_shares_fundamental`, `_causal_split_adjusted_shares_at_month`): unconditional non-PIT share fallback + un-adjustment omission for post-split `filed_date > month_cap` (plus `prev_cands`/`p_mult`/`<15%` split bugs), distorting `24` Tier-2 `h=1` months (`2` US cos) and `37`–`86` Tier-1 months (`2x–10x`).
  2. `stages/stage3_align.py` (`filed_date = min(valid_filed_dates)`): `44` rows in `sec_fundamentals_train.tsv` stamp `shares_outstanding` 1–3 years earlier than its actual first filing date, bypassing Option B's PIT guard.
  3. `stages/stage3_align.py` (`resolve_sec_shares_scale_anomalies` `50.0x` threshold): misses a `9.52x` zero-split transient XBRL unit drop-and-rebound (`2020-05..2020-06`), inflating `book_to_market`/`earnings_yield` `~10.8x`.
  4. `stages/stage3_align.py` (`_select_macro_row_option_b`): checks only `q_end_ym` (`2026-09`) without falling back to the prior populated quarter (`2026-06`), blanking `bis_credit_*`, `bis_spp_yoy_pct`, and `us_fed_dsr_pct` across `2026-09..11` (`510` `h=1` rows).
  5. `stages/stage3_align.py` + `core/deflation_stability.py`: validated `bls_direct_2017_2026.json` US CPI is not spliced onto US deflation (`2025-10`, `2026-11`), and H2 (`Jul–Dec`) annual-to-monthly interpolation uses `Y+1` / `2027` IMF WEO forecasts.
  6. `stages/stage3_align.py` (US CP spreads): subtracts investment-basis 3M CMT (`RIFLGFCM03_N.M`) from discount-basis CP (`RIFSPPNAAD90_N.M` / `RIFSPPFAAD90_N.M`), inflating negative spreads across `40–45` months (`us_cp_3m_nonfin_spread`, `us_cp_3m_fin_spread`, `home_credit_spread`).
- **Priority 2 (Medium-Severity Consistency & Allocation Diagnostics — `#7`–`#11`):**
  7. Pre-`1981-09` Fed Funds splice in `home_short_rate` / `home_yield_curve`.
  8. `real_2025_usd_public_float` deflated at `month` instead of `period_end_month` (`110` Tier-1 rows lag `> 12m`, up to `7.87%–12.09%` error).
  9. Tier 1 `fund_tier1_masked_2018` flags `28/28` `"period_ends_after_cutoff"` rows without blanking the underlying feature values (`fund_form` track mismatch).
  10. SEC parser edge cases (`_stmt_or_ann_flow_ratio` 3m/12m mixing, FPI `USD`/local unit mixing, `ytd_order` overwriting `3m` in `114` rows, `10-KT` forced into `300–400`d).
  11. `core/precollection_and_ablation_diagnostics.py`: `68` `count_us8_sec_aligned_families_in_window` mismatches vs `aligned_tier2_train.tsv` and Plan §5.3 EB $S_h$ formula divergences ($c_h=1$ vs $2$, outcome dispersion vs excess gain, omitted $n_h \ge 30$).

### 5.3 Verified Redundant-Data Cleanup & Byte-Exact Rebuild Invariance
Per student authorization (`2026-12-15`), all verified redundant data (`541,849,243` bytes / `516.75 MiB` total) was removed while strictly preserving Tier 1 `PROTECTED_SCARCE_QUOTA_AND_UNIQUE_RAW/` (`86/86` files SHA-256 intact, `6,548,411` bytes):
- **Tier 2 expendable backups deleted:** `Data Downloads/Pipeline data/processed/backups/EXPENDABLE_REDUNDANT_DERIVED/` (`513,642,247` bytes / `489.85 MiB`; documented in `BACKUP_POLICY.md`).
- **`9` redundant / failed-error raw files deleted (`25,299,247` bytes / `24.13 MiB`, logged as `deleted_redundant_raw` rows in `Download index.tsv`):** `stage4_macro/fed_feds200628_nominal_yc.csv`, `stage4_macro/fed_ddp_CP.zip`, `stage4_macro/fed_ddp_H10.zip`, `stage4_macro/cbc_EG31M01en.json`, `stage4_macro/cbc_BP01M01en.json`, `stage2_measures/fed_g17_ip.csv` (`0` B), `stage2_measures/oecd_cli.csv` (`49` B HTTP `403`), `stage2_measures/oecd_kei_rates_ip.csv` (`49` B HTTP `403`), and `stage3_prices/twse_twt49u/twt49u_2003.json` (`67` B legacy error).
- **Working-tree verification archive & conversation scratch cleared:** `Independent Verification Archive (2026-12-15)/` (`1,273,844` bytes, preserved in commit `9ac42aa`) and `65` scratch files (`1,633,905` bytes).
- **Byte-Exact Rebuild Proof:** Re-running `align-entries` (`gate1_parameters_v3.json`) reduced `input_manifest_file_count` from `3,199` to `3,190` while reproducing **5/5 canonical tables bit-for-bit identically** (`entries_monthly.tsv` `4cf1e940...`, `macro_monthly_panel.tsv` `2fa6b6e2...`, `sec_fundamentals_train.tsv` `517fb249...`, `aligned_tier1_train.tsv` `fe37d4b5...`, and `aligned_tier2_train.tsv` `4259068a...`).
