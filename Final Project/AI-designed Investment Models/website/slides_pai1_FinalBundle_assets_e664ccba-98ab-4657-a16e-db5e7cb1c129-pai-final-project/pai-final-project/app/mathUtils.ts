export interface MarkovTransitions {
  x1: number;
  n00: number;
  n01: number;
  n10: number;
  n11: number;
}

export interface ProfileCurvePoint {
  p: number;
  pLabel: string;
  log10Lik: number;
  bestRho: number;
  region: 'H0' | 'H1';
}

const LOG_ZERO_FLOOR = -1e12;
const RHO_GRID_STEPS = 49; // rho in [0, 0.96] step 0.02
const P_GRID_STEPS = 49; // p in [0.02, 0.98] step 0.02

/** Exact stationary 2-state Markov chain log10 likelihood for a binary sequence. Pure function. */
export function markovLog10Likelihood(p: number, rho: number, t: MarkovTransitions): number {
  if (p < 0 || p > 1 || rho < 0 || rho > 1) {
    return LOG_ZERO_FLOOR;
  }
  const p11 = rho + (1 - rho) * p;
  const p10 = (1 - rho) * (1 - p);
  const p01 = (1 - rho) * p;
  const p00 = rho + (1 - rho) * (1 - p);
  const terms: Array<[number, number]> = [
    [1, t.x1 === 1 ? p : 1 - p],
    [t.n11, p11],
    [t.n10, p10],
    [t.n01, p01],
    [t.n00, p00],
  ];
  let ll = 0;
  for (const [count, prob] of terms) {
    if (count === 0) continue;
    if (prob <= 0) return LOG_ZERO_FLOOR;
    ll += count * Math.log(prob);
  }
  return ll / Math.LN10;
}

/** Profile log10 likelihood max_{rho in [0, 0.96]} log10 L(p, rho) at a fixed p. Pure function. */
export function markovProfileAtP(p: number, t: MarkovTransitions): { log10Lik: number; bestRho: number } {
  let bestLik = LOG_ZERO_FLOOR;
  let bestRho = 0;
  for (let i = 0; i < RHO_GRID_STEPS; i += 1) {
    const rho = i * 0.02;
    const val = markovLog10Likelihood(p, rho, t);
    if (val > bestLik) {
      bestLik = val;
      bestRho = rho;
    }
  }
  return { log10Lik: bestLik, bestRho };
}

/** Generates a fixed bounded grid of profile log10 likelihood values over p in [0.02, 0.98]. Pure function. */
export function buildMarkovProfileCurve(t: MarkovTransitions, p0 = 0.1): ProfileCurvePoint[] {
  const points: ProfileCurvePoint[] = [];
  for (let i = 0; i < P_GRID_STEPS; i += 1) {
    const p = Number(((i + 1) * 0.02).toFixed(2));
    const { log10Lik, bestRho } = markovProfileAtP(p, t);
    points.push({
      p,
      pLabel: `${Math.round(p * 100)}%`,
      log10Lik: Number(log10Lik.toFixed(3)),
      bestRho: Number(bestRho.toFixed(2)),
      region: p <= p0 ? 'H0' : 'H1',
    });
  }
  return points;
}

/** Overflow-safe Bayes' rule posterior update from log10(BF_10) and prior P(H0). Pure function. */
export function posteriorFromLog10Bf(
  log10Bf10: number,
  priorH0Fraction: number,
): { postH1: number; postH0: number; log10PostOdds10: number } {
  const clampedH0 = Math.min(0.9999, Math.max(0.0001, priorH0Fraction));
  const priorH1 = 1 - clampedH0;
  const log10PriorOdds10 = Math.log10(priorH1 / clampedH0);
  const log10PostOdds10 = log10Bf10 + log10PriorOdds10;
  const lnOdds = log10PostOdds10 * Math.LN10;
  if (lnOdds >= 700) {
    return { postH1: 1, postH0: 0, log10PostOdds10 };
  }
  if (lnOdds <= -700) {
    return { postH1: 0, postH0: 1, log10PostOdds10 };
  }
  const postH1 = 1 / (1 + Math.exp(-lnOdds));
  return { postH1, postH0: 1 - postH1, log10PostOdds10 };
}

