import {
  cloneElement,
  createContext,
  Fragment,
  isValidElement,
  useContext,
  useId,
  type ReactElement,
  type ReactNode,
} from 'react';

export type GlossaryId =
  | 'glossary-neutral-baseline'
  | 'glossary-constant-centre-reference'
  | 'glossary-student-t'
  | 'glossary-hurdle-lognormal'
  | 'glossary-conditional-independence'
  | 'glossary-density-jacobian'
  | 'glossary-kurtosis-skewness'
  | 'glossary-dcor'
  | 'glossary-roc-brier'
  | 'glossary-calibration'
  | 'glossary-gru-ridge'
  | 'glossary-softsign-cv'
  | 'glossary-kish'
  | 'glossary-bh'
  | 'glossary-markov'
  | 'glossary-bootstrap'
  | 'glossary-frame-ipw'
  | 'glossary-optimization'
  | 'glossary-bayes-factor'
  | 'glossary-ar1-corr';

export const GLOSSARY_TITLES: Record<GlossaryId, string> = {
  'glossary-neutral-baseline': 'Neutral baseline 0 (frozen-network counterfactual)',
  'glossary-constant-centre-reference': 'Constant-centre reference (no predictor measures)',
  'glossary-student-t': 'Student-t distribution (parameter ν)',
  'glossary-hurdle-lognormal': 'Hurdle log-normal distribution (parameter p̂₀)',
  'glossary-conditional-independence': 'Conditional independence & covariance',
  'glossary-density-jacobian': 'Probability density, mass, double integral & |det J| = 1',
  'glossary-kurtosis-skewness': 'Excess kurtosis & skewness',
  'glossary-dcor': 'Distance correlation (dCor)',
  'glossary-roc-brier': 'ROC-AUC & Brier skill score',
  'glossary-calibration': 'Calibrated, overconfident, underconfident & average gap',
  'glossary-gru-ridge': 'Recurrent neural network (GRU) & weighted ridge',
  'glossary-softsign-cv': 'Softsign scaling & purged time-block CV',
  'glossary-kish': 'Kish effective company count',
  'glossary-bh': 'Benjamini–Hochberg 5% control',
  'glossary-markov': 'Stationary 2-state Markov chain',
  'glossary-bootstrap': 'Circular block bootstrap',
  'glossary-frame-ipw': 'Sampling frame, strata & inverse-probability weighting',
  'glossary-optimization': 'L-BFGS-B optimization, L2 penalty & Jeffreys smoothing',
  'glossary-bayes-factor': 'Bayes factor (BF₁₀) & profile likelihood ratio (LR)',
  'glossary-ar1-corr': 'Autocorrelation (AR(1)), Spearman rank & Matthews correlation',
};

export interface GlossaryNavContextValue {
  onJump: (
    termId: GlossaryId,
    fromElementId: string,
    fromSectionId: string,
    fromSectionLabel: string,
  ) => void;
}

export interface SectionOriginContextValue {
  sectionId: string;
  sectionLabel: string;
}

const DEFAULT_NAV: GlossaryNavContextValue = {
  onJump: () => {},
};

const DEFAULT_ORIGIN: SectionOriginContextValue = {
  sectionId: 'top',
  sectionLabel: 'Top Summary',
};

export const GlossaryNavContext = createContext<GlossaryNavContextValue>(DEFAULT_NAV);
export const SectionOriginContext = createContext<SectionOriginContextValue>(DEFAULT_ORIGIN);

interface GlossaryLinkProps {
  id: GlossaryId;
  children: ReactNode;
}

export function GlossaryLink({id, children}: GlossaryLinkProps) {
  const {onJump} = useContext(GlossaryNavContext);
  const {sectionId, sectionLabel} = useContext(SectionOriginContext);
  const reactId = useId();
  const sourceElementId = `gl-src-${reactId.replace(/[^a-zA-Z0-9_-]/g, '')}`;
  return (
    <a
      id={sourceElementId}
      href={`#${id}`}
      className="glossary-link"
      title={`Plain-Words Glossary: ${GLOSSARY_TITLES[id]}`}
      onClick={() => onJump(id, sourceElementId, sectionId, sectionLabel)}
    >
      {children}
    </a>
  );
}

interface GlossaryRule {
  phrase: string;
  id: GlossaryId | null;
  caseSensitive?: boolean;
  wordBoundaryLeft?: boolean;
  wordBoundaryRight?: boolean;
}

