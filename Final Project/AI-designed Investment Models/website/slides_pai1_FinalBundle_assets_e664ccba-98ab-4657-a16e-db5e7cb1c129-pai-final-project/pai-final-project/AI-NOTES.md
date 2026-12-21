# AI notes

Honest attribution log separating what the student (Joachim R.) originated, decided, and reviewed from what AI models proposed, decided, implemented, audited, and computed after being prompted by the student.

## AI Tools Used

- **Anthropic Fable 5.2** (Claude Desktop, moderate usage): data-pipeline continuation, locked-test evaluation code, and Stage 6 scoring/reporting scripts.
- **Google Gemini 4 Neon, Hydrogen, and Helium** (Google Antigravity, heavy usage in place of the course Coding Agent): terms inspection, data collection, gap audits, preprocessing presentation, modeling/fitting/CV/calibration, SHA-256 freezing, statistical diagnostics, exact Markov/bootstrap hypothesis testing, write-up drafting/auditing, and building this React website.

## What the Student (Joachim R.) Did or Decided

- Originated the research question: whether publicly available economic and business measures predict monthly highest and lowest stock prices.
- Set the pre-test guess: months in which combinations of two or more selected measures fail to predict price changes make up 10% or less of months.
- Narrowed the horizon scope before final screening and testing strictly to same-month explanation and next-month prediction across December 2018 (pre-COVID) and December 2022 (pre-AI-era) cutoffs.
- Set the permitted data-source policy and the anti-jurisdiction-leakage rule banning exchange or country indicator flags.
- Designed the 2-layer 128-neuron tanh neural network with 2 output neurons, chose the normal-distribution assumption for stable-period input measures despite AI warnings that normality failed empirically, and designed the non-binomial abnormal-value gate (two trainable parameters initialized at 80% plus learned multipliers above 1).
- Selected the 8 pooled fixed measures and 6 additional U.S. measures used in the fixed-measure neural network variants.
- Approved data locks and the sequential unlocking order for December 2018 and December 2022 evaluations on December 20, 2026.
- Prompted the AI for scale-free price targets, a scoreable probability scoring metric, counterfactual baseline descriptions, analytical derivative diagnostics, relative-likelihood comparisons of `H0: p_fail <= 10%` vs. `H1: p_fail > 10%`, and this React website built from `Write-up Text.md`.
- Read reports, tables, and numerical outputs produced by the AI models; did **not** read the underlying raw source code run during data collection or model fitting.

## What the AI Models Proposed, Decided, Built, or Computed

- Inspected provider terms of use, wrote and ran automated data collection, privacy/path guards, synthetic-fixture unit tests, gap and readiness audits, and preprocessing diagnostics.
- Proposed the scale-free target pair `(m, w)` (`m = 0.5 ln(HL/A^2)`, `w = ln(H/L)`) after the student asked for scale-proportional targets.
- **Decided on the log₁₀ likelihood scoring metric** (Student-t distribution for `m` plus hurdle log-normal distribution for `w`, evaluated under Setting 1 and Setting 2) after the student prompted for a scoreable method.
- Implemented preprocessing (within-economy overlap standardization, missingness flags without imputation, bounded softsign scaling, inverse-probability weighting), L-BFGS-B parameter fitting, inner purged time-block cross-validation for discrete gate cutoffs and L2 penalties, and out-of-fold spread calibration.
- Built and trained the comparison AI models (feature-selected neural, gated-linear, exponentially weighted ridge, and recurrent GRU models) and isolated December 2022 re-fit variants.
- Proposed the Kish effective company count (`24.86` primary locked test, `"not established for the frame"`), froze 20 models and 50 pipeline files with SHA-256 hashes, executed the sequential test-set openings, and generated all saved Stage 6 JSON snapshots and PNG figures.
- Computed analytical partial derivatives (verified to `< 1e-6` against finite differences), baseline counterfactuals (`all-at-baseline`, `one-at-baseline`), autocorrelation-adjusted exact binomial tests, exact stationary 2-state Markov chain Bayes factors / Week 3 profile likelihood ratios, 10,000-draw circular block bootstraps, and the 52 cross-model post-cutoff checks.
- Built this React website (`app/App.tsx`, `app/App.css`, `app/mathUtils.ts`, `app/MathDisplay.tsx`, `app/projectData.json`), staged `fig1_gain_over_reference.png` and `fig2_monthly_gain.png`, removed the example `flips.json`, and updated `SOURCES.md` and `AI-NOTES.md` using verified disk facts (correcting inherited stale text from `Write-up Text.md`: `18 of 22` unsampled U.S. strata, `0.0433` Setting 2 debt derivative mean, `18` verified APA references, and removing unused provider notices).
- Verified the website against `node tools/check.mjs`, a Vite production build, and live browser inspection.