/** Scale-free monthly price range targets (m, w) relative to prior-month close A. Pure function. */
export function computeScaleFreeTargets(
  priorCloseA: number,
  highH: number,
  lowL: number,
): {
  yHigh: number;
  yLow: number;
  m: number;
  w: number;
  geomMeanRatio: number;
  highLowRatio: number;
  rawHighRatio: number;
  rawLowRatio: number;
  rawSpreadRatio: number;
  recoveredH: number;
  recoveredL: number;
} {
  const safeA = Math.max(0.01, priorCloseA);
  const safeLow = Math.max(0.01, Math.min(lowL, highH));
  const safeHigh = Math.max(safeLow, highH);
  const rawHighRatio = safeHigh / safeA;
  const rawLowRatio = safeLow / safeA;
  const yHigh = Math.log(rawHighRatio);
  const yLow = Math.log(rawLowRatio);
  const m = 0.5 * (yHigh + yLow);
  const w = yHigh - yLow;
  const geomMeanRatio = Math.sqrt(safeHigh * safeLow) / safeA;
  const highLowRatio = safeHigh / safeLow;
  return {
    yHigh,
    yLow,
    m,
    w,
    geomMeanRatio,
    highLowRatio,
    rawHighRatio,
    rawLowRatio,
    rawSpreadRatio: rawHighRatio - rawLowRatio,
    recoveredH: safeA * Math.exp(m + w / 2),
    recoveredL: safeA * Math.exp(m - w / 2),
  };
}

/** Bounded softsign scaling u / (1 + |u|). Pure function. */
export function softsign(u: number): number {
  return u / (1 + Math.abs(u));
}

/** Human-readable signed log10 value with explicit sign. Pure function. */
export function formatSigned(val: number, digits = 2): string {
  const fixed = val.toFixed(digits);
  return val > 0 ? `+${fixed}` : fixed;
}

/** Human-readable odds string from log10(odds), using scientific notation when extreme. Pure function. */
export function formatOddsFromLog10(log10Val: number): string {
  if (Math.abs(log10Val) < 3) {
    const ratio = Math.pow(10, log10Val);
    if (ratio >= 10) return `${ratio.toFixed(1)} : 1`;
    if (ratio >= 1) return `${ratio.toFixed(2)} : 1`;
    return `${ratio.toFixed(3)} : 1`;
  }
  const exp = Math.floor(log10Val);
  const mant = Math.pow(10, log10Val - exp);
  return `${mant.toFixed(2)} × 10^${exp} : 1`;
}

/** High-precision probability formatter that avoids premature rounding to 100% or 0%. Pure function. */
export function formatPosteriorPct(prob: number, log10PostOdds10?: number): string {
  if (log10PostOdds10 !== undefined && log10PostOdds10 > 7) {
    return '> 99.99999%';
  }
  if (log10PostOdds10 !== undefined && log10PostOdds10 < -7) {
    return '< 0.00001%';
  }
  const pct = prob * 100;
  if (pct >= 99.99) return `${pct.toFixed(4)}%`;
  if (pct <= 0.01 && pct > 0) return `${pct.toFixed(4)}%`;
  if (pct >= 99) return `${pct.toFixed(2)}%`;
  if (pct <= 1) return `${pct.toFixed(2)}%`;
  return `${pct.toFixed(1)}%`;
}

/** Scientific p-value formatter. Pure function. */
export function formatPValue(p: number): string {
  if (p <= 0) return '< 10^-300';
  if (p < 0.001) {
    const exp = Math.floor(Math.log10(p));
    const mant = p / Math.pow(10, exp);
    return `${mant.toFixed(2)} × 10^${exp}`;
  }
  return p.toFixed(3);
}