/**
 * Pure, deterministic phrase rules ordered longest-first at compilation time.
 * Rules with `id: null` act as guards so shorter sub-patterns never mis-link
 * unrelated compounds (e.g., "baseline-overlap-window", "Shifted Log-Normal").
 */
const RAW_RULES: readonly GlossaryRule[] = [
  // Guard / passthrough phrases
  {phrase: 'baseline-overlap-window', id: null, wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Shifted Log-Normal', id: null, wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'probability mass function', id: null, wordBoundaryLeft: true, wordBoundaryRight: true},

  // Neutral baseline 0 (frozen-network counterfactual)
  {phrase: 'neutral training baselines', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'neutral training baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'neutral training centre 0', id: 'glossary-neutral-baseline', wordBoundaryLeft: true},
  {phrase: 'frozen-network counterfactuals', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'frozen-network counterfactual', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'baseline counterfactuals', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'baseline counterfactual', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'neutral baseline 0', id: 'glossary-neutral-baseline', wordBoundaryLeft: true},
  {phrase: 'neutral baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'all-at-baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'one-at-baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Gain vs. Baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'vs. baselines', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'vs. baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'at baseline', id: 'glossary-neutral-baseline', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Constant-centre reference (fitted from training data with no predictor measures)
  {phrase: 'constant-centre reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'constant-center reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Setting 1 reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Reference score', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Minus Reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'minus each reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'minus reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'over reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'below reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'above reference', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Below Ref.', id: 'glossary-constant-centre-reference', wordBoundaryLeft: true},

  // Student-t distribution
  {phrase: 'Student-t distribution', id: 'glossary-student-t', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Student-t', id: 'glossary-student-t', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Hurdle log-normal distribution
  {phrase: 'Hurdle Log-Normal distribution', id: 'glossary-hurdle-lognormal', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Hurdle log-normal distribution', id: 'glossary-hurdle-lognormal', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Hurdle Log-Normal', id: 'glossary-hurdle-lognormal', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Hurdle-Log-Normal', id: 'glossary-hurdle-lognormal', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Hurdle log-normal', id: 'glossary-hurdle-lognormal', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'log-normal', id: 'glossary-hurdle-lognormal', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},

  // Conditional independence & covariance
  {phrase: 'conditional independence', id: 'glossary-conditional-independence', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'conditionally independent', id: 'glossary-conditional-independence', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'conditional covariance', id: 'glossary-conditional-independence', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'residual covariance', id: 'glossary-conditional-independence', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'covariance', id: 'glossary-conditional-independence', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Cond. Indep.', id: 'glossary-conditional-independence', wordBoundaryLeft: true},

  // Probability density, mass, double integral & |det J| = 1
  {phrase: 'Jacobian determinant', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Jacobian', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: '|det J| = 1', id: 'glossary-density-jacobian'},
  {phrase: 'probability density', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'probability mass', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'double integrals', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'double integral', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'log₁₀ density', id: 'glossary-density-jacobian', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Density ×', id: 'glossary-density-jacobian', wordBoundaryLeft: true},

  // Excess kurtosis & skewness
  {phrase: 'excess kurtosis', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Excess Kurt.', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true},
  {phrase: 'skewness', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'right-skewed', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Raw Skew', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Log Skew', id: 'glossary-kurtosis-skewness', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Distance correlation (dCor)
  {phrase: 'distance correlation', id: 'glossary-dcor', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'dCor', id: 'glossary-dcor', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},

  // ROC-AUC & Brier skill score
  {phrase: 'ROC-AUC', id: 'glossary-roc-brier', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Brier skill score', id: 'glossary-roc-brier', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'AUC', id: 'glossary-roc-brier', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'BSS', id: 'glossary-roc-brier', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},

  // Calibration terms
  {phrase: 'calibrated', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'overconfident', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'underconfident', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'overconfidence', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'average gap', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Avg. Gap', id: 'glossary-calibration', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Recurrent neural network (GRU) & weighted ridge
  {phrase: 'Gated Recurrent Unit (GRU)', id: 'glossary-gru-ridge', wordBoundaryLeft: true},
  {phrase: 'Gated Recurrent Unit', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'recurrent neural network (GRU)', id: 'glossary-gru-ridge', wordBoundaryLeft: true},
  {phrase: 'recurrent neural network', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Recurrent (GRU)', id: 'glossary-gru-ridge', wordBoundaryLeft: true},
  {phrase: 'recurrent GRU', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'recurrent models', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'recurrent model', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'GRU', id: 'glossary-gru-ridge', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'exponentially weighted ridge', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'weighted ridge', id: 'glossary-gru-ridge', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Softsign scaling & purged time-block CV
  {phrase: 'softsign scaling', id: 'glossary-softsign-cv', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'softsign', id: 'glossary-softsign-cv', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'purged time-block cross-validation', id: 'glossary-softsign-cv', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'purged time-block CV', id: 'glossary-softsign-cv', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Kish effective company count
  {phrase: 'Kish effective company count', id: 'glossary-kish', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Kish effective count', id: 'glossary-kish', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Kish effective number', id: 'glossary-kish', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Kish', id: 'glossary-kish', caseSensitive: true, wordBoundaryLeft: true, wordBoundaryRight: true},

  // Benjamini-Hochberg 5% control
  {phrase: 'Benjamini–Hochberg 5% control', id: 'glossary-bh', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Benjamini–Hochberg 5%', id: 'glossary-bh', wordBoundaryLeft: true},
  {phrase: 'Benjamini–Hochberg', id: 'glossary-bh', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Benjamini-Hochberg', id: 'glossary-bh', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'BH 5%', id: 'glossary-bh', wordBoundaryLeft: true},

  // Stationary 2-state Markov chain
  {phrase: 'exact stationary 2-state Markov chain', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'stationary 2-state Markov chain', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: '2-state Markov chain', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Markov chain', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Markov likelihoods', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Markov', id: 'glossary-markov', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Circular block bootstrap
  {phrase: 'circular 6-month block bootstrap', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'circular block bootstrap', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'block bootstraps', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'block bootstrap', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: '6-mo bootstrap', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Boot. 95% CI', id: 'glossary-bootstrap', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Sampling frame, strata & inverse-probability weighting
  {phrase: 'inverse-probability weighting', id: 'glossary-frame-ipw', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'sampling frame', id: 'glossary-frame-ipw', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'strata', id: 'glossary-frame-ipw', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'stratum', id: 'glossary-frame-ipw', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'frame', id: 'glossary-frame-ipw', wordBoundaryLeft: true, wordBoundaryRight: true},

  // L-BFGS-B optimization, L2 penalty & Jeffreys smoothing
  {phrase: 'L-BFGS-B', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'L2-regularized', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'L2 weight penalty', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'L2 penalty', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Jeffreys-smoothed', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Jeffreys smoothing', id: 'glossary-optimization', wordBoundaryLeft: true, wordBoundaryRight: true},

  // Bayes factor (BF₁₀) & profile likelihood ratio (LR)
  {phrase: 'composite Bayes factor', id: 'glossary-bayes-factor', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Bayes factor', id: 'glossary-bayes-factor', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'BF₁₀', id: 'glossary-bayes-factor', wordBoundaryLeft: true},
  {phrase: 'profile likelihood ratio', id: 'glossary-bayes-factor', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'profile ratio', id: 'glossary-bayes-factor', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'log₁₀ LR', id: 'glossary-bayes-factor', wordBoundaryLeft: true},

  // Autocorrelation (AR(1)), Spearman rank & Matthews correlation
  {phrase: 'autocorrelation-adjusted', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'autocorrelation', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'AR(1)', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Spearman', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'rank correlation', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
  {phrase: 'Matthews correlation', id: 'glossary-ar1-corr', wordBoundaryLeft: true, wordBoundaryRight: true},
];

function escapeRegex(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

const COMPILED_RULES: ReadonlyArray<{regex: RegExp; rule: GlossaryRule}> = [...RAW_RULES]
  .sort((a, b) => b.phrase.length - a.phrase.length)
  .map(rule => {
    const left = rule.wordBoundaryLeft ? '(?<![A-Za-z0-9_])' : '';
    const right = rule.wordBoundaryRight ? '(?![A-Za-z0-9_])' : '';
    const flags = rule.caseSensitive ? 'g' : 'gi';
    return {
      regex: new RegExp(`${left}${escapeRegex(rule.phrase)}${right}`, flags),
      rule,
    };
  });

export interface GlossarySegment {
  text: string;
  id: GlossaryId | null;
}

/**
 * Pure longest-match-first splitter for plain text. Never mutates external state.
 */
export function splitTextWithGlossary(
  text: string,
  excludeIds: ReadonlySet<GlossaryId>,
): GlossarySegment[] {
  const segments: GlossarySegment[] = [];
  let cursor = 0;

  while (cursor < text.length) {
    let bestStart = text.length;
    let bestLen = 0;
    let bestRule: GlossaryRule | null = null;

    for (let i = 0; i < COMPILED_RULES.length; i += 1) {
      const {regex, rule} = COMPILED_RULES[i];
      regex.lastIndex = cursor;
      const match = regex.exec(text);
      if (!match) continue;
      const start = match.index;
      const len = match[0].length;
      if (start < bestStart || (start === bestStart && len > bestLen)) {
        bestStart = start;
        bestLen = len;
        bestRule = rule;
      }
      if (bestStart === cursor && bestLen >= rule.phrase.length) {
        // Because COMPILED_RULES is sorted longest-first, no later rule starting at cursor can beat bestLen.
        continue;
      }
    }

    if (!bestRule || bestStart >= text.length) {
      segments.push({text: text.slice(cursor), id: null});
      break;
    }

    if (bestStart > cursor) {
      segments.push({text: text.slice(cursor, bestStart), id: null});
    }

    const matchedText = text.slice(bestStart, bestStart + bestLen);
    const targetId = bestRule.id && !excludeIds.has(bestRule.id) ? bestRule.id : null;
    segments.push({text: matchedText, id: targetId});
    cursor = bestStart + bestLen;
  }

  return segments;
}

/**
 * Strict allowlist of safe intrinsic HTML tags whose children may be scanned for glossary terms.
 * Automatically excludes <a>, <button>, <select>, <option>, <input>, <label>, <h1>, <h2>, <svg>,
 * GlossaryLink, MathBlock, Recharts components, and icons.
 */
const SAFE_CONTAINER_TAGS = new Set<string>([
  'div',
  'p',
  'li',
  'ul',
  'ol',
  'td',
  'th',
  'tr',
  'thead',
  'tbody',
  'table',
  'span',
  'strong',
  'em',
  'sub',
  'sup',
  'h3',
  'h4',
  'figure',
  'figcaption',
]);

function linkNode(node: ReactNode, excludeIds: ReadonlySet<GlossaryId>, keyPrefix: string): ReactNode {
  if (typeof node === 'string') {
    const parts = splitTextWithGlossary(node, excludeIds);
    if (parts.length === 1 && parts[0].id === null) {
      return node;
    }
    return parts.map((part, idx) =>
      part.id ? (
        <GlossaryLink key={`${keyPrefix}-g-${idx}`} id={part.id}>
          {part.text}
        </GlossaryLink>
      ) : (
        <Fragment key={`${keyPrefix}-t-${idx}`}>{part.text}</Fragment>
      ),
    );
  }

  if (Array.isArray(node)) {
    return node.map((child, idx) => {
      const linked = linkNode(child, excludeIds, `${keyPrefix}-${idx}`);
      return isValidElement(linked) && linked.key === null ? (
        cloneElement(linked, {key: `${keyPrefix}-e-${idx}`})
      ) : (
        <Fragment key={`${keyPrefix}-f-${idx}`}>{linked}</Fragment>
      );
    });
  }

  if (!isValidElement(node)) {
    return node;
  }

  const element = node as ReactElement<{children?: ReactNode}>;
  const isFragment = element.type === Fragment;
  const isSafeTag = typeof element.type === 'string' && SAFE_CONTAINER_TAGS.has(element.type);
  if (!isFragment && !isSafeTag) {
    return node;
  }

  if (element.props.children === undefined) {
    return node;
  }

  const nextChildren = linkNode(element.props.children, excludeIds, `${keyPrefix}-c`);
  return cloneElement(element, undefined, nextChildren);
}

interface AutoGlossaryProps {
  sectionId: string;
  sectionLabel: string;
  excludeIds?: readonly GlossaryId[];
  children: ReactNode;
}

export function AutoGlossary({sectionId, sectionLabel, excludeIds, children}: AutoGlossaryProps) {
  const excludeSet = new Set<GlossaryId>(excludeIds ?? []);
  return (
    <SectionOriginContext.Provider value={{sectionId, sectionLabel}}>
      {linkNode(children, excludeSet, `ag-${sectionId}`)}
    </SectionOriginContext.Provider>
  );
}
