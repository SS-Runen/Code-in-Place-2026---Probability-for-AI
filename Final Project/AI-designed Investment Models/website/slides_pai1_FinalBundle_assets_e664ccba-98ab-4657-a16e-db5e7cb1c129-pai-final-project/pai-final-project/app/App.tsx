import {useMemo, useState} from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import {FaBalanceScale, FaChartBar, FaDatabase, FaExternalLinkAlt, FaFlask, FaInfoCircle} from 'react-icons/fa';
import rawData from './projectData.json';
import fig1Gain from './fig1_gain_over_reference.png';
import fig2Monthly from './fig2_monthly_gain.png';
import {Frac, MathBlock} from './MathDisplay';
import {AutoGlossary, GlossaryLink, GlossaryNavContext, type GlossaryId} from './GlossaryLink';
import {
  buildMarkovProfileCurve,
  computeScaleFreeTargets,
  formatOddsFromLog10,
  formatPValue,
  formatPosteriorPct,
  formatSigned,
  markovProfileAtP,
  posteriorFromLog10Bf,
  softsign,
} from './mathUtils';
import './App.css';

type SettingKey = 'setting1' | 'setting2';
type EvalPoolKey = 'lockedPrimary2019' | 'trainCheck2019';
type CrossFilter = 'all' | 'pooled' | 'us' | 'nonPrice' | 'pastPrice';

interface ReferenceEntry {
  citation: string;
  url: string;
  linkText: string;
}

const APA_REFERENCES: ReferenceEntry[] = [
  {
    citation: 'Alpha Vantage Inc. (n.d.). Terms of service. Retrieved December 11, 2026, from ',
    url: 'https://www.alphavantage.co/terms_of_service/',
    linkText: 'https://www.alphavantage.co/terms_of_service/',
  },
  {
    citation: 'Baker, S. R., Bloom, N., & Davis, S. J. (2016). Economic Policy Uncertainty index data and Creative Commons license. Retrieved December 14, 2026, from ',
    url: 'https://www.policyuncertainty.com/index.html',
    linkText: 'https://www.policyuncertainty.com/index.html',
  },
  {
    citation: 'Bank for International Settlements. (n.d.). Terms and conditions. Retrieved December 11, 2026, from ',
    url: 'https://www.bis.org/terms_conditions.htm',
    linkText: 'https://www.bis.org/terms_conditions.htm',
  },
  {
    citation: 'Board of Governors of the Federal Reserve System. (2024, August 2). Disclaimer. Retrieved December 11, 2026, from ',
    url: 'https://www.federalreserve.gov/disclaimer.htm',
    linkText: 'https://www.federalreserve.gov/disclaimer.htm',
  },
  {
    citation: 'Caldara, D., & Iacoviello, M. (2022). Geopolitical Risk (GPR) index data and open-access CC BY license. Retrieved December 14, 2026, from ',
    url: 'https://www.matteoiacoviello.com/gpr.htm',
    linkText: 'https://www.matteoiacoviello.com/gpr.htm',
  },
  {
    citation: 'Central Bank of the Republic of China (Taiwan). (2026). Statistical database portal (cpx.cbc.gov.tw). Retrieved December 14, 2026, from ',
    url: 'https://cpx.cbc.gov.tw/',
    linkText: 'https://cpx.cbc.gov.tw/',
  },
  {
    citation: 'CEPREMAP. (2026). About DBnomics and legal terms. Retrieved December 11, 2026, from ',
    url: 'https://db.nomics.world/about',
    linkText: 'https://db.nomics.world/about',
  },
  {
    citation: 'European Central Bank. (2026). Disclaimer & copyright. Retrieved December 11, 2026, from ',
    url: 'https://www.ecb.europa.eu/services/disclaimer/html/index.en.html',
    linkText: 'https://www.ecb.europa.eu/services/disclaimer/html/index.en.html',
  },
  {
    citation: 'French, K. R. (2026). Kenneth R. French data library. Tuck School of Business at Dartmouth. Retrieved December 14, 2026, from ',
    url: 'https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html',
    linkText: 'https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html',
  },
  {
    citation: 'International Monetary Fund. (2024, October 11). Copyright and usage. Retrieved December 11, 2026, from ',
    url: 'https://www.imf.org/en/about/copyright-and-terms',
    linkText: 'https://www.imf.org/en/about/copyright-and-terms',
  },
  {
    citation: 'Ministry of Digital Affairs. (2015, July 27). Open government data license, version 1.0. Retrieved December 11, 2026, from ',
    url: 'https://data.gov.tw/license',
    linkText: 'https://data.gov.tw/license',
  },
  {
    citation: 'Organisation for Economic Co-operation and Development. (2024, July 1). Terms & conditions. Retrieved December 11, 2026, from ',
    url: 'https://www.oecd.org/en/about/terms-conditions.html',
    linkText: 'https://www.oecd.org/en/about/terms-conditions.html',
  },
  {
    citation: 'Shiller, R. J. (2026). Online data: U.S. stock markets 1871-present and CAPE ratio. Yale University. Retrieved December 14, 2026, from ',
    url: 'http://www.econ.yale.edu/~shiller/data.htm',
    linkText: 'http://www.econ.yale.edu/~shiller/data.htm',
  },
  {
    citation: 'Taiwan Stock Exchange Corporation. (2023). Terms of use [使用條款]. Retrieved December 11, 2026, from ',
    url: 'https://www.twse.com.tw/zh/terms/use.html',
    linkText: 'https://www.twse.com.tw/zh/terms/use.html',
  },
  {
    citation: 'U.S. Bureau of Labor Statistics. (2023, August 30). Public data API terms of service. Retrieved December 11, 2026, from ',
    url: 'https://www.bls.gov/developers/termsOfService.htm',
    linkText: 'https://www.bls.gov/developers/termsOfService.htm',
  },
  {
    citation: 'U.S. Department of the Treasury, Bureau of the Fiscal Service. (n.d.). About Fiscal Data: Licensing. Retrieved December 11, 2026, from ',
    url: 'https://fiscaldata.treasury.gov/about-us/#license',
    linkText: 'https://fiscaldata.treasury.gov/about-us/#license',
  },
  {
    citation: 'U.S. Securities and Exchange Commission. (2025, April 8). EDGAR application programming interfaces (APIs). Retrieved December 11, 2026, from ',
    url: 'https://www.sec.gov/search-filings/edgar-application-programming-interfaces',
    linkText: 'https://www.sec.gov/search-filings/edgar-application-programming-interfaces',
  },
  {
    citation: 'Welch, I., & Goyal, A. (2025). Updated equity premium prediction data (through 2025). Retrieved December 14, 2026, from ',
    url: 'https://www.ivo-welch.org/professional/goyal-welch/',
    linkText: 'https://www.ivo-welch.org/professional/goyal-welch/',
  },
];

const GITHUB_URL = 'https://github.com/SS-Runen/Code-in-Place-2026---Probability-for-AI';

const SETTING_DESC: Record<SettingKey, string> = {
  setting1: 'Setting 1 (primary: forecast spread depends on prior-month range width and inflation-adjusted company size)',
  setting2: 'Setting 2 (constant forecast spread; uses zero price information anywhere)',
};

export default function App() {
  // Interactive state: Leaderboard
  const [lbPool, setLbPool] = useState<EvalPoolKey>('lockedPrimary2019');
  const [lbSetting, setLbSetting] = useState<SettingKey>('setting1');

  // Interactive state: Monthly timeline
  const [monthlySetting, setMonthlySetting] = useState<SettingKey>('setting1');

  // Interactive state: Derivatives explorer
  const [derivPool, setDerivPool] = useState<EvalPoolKey>('lockedPrimary2019');
  const [derivSetting, setDerivSetting] = useState<SettingKey>('setting1');

  // Interactive state: Illustrative scale-free target formula explorer (simulated inputs)
  const [simA, setSimA] = useState<number>(100);
  const [simH, setSimH] = useState<number>(112);
  const [simL, setSimL] = useState<number>(94);
  const [simSwingIdx, setSimSwingIdx] = useState<number>(0);

  // Interactive state: Exact Markov & Bayes hypothesis explorer
  const [hypSetting, setHypSetting] = useState<SettingKey>('setting1');
  const [hypDefId, setHypDefId] = useState<string>('all_at_baseline_bh_5pct');
  const [priorH0Pct, setPriorH0Pct] = useState<number>(50);
  const [guessP, setGuessP] = useState<number>(0.1);

  // Interactive state: 52-row cross-model table filter
  const [crossFilter, setCrossFilter] = useState<CrossFilter>('all');

  // Interactive state: Glossary jump return link & active card highlight
  const [glossaryJump, setGlossaryJump] = useState<{
    termId: GlossaryId;
    fromElementId: string;
    fromSectionId: string;
    fromSectionLabel: string;
  } | null>(null);

  const activeLeaderboard = rawData.leaderboards[lbPool][lbSetting];
  const activeLeaderboardTitle = rawData.leaderboards[lbPool].title;

  const monthlyBelowCount = useMemo(() => {
    const key = monthlySetting === 'setting1' ? 'gainSetting1' : 'gainSetting2';
    return rawData.monthlyFixed8.filter(m => m[key] < 0).length;
  }, [monthlySetting]);

  const activeDeriv = rawData.derivativesFixed8[derivPool][derivSetting];

  const simTargets = useMemo(() => computeScaleFreeTargets(simA, simH, simL), [simA, simH, simL]);

  const selectedHypRow = useMemo(() => {
    const match = rawData.hypothesisPrimary12.find(
      row => row.settingKey === hypSetting && row.defId === hypDefId,
    );
    return match ?? rawData.hypothesisPrimary12[0];
  }, [hypSetting, hypDefId]);

  const compPosterior = useMemo(
    () => posteriorFromLog10Bf(selectedHypRow.markov.log10Bf10, priorH0Pct / 100),
    [selectedHypRow, priorH0Pct],
  );

  const bndPosterior = useMemo(
    () => posteriorFromLog10Bf(selectedHypRow.markov.log10Bf10Bnd, priorH0Pct / 100),
    [selectedHypRow, priorH0Pct],
  );

  const markovCurve = useMemo(
    () => buildMarkovProfileCurve(selectedHypRow.markov.transitions, 0.1),
    [selectedHypRow],
  );

  const markovAtGuess = useMemo(
    () => markovProfileAtP(guessP, selectedHypRow.markov.transitions),
    [guessP, selectedHypRow],
  );

  const markovBestPoint = useMemo(
    () => markovCurve.reduce((best, pt) => (pt.log10Lik > best.log10Lik ? pt : best), markovCurve[0]),
    [markovCurve],
  );

  const filteredCrossRows = useMemo(() => {
    switch (crossFilter) {
      case 'pooled':
        return rawData.crossModel52.filter(r => r.market === 'Pooled');
      case 'us':
        return rawData.crossModel52.filter(r => r.market === 'U.S.-Only');
      case 'nonPrice':
        return rawData.crossModel52.filter(r => !r.usesPastPrices);
      case 'pastPrice':
        return rawData.crossModel52.filter(r => r.usesPastPrices);
      default:
        return rawData.crossModel52;
    }
  }, [crossFilter]);

  const doubleSimPrices = () => {
    setSimA(prev => Math.min(400, Math.max(10, Math.round(prev * 2))));
    setSimH(prev => Math.min(500, Math.max(10, Math.round(prev * 2))));
    setSimL(prev => Math.min(400, Math.max(5, Math.round(prev * 2))));
  };

  const halveSimPrices = () => {
    setSimA(prev => Math.max(10, Math.round(prev / 2)));
    setSimH(prev => Math.max(10, Math.round(prev / 2)));
    setSimL(prev => Math.max(5, Math.round(prev / 2)));
  };

  const cycleTenPctSwing = () => {
    const presets: Array<[number, number, number]> = [
      [100, 55, 50],
      [100, 110, 100],
      [100, 220, 200],
    ];
    const nextIdx = (simSwingIdx + 1) % presets.length;
    const [nextA, nextH, nextL] = presets[nextIdx];
    setSimA(nextA);
    setSimH(nextH);
    setSimL(nextL);
    setSimSwingIdx(nextIdx);
  };

  return (
    <GlossaryNavContext.Provider
      value={{
        onJump: (termId, fromElementId, fromSectionId, fromSectionLabel) =>
          setGlossaryJump({termId, fromElementId, fromSectionId, fromSectionLabel}),
      }}
    >
      <div className="page-shell">
        <header id="top" className="hero">
        <div className="hero-inner">
          <p className="hero-kicker">Probability for AI · Fall 2026 Final Project</p>
          <h1>Month-to-month Changes in Prices of Publicly Traded Stocks</h1>
          <p className="hero-subtitle">
            Testing whether 8 pre-selected macroeconomic and company measures predict monthly high–low stock price
            ranges out of sample — or whether failure months vastly exceed the student&apos;s starting guess of 10% or
            less.
          </p>
          <div className="hero-meta">
            <span>
              <strong>Student:</strong> Joachim R.
            </span>
            <span>
              <strong>Primary locked test:</strong> 248 companies, 20,078 company-months, 94 months (Jan 2019–Oct 2026)
            </span>
            <a href={GITHUB_URL} target="_blank" rel="noreferrer">
              GitHub Repository <FaExternalLinkAlt aria-hidden="true" style={{marginLeft: 4}} />
            </a>
          </div>

          <AutoGlossary sectionId="top" sectionLabel="Top Summary">
            <div className="kpi-grid">
              <div className="kpi-card">
                <p className="kpi-label">Primary Fixed-8 Gain (Setting 1)</p>
                <p className="kpi-value accent">−0.0442</p>
                <p className="kpi-note">
                  0.5165 vs. 0.5607 <GlossaryLink id="glossary-constant-centre-reference">reference</GlossaryLink>{' '}
                  (0.903× density); Setting 2: +0.0132 from wider spread
                </p>
              </div>
              <div className="kpi-card">
                <p className="kpi-label">All-at-Baseline Check</p>
                <p className="kpi-value accent">−0.0108</p>
                <p className="kpi-note">Supplying actual 8 measures lowered score vs. neutral baseline (Setting 2: −0.0080)</p>
              </div>
              <div className="kpi-card">
                <p className="kpi-label">Weakest Valid Evidence for H₁</p>
                <p className="kpi-value accent">+5.39 log₁₀</p>
                <p className="kpi-note">2.47 × 10⁵ : 1 odds (boundary p = 10% Markov on 92/94 BH 5% failure streak)</p>
              </div>
              <div className="kpi-card navy">
                <p className="kpi-label">Effective Company Count</p>
                <p className="kpi-value">24.86</p>
                <p className="kpi-note">Below 30 minimum — locked test carries label &ldquo;not established for the frame&rdquo;</p>
              </div>
            </div>
          </AutoGlossary>
        </div>
      </header>

      <nav className="sticky-nav" aria-label="Page sections">
        <div className="nav-inner">
          <a href="#question">The Question</a>
          <a href="#data">The Data</a>
          <a href="#model">The Model</a>
          <a href="#test">The Test</a>
          <a href="#results">Results</a>
          <a href="#confidence">How Sure?</a>
          <a href="#sources">Glossary &amp; Sources</a>
        </div>
      </nav>

      <main className="main-content">
        {/* SECTION 1: THE QUESTION */}
        <section id="question" className="section-card">
          <h2>The Question</h2>
          <AutoGlossary sectionId="question" sectionLabel="The Question">
          <p>
            Joachim R. wanted to know what publicly available measures of business and economic performance (each
            measure, also called a metric, is one economic or business quantity recorded over time and fed into a
            prediction model as an input) can be processed to predict the monthly highest and lowest prices of a
            company&apos;s publicly traded stock. Predicting monthly extremes avoids noisy hourly and daily changes,
            making the exercise potentially useful without checking prices every day while keeping the mathematics
            manageable. Initially, multi-year forecast gaps (the number of months between the month the inputs describe
            and the month whose prices are predicted) were allowed, but before final screening and model evaluation,
            Joachim narrowed the project scope strictly to same-month explanation (zero-month gap) and one-month-forward
            prediction across two historical cutoffs: December 2018 (pre-COVID training vs. 2019 onward) and December
            2022 (pre-AI-era training vs. 2023 onward).
          </p>
          <p>
            At the start, Joachim was confident that inflation-adjusted (&ldquo;real&rdquo;) macroeconomic measures
            (such as real GDP growth and real disposable income per capita) and business profitability/debt ratios
            (operating profit, return on assets, and debt ratios) would have strong causal links with, or at least
            serve as good predictors of, monthly high and low stock prices. Joachim believed months in which
            combinations of two or more of those measures failed to predict price changes were outliers — guessing
            that those failure months (defined explicitly under &ldquo;How Sure are You?&rdquo;) made up{' '}
            <strong>10% or less</strong> of the time.
          </p>

          <div className="two-col">
            <div className="info-panel navy">
              <h4>What the Student (Joachim R.) Proposed, Thought, Ordered, and Decided</h4>
              <ul>
                <li>
                  Originated the research question, the starting <strong>≤ 10% failure-month guess</strong> (later
                  rejected by the data), the pre-test 24-family prior, and the fixed input sets (8 pooled and 14
                  U.S.-adapted measures).
                </li>
                <li>
                  Designed the 2-layer 128-neuron tanh network, kept the Normal-input assumption for explainability
                  despite AI warnings that empirical normality failed, and rejected a binomial threshold-crossing model
                  because correlated metrics violate independent Bernoulli trials.
                </li>
                <li>
                  Narrowed horizon scope to same-month and next-month across December 2018 and December 2022 cutoffs,
                  set permitted data sources, banned exchange/country flags (anti-jurisdiction-leakage rule), excluded
                  data-collection cost from grading, and excluded numerically unstable unmitigated literal models from
                  the locked test.
                </li>
                <li>
                  Prompted and ordered the AI to propose scale-proportional targets and a scoreable probability method,
                  test hurdle vs. continuous width densities, evaluate raw vs. natural-log targets, explain the Jacobian
                  determinant and continuous probability mass, check conditional independence and intramonth order,
                  compute analytical partial derivatives, and run relative-likelihood comparisons of H₀ vs. H₁.
                </li>
                <li>
                  After reading AI reports and tables (without reading raw source code), explicitly locked prior-month
                  split-only close <em>A</em>, natural-log (<em>m</em>, <em>w</em>), Hurdle Log-Normal on <em>w ≥ 0</em>,
                  the factored conditionally independent{' '}
                  <GlossaryLink id="glossary-student-t">
                    Student-<em>t</em>
                  </GlossaryLink>{' '}
                  × Hurdle Log-Normal scoring distribution
                  (deferring scale-coupled and heavier-tailed width models), Setting 1 alongside Setting 2, bounded
                  softsign smoothing, keeping all guessed measures on the locked test, declining further locked-test
                  price downloads (accepting effective count 24.86 &lt; 30), and sequential locked-test openings.
                </li>
              </ul>
            </div>
            <div className="info-panel accent-bg">
              <h4>What the AI Models Proposed, Decided, Built, and Calculated</h4>
              <ul>
                <li>
                  Anthropic&apos;s <strong>Fable 5.2</strong> (used moderately in Claude Desktop) and Google&apos;s{' '}
                  <strong>Gemini 4 Neon, Hydrogen, and Helium</strong> (used heavily in Google Antigravity) executed
                  the technical work after Joachim prompted them.
                </li>
                <li>
                  Proposed the scale-free natural-log (<em>m</em>, <em>w</em>) target pair;{' '}
                  <strong>decided on the base-10 log-likelihood scoring framework</strong>, candidate distributions
                  (
                  <GlossaryLink id="glossary-student-t">
                    Student-<em>t</em>
                  </GlossaryLink>
                  , Hurdle Log-Normal, and alternatives), Setting 1 continuous spread model, Kish
                  effective company count, and comparison architectures (feature-selected gated-linear, exponentially
                  weighted ridge, and recurrent GRU).
                </li>
                <li>
                  Inspected provider terms; wrote and ran all data-collection, privacy-guard, unit-test, preprocessing,
                  L-BFGS-B fitting, inner purged time-block cross-validation, spread-calibration, SHA-256 freezing, and
                  scoring programs.
                </li>
                <li>
                  Calculated and presented every pre-2019 raw-vs.-log and distribution comparison (including fitted tail
                  parameters ν and flat-month chance <em>p̂</em>₀), locked-test scores, calibration and
                  residual-dependence audits, analytical partial derivatives, exact 2-state Markov likelihoods, block
                  bootstraps, static figures, and this synced React website.
                </li>
              </ul>
            </div>
          </div>
          <p className="chart-caption">
            Authorship is recorded entry by entry in the repository&apos;s append-only decision log. Every proposal,
            decision, implementation, and calculation performed by an AI model after being prompted by Joachim is
            attributed strictly to the AI rather than described as joint work.
          </p>
          </AutoGlossary>
        </section>

        {/* SECTION 2: THE DATA */}
        <section id="data" className="section-card">
          <h2>
            <FaDatabase aria-hidden="true" style={{marginRight: 8}} />
            The Data
          </h2>
          <AutoGlossary sectionId="data" sectionLabel="The Data">
          <p>
            <strong>Dataset size, months, and company-month pairs.</strong> The macroeconomic panel spans{' '}
            <strong>971 consecutive months</strong> (January 1946–November 2026, zero missing months) across 22 home
            economies (21,362 economy-month rows by 107 columns). Company price histories cover 323 observed U.S. months
            (January 2000–November 2026) and 274 observed Taiwan Stock Exchange (TWSE) months (February 2004–November
            2026). Download logs record 8,694 fetched rows (8,186 from December 11–16, 2026, plus 508 Taiwan
            corporate-action detail files fetched December 20, 2026).
          </p>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Slice</th>
                  <th className="num">Companies</th>
                  <th>Composition</th>
                  <th className="num">Company-Months</th>
                  <th className="num">Months</th>
                  <th className="num">Kish Effective Count</th>
                  <th>Population Label</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Aligned training (all months)</td>
                  <td className="num">213</td>
                  <td>177 Taiwan, 36 U.S.</td>
                  <td className="num">35,138 (34,336 full)</td>
                  <td className="num">274–323</td>
                  <td className="num">—</td>
                  <td>Training pool</td>
                </tr>
                <tr>
                  <td>Next-month training (through Dec 2018)</td>
                  <td className="num">168</td>
                  <td>Pooled TW + U.S.</td>
                  <td className="num">20,349</td>
                  <td className="num">228</td>
                  <td className="num">54.61</td>
                  <td>Training slice</td>
                </tr>
                <tr>
                  <td>Next-month training (through Dec 2022)</td>
                  <td className="num">184</td>
                  <td>Pooled TW + U.S.</td>
                  <td className="num">27,055</td>
                  <td className="num">276</td>
                  <td className="num">—</td>
                  <td>Re-fit training slice</td>
                </tr>
                <tr>
                  <td>Aligned locked test (all months)</td>
                  <td className="num">278</td>
                  <td>263 TW (244 full, 19 partial), 15 U.S.</td>
                  <td className="num">50,886 (49,519 full)</td>
                  <td className="num">274–323</td>
                  <td className="num">—</td>
                  <td>Sealed until Dec 20, 2026</td>
                </tr>
                <tr className="highlight-row">
                  <td>Primary locked test (Jan 2019–Oct 2026, next-month)</td>
                  <td className="num">248</td>
                  <td>233 Taiwan, 15 U.S. (75.9% U.S. weight)</td>
                  <td className="num">20,078</td>
                  <td className="num">94</td>
                  <td className="num">24.86</td>
                  <td>Not established for the frame</td>
                </tr>
                <tr>
                  <td>Post-2022 locked test (Jan 2023–Oct 2026, next-month)</td>
                  <td className="num">235</td>
                  <td>Pooled TW + U.S.</td>
                  <td className="num">10,170</td>
                  <td className="num">46</td>
                  <td className="num">—</td>
                  <td>Re-fit comparison</td>
                </tr>
              </tbody>
            </table>
          </div>

          <p>
            <strong>How training and test sets were divided.</strong> The clean operating-company universe
            (&ldquo;frame&rdquo;, meaning the full population of listed operating companies targeted by sampling)
            contains 11,681 issuers (10,319 U.S., 1,362 TWSE; 4,393 non-common U.S. derivatives excluded). A
            deterministic 80% / 20% split across 26 strata (22 U.S., 4 Taiwan; fixed seed 20261211) placed 9,344
            companies on the training side and 2,337 companies on the locked test side, with zero crossover. Sixty
            Taiwan companies delisted before 2004 were excluded from the post-2004 feasible Taiwan delisted stratum
            (264 minus 60, leaving 204 feasible entities). Under Alpha Vantage&apos;s free 25-requests-per-24-hour cap,
            120 remaining U.S. test-side targets were deferred, leaving <strong>18 of 22 U.S. strata unsampled</strong>{' '}
            on the locked test (4 covered: 12 issuers in the most complete stratum plus 1 each in three other strata,
            totaling 15 complete U.S. issuers). Locked-test prices remained sealed and unread until opened sequentially
            on December 20, 2026.
          </p>

          <p>
            <strong>Preprocessing and hazard mitigations (implemented by the AI under Joachim&apos;s rules).</strong>{' '}
            Because raw economy-level series separated Taiwan from U.S. listings, exchange and country flags were
            unconditionally banned and economy-level measures were standardized within each economy over the common
            Taiwan–U.S. overlap window (January 2004 through each cutoff). Missing values were never imputed in
            canonical tables; explicit missingness flags were supplied instead, and Taiwan&apos;s omission of negative
            earnings yields was handled in nonlinear models via an additive linear-skip branch on negative U.S.
            earnings yields. To limit heavy-tail outlier leverage without erasing ordering, company financial ratios and
            four empirically validated macro series passed through bounded softsign scaling (
            <span className="math-inline">u / (1 + |u|)</span>, scaled by training median and interquartile range),
            and redundant short-term rates were dropped when long rates and yield-curve slopes were already present.
            To match empirical patterns calculated by the AI on 20,349 pre-2019 next-month training pairs —
            heavy-tailed monthly returns (excess kurtosis, a measure of extreme-tail heaviness where a Normal
            distribution equals 0, of <strong>16.23</strong>), strongly right-skewed price ranges, and rare flat months
            where the monthly high equaled the low (<strong>12 of 20,349 = 0.059%</strong>) — the AI proposed replacing
            raw dollar changes with scale-free natural-log targets (<em>m</em>, <em>w</em>) scored under a factored
            <GlossaryLink id="glossary-student-t">
              Student-<em>t</em>
            </GlossaryLink>{' '}
            (<em>m</em>) and Hurdle Log-Normal (<em>w</em>) likelihood, which Joachim approved after
            reviewing the AI&apos;s comparison tables (exact formulas and authorship under &ldquo;The Model&rdquo;).
            <strong> Monthly-only data limit:</strong> price panels store monthly high, low, and closing aggregates
            only, without intramonth dates recording whether the monthly high or low occurred first. Training weighted
            companies inversely by sampling probability so no company&apos;s history length dominated.
          </p>

          <p>
            <strong>Data sources (17 active providers present in both aligned training and test panels, plus 1 mandatory Taiwan open-data license; full APA entries under Glossary &amp; Sources).</strong>{' '}
            Data came from stock-exchange open data (TWSE), a personal market-price API (Alpha Vantage), public
            corporate filings (U.S. SEC EDGAR APIs), central banks (Federal Reserve Board, CBC Taiwan, ECB), national and
            international statistical agencies (U.S. Treasury Fiscal Data, U.S. BLS, IMF, BIS, OECD), an open-data
            aggregator (DBnomics, which also redistributed U.S. disposable-income and profit series originally compiled
            by BEA), and academic market archives (Baker/Bloom/Davis EPU, Caldara/Iacoviello GPR, Kenneth R. French
            Data Library, Robert J. Shiller, Welch &amp; Goyal).
          </p>

          <div className="notice-box">
            <strong>Mandatory Provider Notices (verbatim):</strong>
            <ul>
              <li>
                Taiwan Stock Exchange Corporation, 2023–2026, FMSRFK/MI_INDEX/BWIBBU_d/TWT49U/TWTAUU/TWTB8U/TWT49UDetail
                — <a href="https://data.gov.tw/license" target="_blank" rel="noreferrer">https://data.gov.tw/license</a>
              </li>
              <li>
                Central Bank of the Republic of China (Taiwan), 2026, Statistical Database —{' '}
                <a href="https://data.gov.tw/license" target="_blank" rel="noreferrer">https://data.gov.tw/license</a>
              </li>
              <li>
                U.S. Bureau of Labor Statistics data retrieved 15 December 2026 (BLS.gov cannot vouch for the data or
                analyses derived from these data after the data have been retrieved from BLS.gov).
              </li>
            </ul>
          </div>
          </AutoGlossary>
        </section>

        {/* SECTION 3: THE MODEL */}
        <section id="model" className="section-card">
          <h2>
            <FaFlask aria-hidden="true" style={{marginRight: 8}} />
            The Model
          </h2>
          <AutoGlossary sectionId="model" sectionLabel="The Model">
          <p>
            Joachim asked the AI for a prediction target that scaled monthly stock price changes proportionally to each
            stock&apos;s price, so a one-dollar move in a ten-dollar stock would not look the same as a one-dollar move
            in a hundred-dollar stock. The AI proposed writing each month&apos;s split-adjusted highest price{' '}
            <em>H</em> and lowest price <em>L</em> relative to the prior month&apos;s close <em>A</em> as natural-log
            ratios, then combining them into midpoint <em>m</em> (where the range sits relative to <em>A</em>) and
            non-negative range width <em>w</em> (how wide the range is; 0 if <em>H = L</em>):
          </p>

          <MathBlock label="Natural-log ratios y_high equals ln(H/A) and y_low equals ln(L/A); midpoint m equals one half of y_high plus y_low equals one half ln(HL/A^2); width w equals y_high minus y_low equals ln(H/L) >= 0; inverse map H equals A times e to the (m + w/2) and L equals A times e to the (m - w/2) strictly greater than 0">
            <div className="math-stack">
              <div>
                <em>y</em><sub>high</sub> = ln(<Frac num="H" den="A" />) &nbsp;&nbsp;&nbsp;
                <em>y</em><sub>low</sub> = ln(<Frac num="L" den="A" />) &nbsp;&nbsp;&nbsp;
                softsign(<em>u</em>) = <Frac num="u" den="1 + |u|" />
              </div>
              <div>
                <em>m</em> = <Frac num="1" den="2" />(<em>y</em><sub>high</sub> + <em>y</em><sub>low</sub>) ={' '}
                <Frac num="1" den="2" /> ln(<Frac num="H · L" den={<span>A<sup>2</sup></span>} />)
                &nbsp;&nbsp;&nbsp;&nbsp;
                <em>w</em> = <em>y</em><sub>high</sub> − <em>y</em><sub>low</sub> = ln(<Frac num="H" den="L" />) ≥ 0
              </div>
              <div>
                Inverse map: &nbsp; <em>H</em> = <em>A</em> · e<sup><em>m</em> + <em>w</em>/2</sup>
                &nbsp;&nbsp;&nbsp;&nbsp;
                <em>L</em> = <em>A</em> · e<sup><em>m</em> − <em>w</em>/2</sup> &gt; 0 &nbsp; (strictly positive for every
                finite real <em>m</em>, <em>w</em>)
              </div>
            </div>
          </MathBlock>

          <h3>Why Natural Logs Instead of Raw Ratios (Verified on {rawData.targetTransformSummary.nRows.toLocaleString()} Pre-2019 Training Pairs)</h3>
          <p>
            After Joachim prompted the AI to justify using natural logs instead of raw ratios (<em>H/A</em> and{' '}
            <em>L/A</em>), the AI checked five mathematical and empirical properties on the open pre-2019 next-month
            training set ({rawData.targetTransformSummary.nRows.toLocaleString()} pairs,{' '}
            {rawData.targetTransformSummary.nFlatMonths} exact flat months ={' '}
            {rawData.targetTransformSummary.flatPct.toFixed(3)}%):
          </p>
          <ol>
            <li>
              <strong>Zero-price wall eliminated (P(L ≤ 0) = 0):</strong> Although <em>y</em><sub>low</sub> = ln(<em>L/A</em>)
              spans (−∞, +∞), negative log-ratios map back to <em>positive</em> prices strictly below <em>A</em> (0 &lt;{' '}
              <em>L</em> &lt; <em>A</em>) via <em>L</em> = <em>A</em> · e<sup><em>y</em><sub>low</sub></sup> &gt; 0.
              Distributions placed directly on raw prices spill probability onto impossible negative prices.
            </li>
            <li>
              <strong>Multiplicative symmetry &amp; additivity:</strong> Doubling (2×) equals +ln 2 = +0.6931 and halving
              (0.5×) equals −ln 2 = −0.6931 (versus asymmetric +1.00 and −0.50 on raw ratios), and multi-month log
              returns add linearly.
            </li>
            <li>
              <strong>Prior close <em>A</em> cancels identically in <em>w</em>:</strong> Raw spread (<em>H − L</em>)/<em>A</em>{' '}
              depends on price level relative to <em>A</em>, whereas <em>w</em> = ln(<em>H/L</em>) eliminates <em>A</em>.
              Pre-2019 linear correlation between midpoint and spread dropped more than 5× from{' '}
              <strong>+{rawData.targetTransformSummary.rawMidSpreadCorr.toFixed(4)}</strong> (raw) to{' '}
              <strong>{rawData.targetTransformSummary.logMidSpreadCorr.toFixed(4)}</strong> (natural-log).
            </li>
            <li>
              <strong>Right-tail compression — plus honest lower-tail caveat:</strong> Excess kurtosis fell 13×–19× on
              high, spread, and midpoint, <em>but</em> because raw <em>L/A</em> is boxed in against 0, taking ln(<em>L/A</em>)
              stretches severe crashes downward (excess kurtosis rises 2.6× from 14.67 to 37.68, skewness −1.558 to
              −4.006), reinforcing why heavy-tailed{' '}
              <GlossaryLink id="glossary-student-t">
                Student-<em>t</em>
              </GlossaryLink>{' '}
              (not Normal) is needed on <em>m</em>.
            </li>
            <li>
              <strong>Base <em>e</em> derivative simplicity:</strong> Near 1, ln(1 + <em>r</em>) ≈ <em>r</em> with unit
              slope, avoiding extra scaling constants in derivatives (only the scoring likelihood uses base 10).
            </li>
          </ol>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Quantity</th>
                  <th>Raw Formula</th>
                  <th className="num">Raw Skew</th>
                  <th className="num">Raw Excess Kurt.</th>
                  <th>Natural-Log Formula</th>
                  <th className="num">Log Skew</th>
                  <th className="num">Log Excess Kurt.</th>
                  <th>Effect</th>
                </tr>
              </thead>
              <tbody>
                {rawData.targetTransformSummary.rows.map(row => (
                  <tr key={row.quantity} className={row.quantity.includes('caveat') ? 'warn-row' : undefined}>
                    <td>{row.quantity}</td>
                    <td>{row.rawFormula}</td>
                    <td className="num">{formatSigned(row.rawSkew, 3)}</td>
                    <td className="num">{row.rawExcessKurt.toFixed(2)}</td>
                    <td>{row.logFormula}</td>
                    <td className="num">{formatSigned(row.logSkew, 3)}</td>
                    <td className="num">{row.logExcessKurt.toFixed(2)}</td>
                    <td>{row.kurtosisChange}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            Computed by the AI strictly on open pre-2019 next-month training pairs (n ={' '}
            {rawData.targetTransformSummary.nRows.toLocaleString()}, zero locked-test rows read). Excess kurtosis equals
            0 for a Normal distribution; larger values mean heavier extreme tails.
          </p>

          <div className="info-panel navy">
            <h4>Continuous 2D Density (&ldquo;Mass ÷ Area&rdquo;), Flat-Month Atom, and |det J| = 1</h4>
            <p>
              After Joachim asked what &ldquo;probability mass&rdquo; means for continuous targets and why Jacobian
              determinant magnitude{' '}
              <GlossaryLink id="glossary-density-jacobian">
                |det <em>J</em>| = 1
              </GlossaryLink>{' '}
              matters: on continuous positive-width months (<em>w &gt; 0</em>),
              every single exact point has probability 0. Probability density is the limit of probability mass inside a
              tiny 2D patch divided by that patch&apos;s 2D area — so density can legitimately exceed 1 even though every
              probability stays between 0 and 1. Because the linear map between (<em>y</em><sub>high</sub>,{' '}
              <em>y</em><sub>low</sub>) and (<em>m</em>, <em>w</em>) has Jacobian determinant (the local 2D area-scaling
              factor) of magnitude{' '}
              <GlossaryLink id="glossary-density-jacobian">
                |det <em>J</em>| = 1
              </GlossaryLink>
              , every continuous 2D patch keeps identical area — and therefore
              identical probability density — in both coordinate systems strictly on <em>w &gt; 0</em>. At the
              zero-area boundary line <em>w = 0</em> (where <em>H = L</em>), a discrete point probability{' '}
              <em>p̂</em>₀ applies instead.
            </p>
          </div>

          <h3>Joachim&apos;s Neural Network Design &amp; AI Implementation Adaptation</h3>
          <p>
            Joachim treated both stock prices and (<em>m</em>, <em>w</em>) as continuous quantities and designed a small
            two-layer neural network to relate input measures to (<em>m</em>, <em>w</em>) without imposing a rigid linear
            link: <strong>128 hidden neurons</strong> with a hyperbolic-tangent (tanh) activation function (the smallest
            power of two exceeding the raw input column count before preprocessing), feeding <strong>2 linear output
            neurons</strong>. While Joachim&apos;s design treated both targets as continuous, the AI implemented the
            second output neuron as <em>ẑ</em> = ln <em>w</em> on positive-range months (so predicted width{' '}
            <em>ŵ</em> = e<sup><em>ẑ</em></sup> &gt; 0 enforces <em>H &gt; L</em>) and added a discrete probability{' '}
            <em>p̂</em>₀ (Jeffreys-smoothed <strong>{rawData.fittedTailParams.p0Pre2019Pct.toFixed(4)}%</strong> on
            pre-2019 next-month training data) for exact flat months (<em>w = 0</em>).
          </p>

          <p>
            <strong>Normal assumption &amp; abnormal-value gate (student design).</strong> To keep the model
            understandable given his December 2026 background, Joachim assumed each measure is normally distributed
            during stable periods around its baseline-overlap-window (January 2004–cutoff) mean and variance — despite
            credible AI warnings that empirical normality failed. Because correlated economic measures violate the
            independent, identically distributed Bernoulli requirement for a binomial count of threshold crossings,
            Joachim avoided a binomial distribution and designed an abnormal-value gate with two trainable parameters
            initialized at 80%: a two-sided normal tail threshold (lower 10% and upper 10% tails treated as abnormal)
            and a minimum share of abnormal measures needed to trigger the gate. When triggered, each abnormal measure
            receives a learned multiplier greater than 1 to amplify its influence.
          </p>

          <h3>The AI&apos;s Factored Scoring Distribution Story (Conditional Independence &amp; Exact Moments)</h3>
          <p>
            After Joachim prompted the AI for a scoreable probability method, the AI decided on a{' '}
            <strong>factored</strong> joint probability distribution that treats <em>m</em> and <em>w</em> as{' '}
            <strong>conditionally independent</strong> given the model&apos;s inputs <em>X</em> (producing predicted
            centers <em>m̂</em> and <em>ẑ</em>) and the spread model&apos;s variables <em>S</em> (producing predicted
            spreads σ<sub><em>m</em></sub> and σ<sub><em>z</em></sub>: prior-month range width and inflation-adjusted
            company size in Setting 1; empty/constant in Setting 2):
          </p>

          <MathBlock label="Factored joint density p(m, w given X, S) equals p_M(m given m_hat, sigma_m, nu) times p_W(w given z_hat, sigma_z, p0_hat); expected value and variance of Student-t m and Hurdle Log-Normal w">
            <div className="math-stack">
              <div>
                <em>p</em>(<em>m</em>, <em>w</em> | <em>X</em>, <em>S</em>) ={' '}
                <em>p</em><sub><em>M</em></sub>(<em>m</em> | <em>m̂</em>, σ<sub><em>m</em></sub>, ν) ·{' '}
                <em>p</em><sub><em>W</em></sub>(<em>w</em> | <em>ẑ</em>, σ<sub><em>z</em></sub>, <em>p̂</em>₀)
                &nbsp;&nbsp;(sets Cov(<em>m</em>, <em>w</em> | <em>X</em>, <em>S</em>) = 0; keeps <em>P</em>(<em>H &lt; L</em>) = 0%)
              </div>
              <div>
                Midpoint <em>m</em> (Student-<em>t</em>, ν &gt; 2): &nbsp;
                E[<em>m</em> | <em>X</em>, <em>S</em>] = <em>m̂</em> &nbsp;&nbsp;|&nbsp;&nbsp;
                Var(<em>m</em> | <em>X</em>, <em>S</em>) = <Frac num="ν" den="ν − 2" /> σ<sub><em>m</em></sub><sup>2</sup>
                &nbsp;&nbsp;(fitted ν: {rawData.fittedTailParams.nuPooled2018.toFixed(2)} pooled /{' '}
                {rawData.fittedTailParams.nuUs2018.toFixed(2)} U.S. Dec 2018;{' '}
                {rawData.fittedTailParams.nuPooled2022.toFixed(2)} /{' '}
                {rawData.fittedTailParams.nuUs2022.toFixed(2)} Dec 2022)
              </div>
              <div>
                Width <em>w ≥ 0</em> (Hurdle Log-Normal, with 1/<em>w</em> factor on <em>w &gt; 0</em>): &nbsp;
                E[<em>w</em> | <em>X</em>, <em>S</em>] = (1 − <em>p̂</em>₀) e<sup><em>ẑ</em> + σ<sub><em>z</em></sub>²/2</sup>
                &nbsp;&nbsp;|&nbsp;&nbsp;
                Var(<em>w</em> | <em>X</em>, <em>S</em>) = (1 − <em>p̂</em>₀) e<sup>2<em>ẑ</em> + 2σ<sub><em>z</em></sub>²</sup> − (E[<em>w</em> | <em>X</em>, <em>S</em>])²
              </div>
            </div>
          </MathBlock>

          <p>
            <strong>Important distinction:</strong> treating (<em>m</em>, <em>w</em>) as conditionally independent sets
            their residual covariance to 0 inside the scoring model, <strong>while keeping monthly <em>H</em> and{' '}
            <em>L</em> strongly dependent</strong> (because <em>w ≥ 0</em> guarantees <em>H ≥ L</em>, so{' '}
            <em>P</em>(<em>H &lt; L</em>) = 0%). Because fitted ν lies between 2.71 and 3.26 (2 &lt; ν ≤ 4), both
            expected value and variance of <em>m</em> are finite, while theoretical excess kurtosis is infinite.
            Locked-test diagnostics under &ldquo;Results&rdquo; explicitly test whether conditional independence held
            in real post-2018 shocks (it did not for absolute shock sizes).
          </p>

          <p>
            <strong>How the AI fitted the parameters.</strong> Continuous parameters — each measure&apos;s multiplier
            mapped smoothly into (1, 5) via{' '}
            <span className="math-inline">1 + 4 / (1 + e<sup>−α</sup>)</span>, all hidden/output weights and biases,
            and two internal scale parameters — were fitted by quasi-Newton gradient descent (L-BFGS-B, up to 200
            iterations) minimizing the L2-regularized negative training log-likelihood (
            <GlossaryLink id="glossary-student-t">
              Student-<em>t</em>
            </GlossaryLink>{' '}
            for{' '}
            <em>m</em> plus log-normal for positive width <em>w &gt; 0</em> under conditional independence, with fitted
            ν and Jeffreys-smoothed <em>p̂</em>₀). Because the gate switches abruptly, its two cutoff parameters
            (two-sided tail searched over 5%, 20%, 30%; abnormal share searched over 15%, 20%, 30%, 50%) and L2 weight
            penalty (0.01, 0.1, 1.0) were chosen by inner purged time-block cross-validation strictly inside pre-cutoff
            training data. Residual forecast spreads (Setting 1 and Setting 2) were then calibrated strictly on
            out-of-fold inner residuals so uncertainty was not understated by in-sample fit errors.
          </p>

          <h3>How the AI Verified Distribution Appropriateness Before Locking (Pre-2019 Training Checks)</h3>
          <p>
            Before opening any locked test data, the AI compared candidate probability distributions on open pre-2019
            next-month training data ({rawData.preLockDistributionChecks.nRows.toLocaleString()} rows, purged time-block
            cross-validation). Calibration uses PAI&apos;s course terms: <strong>calibrated</strong>,{' '}
            <strong>underconfident</strong> (intervals hold too many points), or <strong>overconfident</strong>{' '}
            (intervals hold too few), summarized by the <strong>average gap</strong> in percentage points across nominal
            50%, 80%, 90%, and 95% intervals. Joachim locked the chosen distributions after reading these AI tables.
          </p>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Target</th>
                  <th>Candidate Distribution</th>
                  <th className="num">log₁₀ Score</th>
                  <th className="num">Δ vs. Ref</th>
                  <th>Calibration</th>
                  <th className="num">Avg. Gap</th>
                  <th className="num">50% / 95% Cov.</th>
                  <th>Status</th>
                  <th>Key Finding</th>
                </tr>
              </thead>
              <tbody>
                {[
                  ...rawData.preLockDistributionChecks.midpointM,
                  ...rawData.preLockDistributionChecks.widthW,
                  ...rawData.preLockDistributionChecks.jointMW,
                ].map(row => (
                  <tr
                    key={`${row.group}-${row.model}`}
                    className={row.status === 'Locked' ? 'highlight-row' : undefined}
                  >
                    <td>{row.group}</td>
                    <td>{row.model}</td>
                    <td className="num">{row.score.toFixed(4)}</td>
                    <td className="num">{row.deltaVsBase === 0 ? 'ref' : formatSigned(row.deltaVsBase, 4)}</td>
                    <td>
                      <span className={`badge ${row.verdict === 'calibrated' ? 'good' : 'warn'}`}>
                        {row.verdict}
                      </span>
                    </td>
                    <td className="num">{row.avgGapPp.toFixed(2)} pp</td>
                    <td className="num">
                      {row.cov50Pct.toFixed(1)}% / {row.cov95Pct.toFixed(1)}%
                    </td>
                    <td>
                      <span
                        className={`badge ${
                          row.status === 'Locked' ? 'navy' : row.status === 'Deferred' ? 'warn' : 'h1'
                        }`}
                      >
                        {row.status}
                      </span>
                    </td>
                    <td>{row.note}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            Reference row for Midpoint (<em>m</em>) is Normal; for Range Width (<em>w</em>) is Hurdle Log-Normal; for
            Joint (<em>m</em>, <em>w</em>) is Independent Normal × Hurdle Log-Normal. Shifted Log-Normal (<em>c</em> =
            0.0001) lost {rawData.preLockDistributionChecks.shiftedLn5pctZeroDelta.toFixed(4)} on positive ranges when
            5% zero-range months were injected, versus {rawData.preLockDistributionChecks.hurdleLn5pctZeroDelta.toFixed(4)}{' '}
            for Hurdle Log-Normal ({rawData.preLockDistributionChecks.shiftedLnDistortionRatio.toFixed(2)}× worse
            distortion).
          </p>

          <div className="info-panel warn-bg">
            <span className="sim-tag">Simulated illustrative example — not real company data</span>
            <h4>Try the Scale-Free Target Formula (m, w)</h4>
            <p>
              Adjust the made-up prices below to test scaling invariance (2× or 0.5× leaves both <em>m</em> and{' '}
              <em>w</em> unchanged), strict positivity (<em>L</em> = <em>A</em> · e<sup><em>m</em>−<em>w</em>/2</sup>{' '}
              &gt; 0), and <em>A</em>-cancellation (cycling a 10% swing at $50, $100, and $200 from prior close{' '}
              <em>A</em> = $100 keeps <em>w</em> = 0.0953 constant while raw spread jumps 4× from 0.0500 to 0.2000).
            </p>
            <div className="controls-bar" style={{background: '#ffffff'}}>
              <div className="slider-control">
                <label htmlFor="sim-a">Prior close A: ${simA.toFixed(0)}</label>
                <input
                  id="sim-a"
                  type="range"
                  min={10}
                  max={400}
                  step={1}
                  value={simA}
                  onChange={e => setSimA(Number(e.target.value))}
                />
              </div>
              <div className="slider-control">
                <label htmlFor="sim-h">Monthly high H: ${Math.max(simH, simL).toFixed(0)}</label>
                <input
                  id="sim-h"
                  type="range"
                  min={10}
                  max={500}
                  step={1}
                  value={Math.max(simH, simL)}
                  onChange={e => setSimH(Number(e.target.value))}
                />
              </div>
              <div className="slider-control">
                <label htmlFor="sim-l">Monthly low L: ${Math.min(simL, simH).toFixed(0)}</label>
                <input
                  id="sim-l"
                  type="range"
                  min={5}
                  max={400}
                  step={1}
                  value={Math.min(simL, simH)}
                  onChange={e => setSimL(Number(e.target.value))}
                />
              </div>
              <div className="btn-group" role="group" aria-label="Simulated target presets">
                <button type="button" className="pill-btn" onClick={doubleSimPrices}>
                  Double all prices (2×)
                </button>
                <button type="button" className="pill-btn" onClick={halveSimPrices}>
                  Halve all prices (0.5×)
                </button>
                <button type="button" className="pill-btn" onClick={cycleTenPctSwing}>
                  Cycle 10% swing ($50 / $100 / $200, A=$100)
                </button>
              </div>
            </div>
            <p style={{margin: '0 0 6px'}}>
              <strong>y<sub>high</sub>:</strong> {formatSigned(simTargets.yHigh, 4)} &nbsp;|&nbsp;{' '}
              <strong>y<sub>low</sub>:</strong> {formatSigned(simTargets.yLow, 4)} &nbsp;|&nbsp;{' '}
              <strong>Midpoint m:</strong> {formatSigned(simTargets.m, 4)} (center {simTargets.geomMeanRatio.toFixed(3)}×
              A) &nbsp;|&nbsp; <strong>Log-width w:</strong> {simTargets.w.toFixed(4)} (H/L ={' '}
              {simTargets.highLowRatio.toFixed(3)}×)
            </p>
            <p style={{margin: 0}}>
              <strong>Raw spread (H − L)/A:</strong> {simTargets.rawSpreadRatio.toFixed(4)} &nbsp;|&nbsp;{' '}
              <strong>Recovered H, L:</strong> ${simTargets.recoveredH.toFixed(2)}, ${simTargets.recoveredL.toFixed(2)}{' '}
              (always &gt; $0) &nbsp;|&nbsp; <strong>softsign(m / 0.10):</strong>{' '}
              {formatSigned(softsign(simTargets.m / 0.1), 3)}
            </p>
          </div>
          </AutoGlossary>
        </section>

        {/* SECTION 4: THE TEST */}
        <section id="test" className="section-card">
          <h2>The Test</h2>
          <AutoGlossary sectionId="test" sectionLabel="The Test">
          <p>
            To test whether any model generalizes across major shocks — COVID-19, the 2022 Russia–Ukraine War, the
            2023+ AI-era market shift, and the 2025 U.S.–Israel–Iran War — the main training window ended at{' '}
            <strong>December 2018</strong>. On December 20, 2026, Gemini 4 Neon froze <strong>20 trained models</strong>{' '}
            (10 model designs — Joachim&apos;s fixed-measure networks alongside AI-designed feature-selected neural,
            gated-linear, exponentially weighted ridge, and recurrent models — each fitted for same-month and
            next-month horizons) and <strong>{rawData.meta.frozenFilesChecked} pipeline program and parameter files</strong>{' '}
            using cryptographic SHA-256 hashes (unique digital fingerprints that detect any subsequent edit; currently{' '}
            {rawData.meta.frozenFilesChanged} changed).
          </p>
          <ul>
            <li>
              <strong>Primary locked test (fixed before scoring):</strong> Next-month predictions from January 2019 to
              October 2026 on locked test-side companies (233 Taiwan + 15 U.S. = 248 companies, 20,078 company-month
              pairs, 94 months) using models frozen on data through December 2018. Under inverse-probability weighting,
              the 15 U.S. companies carry <strong>75.9% of total weight</strong>. The sample therefore behaves like
              roughly 25 equally weighted companies: its <strong>Kish effective company count</strong> (a standard
              weighting formula proposed by Gemini 4 Neon equal to (Σw)² / Σw² across company weights) is{' '}
              <strong>24.86</strong> — below the pre-set minimum of 30 required to generalize to the &ldquo;frame&rdquo;
              (the whole target population of listed operating companies). Every locked-test result therefore describes
              this sample and carries the label <strong>&ldquo;not established for the frame.&rdquo;</strong>
            </li>
            <li>
              <strong>Sequential December 2022 re-fit round:</strong> Only after every December 2018 model had been
              scored on both 2019–2026 and the 2023–2026 slice alone were training-side months from January 2019 through
              December 2022 opened to fit 20 separate copies in isolated folders. Both unmodified 2018 models and
              re-fitted 2022 models were then scored head-to-head on identical January 2023–October 2026 locked-test
              rows (235 companies, 46 months).
            </li>
            <li>
              <strong>Powered training-side post-cutoff checks:</strong> Alongside locked-test companies, frozen models
              were evaluated on post-cutoff months of training-side companies, which do clear the 30-company threshold:
              179 companies in 2019–2026 (Kish effective count <strong>51.30</strong>, &ldquo;established&rdquo;), 174
              pooled companies in 2023–2026 (47.88), and 33 U.S.-only companies in 2023–2026 (31.18).
            </li>
          </ul>

          <h3>How the Test Separates Selected Measures From Outside Factors</h3>
          <p>
            Because Joachim emphasized that changing both inputs and model architecture at once confounds attribution,
            the AI structured six controls so score differences could be traced to selected measures versus outside
            factors wherever possible:
          </p>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Control Design</th>
                  <th>What Is Held Fixed</th>
                  <th>What Varies</th>
                  <th>What Difference Measures (and Limit)</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Frozen-network counterfactuals</td>
                  <td>Exact weights, gate cutoffs, spreads, and evaluation rows</td>
                  <td>
                    Actual 8 measures vs.{' '}
                    <GlossaryLink id="glossary-neutral-baseline">neutral baseline 0</GlossaryLink> (standardized 0, not
                    raw 0; all or one at a time)
                  </td>
                  <td>Direct contribution of the measures inside that frozen fit (Setting 1: −0.0108 vs. baseline)</td>
                </tr>
                <tr>
                  <td>Same-architecture feature swap</td>
                  <td>Identical 128-neuron tanh network, fitting rule, and rows</td>
                  <td>AI-selected non-price inputs vs. AI-selected inputs incl. past price range</td>
                  <td>Pure effect of past-price inputs (primary locked test: 0.4426 → 0.6202, <strong>+0.1775</strong> ≈ 1.505× density)</td>
                </tr>
                <tr>
                  <td>Multi-architecture comparison</td>
                  <td>Identical rows, scoring likelihood, and spread heads</td>
                  <td>Architecture (tanh NN, Gated Linear, Weighted Ridge, Recurrent GRU)</td>
                  <td>Separates model design from input information across identical data</td>
                </tr>
                <tr>
                  <td>Setting 1 vs. Setting 2 spread heads</td>
                  <td>Exact frozen mean/width predictions (<em>m̂</em>, <em>ẑ</em>)</td>
                  <td>Spread conditioned on past range &amp; size vs. constant spread</td>
                  <td>Isolates spread-width calibration from input skill (exposed Setting 2&apos;s +0.0132 illusion)</td>
                </tr>
                <tr>
                  <td>Anti-leakage &amp; 7 time-shifted placebos</td>
                  <td>No country/exchange flags; economy measures standardized within economy</td>
                  <td>Real measure dates vs. shifted 12–84 months</td>
                  <td>Guards against jurisdiction shortcuts and chance timing alignment (19–20/94 beat all 7 vs. 11.8 chance)</td>
                </tr>
                <tr>
                  <td>Sequential cutoffs &amp; powered check</td>
                  <td>Identical model designs &amp; post-2022 rows</td>
                  <td>Frozen Dec 2018 vs. isolated Dec 2022 re-fit; locked vs. powered pool</td>
                  <td>Separates regime drift and small-sample variance from model design</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            <strong>Honest attribution caveat:</strong> Counterfactuals apply strictly to the frozen trained network and
            weights. In U.S. feature-selected models that combined 1–3 of Joachim&apos;s company ratios with prior-month
            price range, saved model-level scores alone cannot separate how much came from the ratios versus past price
            range.
          </p>
          </AutoGlossary>
        </section>

        {/* SECTION 5: RESULTS */}
        <section id="results" className="section-card">
          <h2>
            <FaChartBar aria-hidden="true" style={{marginRight: 8}} />
            Results
          </h2>
          <AutoGlossary sectionId="results" sectionLabel="Results">
          <p>
            After Joachim prompted the AI for a scoring method, the AI decided on the factored, conditionally
            independent{' '}
            <GlossaryLink id="glossary-student-t">
              Student-<em>t</em>
            </GlossaryLink>{' '}
            (<em>m</em>) × Hurdle Log-Normal (<em>w</em>) density defined under
            &ldquo;The Model&rdquo; and computed every figure below strictly from saved locked-test files. The{' '}
            <strong>score</strong> is the company-weighted mean base-10 logarithm (log₁₀) of the probability density
            assigned to observed (<em>m</em>, <em>w</em>); higher is better, and a gain Δ means 10<sup>Δ</sup>× higher
            geometric-mean probability density per company-month. Residual spreads come from two settings:
          </p>
          <ul>
            <li>
              <strong>Setting 1 (primary):</strong> Forecast spread depends on prior-month range width and
              inflation-adjusted company size, testing what economic and business measures add once those two are known.
            </li>
            <li>
              <strong>Setting 2 (no-price spread):</strong> Constant forecast spread using zero price information
              anywhere.
            </li>
          </ul>
          <p>
            Baseline predictions were constructed in two ways: (1) a{' '}
            <strong>constant-centre reference</strong> that takes no predictor inputs and outputs a single constant
            centre fitted from training data, paired with each setting&apos;s spread; and (2){' '}
            <strong>frozen-network counterfactuals</strong> holding exact frozen weights, gate cutoffs, and spreads
            unchanged while replacing either all 8 fixed measures (<em>all-at-baseline</em>) or one measure at a time
            (<em>one-at-baseline</em>) with the neutral training centre 0 (standardized 0, not raw 0) and missingness
            flag 0.
          </p>

          <h3>Interactive Model Comparison (Gain over Constant-Centre Reference)</h3>
          <div className="controls-bar">
            <div className="btn-group" role="group" aria-label="Evaluation sample">
              <span className="group-label">Sample:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={lbPool === 'lockedPrimary2019'}
                onClick={() => setLbPool('lockedPrimary2019')}
              >
                Locked Test (248 cos, Kish 24.86)
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={lbPool === 'trainCheck2019'}
                onClick={() => setLbPool('trainCheck2019')}
              >
                Training-Side Check (179 cos, Kish 51.30)
              </button>
            </div>
            <div className="btn-group" role="group" aria-label="Spread setting for leaderboard">
              <span className="group-label">Setting:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={lbSetting === 'setting1'}
                onClick={() => setLbSetting('setting1')}
              >
                Setting 1
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={lbSetting === 'setting2'}
                onClick={() => setLbSetting('setting2')}
              >
                Setting 2
              </button>
            </div>
          </div>

          <p className="chart-caption">
            <strong>{activeLeaderboardTitle}</strong> — {SETTING_DESC[lbSetting]}. Reference score:{' '}
            <strong>{activeLeaderboard.refScore.toFixed(4)}</strong> | {activeLeaderboard.nPairs.toLocaleString()}{' '}
            company-month pairs ({activeLeaderboard.nTaiwan} Taiwan, {activeLeaderboard.nUs} U.S.; Kish{' '}
            {activeLeaderboard.kishN.toFixed(2)}, &ldquo;{activeLeaderboard.frameLabel}&rdquo;).
          </p>

          <div
            className="chart-box"
            role="img"
            aria-label={`Horizontal bar chart showing log10 score gain over the constant-centre reference for 6 pooled models on ${activeLeaderboardTitle} under ${lbSetting === 'setting1' ? 'Setting 1' : 'Setting 2'}.`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={activeLeaderboard.entries}
                layout="vertical"
                margin={{top: 10, right: 32, bottom: 16, left: 225}}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#d9e2ec" />
                <XAxis
                  type="number"
                  domain={[-0.22, 0.18]}
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Gain over reference (log₁₀ density)', position: 'insideBottom', offset: -8, fontSize: 16, fill: '#172230'}}
                />
                <YAxis type="category" dataKey="shortName" width={218} tick={{fontSize: 16, fill: '#172230'}} />
                <ReferenceLine x={0} stroke="#172230" strokeWidth={2} />
                <Tooltip
                  contentStyle={{fontSize: 16, borderRadius: 8, borderColor: '#163a5f'}}
                  formatter={(value: unknown) => [formatSigned(Number(value), 4), 'Gain (log₁₀)']}
                />
                <Bar dataKey="gain" radius={[0, 4, 4, 0]}>
                  {activeLeaderboard.entries.map(entry => (
                    <Cell
                      key={entry.name}
                      fill={entry.isStudentFixed ? '#8c1515' : entry.gain >= 0 ? '#0f6d4c' : '#52606d'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="chart-caption">
            Crimson marks the student&apos;s fixed-8 neural network; green marks positive gain over reference; slate
            marks non-fixed models below reference. All past-price models beat the zero-price models cleanly in Setting 1.
          </p>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Past Prices?</th>
                  <th className="num">Score</th>
                  <th className="num">Gain (Δ)</th>
                  <th className="num">95% Interval</th>
                  <th className="num">Density ×</th>
                  <th className="num">
                    {lbSetting === 'setting1' ? (
                      <>
                        Δm / Δw (vs.{' '}
                        <GlossaryLink id="glossary-constant-centre-reference">Ref</GlossaryLink>)
                      </>
                    ) : (
                      'm Score / w Score'
                    )}
                  </th>
                </tr>
              </thead>
              <tbody>
                {activeLeaderboard.entries.map(e => (
                  <tr key={e.name} className={e.isStudentFixed ? 'highlight-row' : undefined}>
                    <td>
                      {e.name} ({e.featureCount} inputs, {e.nParams.toLocaleString()} params)
                    </td>
                    <td>{e.usesPastPrices ? <span className="badge navy">Yes</span> : 'No'}</td>
                    <td className="num">{e.score.toFixed(4)}</td>
                    <td className="num">{formatSigned(e.gain, 4)}</td>
                    <td className="num">
                      [{formatSigned(e.ci95Low, 3)}, {formatSigned(e.ci95High, 3)}]
                    </td>
                    <td className="num">{e.densityFactor.toFixed(3)}×</td>
                    <td className="num">
                      {lbSetting === 'setting1' && e.gainM !== null && e.gainW !== null
                        ? `${formatSigned(e.gainM, 4)} / ${formatSigned(e.gainW, 4)}`
                        : `${e.scoreM.toFixed(4)} / ${e.scoreW.toFixed(4)}`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            {lbSetting === 'setting1'
              ? 'In Setting 1, Δm + Δw equals Gain (Δ) up to rounding; nearly all positive gain came from range width w rather than midpoint m.'
              : 'In Setting 2, the saved constant-centre reference is a single combined total score, so this column displays exact component scores (m Score + w Score = Total Score) rather than gains.'}
          </p>

          <h3>Locked-Test Distribution &amp; Predictability Audit ({activeLeaderboardTitle})</h3>
          <p>
            To verify whether the scoring distribution&apos;s assumptions held out of sample — and whether models
            predicted stock <em>direction</em> (<em>m</em>) or just <em>volatility</em> (<em>w</em>) — the AI audited
            directional ranking (ROC-AUC, where 0.50 is chance; Brier skill score, where 0 or below means no gain over
            average rate), 95% interval calibration, and residual error dependence between midpoint (<em>r</em>
            <sub><em>m</em></sub>) and log-width (<em>r</em><sub><em>z</em></sub>). Switching Sample or Setting above
            updates this table live.
          </p>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th className="num">m &gt; 0 AUC / BSS</th>
                  <th className="num">95% Cov. m / w</th>
                  <th className="num">95% Avg. Gap</th>
                  <th className="num">Signed r (dCor)</th>
                  <th className="num">
                    |<em>r</em><sub><em>m</em></sub>| vs. <em>r</em><sub><em>z</em></sub> r (dCor)
                  </th>
                  <th>Cond. Indep. Check</th>
                </tr>
              </thead>
              <tbody>
                {activeLeaderboard.entries.map(e => (
                  <tr key={`audit-${e.name}`} className={e.isStudentFixed ? 'highlight-row' : undefined}>
                    <td>{e.shortName}</td>
                    <td className="num">
                      {e.directionAuc.toFixed(4)} / {formatSigned(e.directionBss, 4)}
                    </td>
                    <td className="num">
                      {e.m95Pct.toFixed(2)}% / {e.w95Pct.toFixed(2)}%
                    </td>
                    <td className="num">{e.calErr95Pct.toFixed(2)} pp</td>
                    <td className="num">
                      {formatSigned(e.rSigned, 3)} ({e.dcorSigned.toFixed(3)})
                    </td>
                    <td className="num">
                      {formatSigned(e.rAbs, 3)} ({e.dcorAbs.toFixed(3)})
                    </td>
                    <td>
                      <span className="badge h1">
                        Violated (|<em>r</em><sub><em>m</em></sub>|)
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            <strong>Key empirical finding:</strong> On the primary locked test (Setting 1), pooled 95%{' '}
            <em>m</em>-coverage stayed well <strong>calibrated</strong> (94.96%–95.86%), whereas Hurdle Log-Normal{' '}
            <em>w</em>-coverage ran mildly <strong>overconfident</strong> (90.46%–94.30%), echoing the pre-2019
            heavier-tailed width check (+0.0081). Strict conditional independence was <strong>contradicted</strong> for
            shock magnitudes: signed residual correlation stayed near zero (+0.003 to +0.047 pooled; −0.123 to −0.148
            U.S.-only, consistent with wider ranges on price drops), yet absolute midpoint error |<em>r</em>
            <sub><em>m</em></sub>| and log-width error <em>r</em><sub><em>z</em></sub> remained strongly coupled
            (Pearson +0.587 to +0.649, distance correlation 0.622 to 0.687) due to price-path geometry and unpredicted
            within-month volatility shocks.
          </p>

          <div className="info-panel accent-bg">
            <h4>Why Setting 2&apos;s Small +0.0132 Edge Did Not Come From the 8 Measures</h4>
            <p>
              Holding the exact frozen fixed-8 network constant and replacing all 8 actual measures with neutral
              training baselines <strong>raised</strong> the score in both settings: Setting 1 scored{' '}
              <strong>0.5165</strong> with actual measures vs. <strong>0.5272</strong> at baseline (<strong>−0.0108</strong>);
              Setting 2 scored <strong>0.5259</strong> with actual measures vs. <strong>0.5338</strong> at baseline (
              <strong>−0.0080</strong>). The small Setting 2 advantage over the constant-centre reference (0.5259 vs. 0.5127,
              +0.0132) came solely from the network&apos;s wider calibrated log-width spread (<strong>0.696 vs. 0.652</strong>),
              not from information inside the 8 measures. On the December 2022 next-month re-fit, fixed-8 collapsed to a
              constant predictor (as did the December 2018 next-month U.S.-14 fit). The 3 active U.S.-only 14-measure
              fits (+0.0009 vs. Setting 1 reference / +0.0481 vs. baseline on 2019–2026 same-month locked; +0.0358 /
              +0.0601 on 2023–2026 next-month locked; +0.0176 / +0.0392 on powered training-side) still trailed
              past-price models.
            </p>
          </div>

          <h3>Primary 94-Month Failure-Month Counts for Joachim&apos;s Fixed-8 Network</h3>
          <ul className="compact-list">
            <li>
              <strong>All 8 measures vs. baselines (one-sided p &lt; 0.05):</strong> informative in{' '}
              <strong>10/94 (10.6%)</strong> [Setting 1] and <strong>11/94 (11.7%)</strong> [Setting 2]; not proven
              informative in <strong>84/94 (89.4%)</strong> and <strong>83/94 (88.3%)</strong>.
            </li>
            <li>
              <strong>All 8 measures vs. baselines (Benjamini–Hochberg 5% control):</strong> informative in{' '}
              <strong>2/94 (2.1%)</strong>; failing in <strong>92/94 (97.9%)</strong> in both settings.
            </li>
            <li>
              <strong>All 8 measures vs. baselines (any positive difference, no test):</strong> positive in{' '}
              <strong>41/94 (43.6%)</strong> [Setting 1] and <strong>38/94 (40.4%)</strong> [Setting 2]; non-positive
              in <strong>53/94 (56.4%)</strong> and <strong>56/94 (59.6%)</strong>.
            </li>
            <li>
              <strong>Model vs. constant-centre reference:</strong> above reference in <strong>21/94 (22.3%)</strong>{' '}
              [Setting 1] and <strong>50/94 (53.2%)</strong> [Setting 2]; below reference in{' '}
              <strong>73/94 (77.7%)</strong> and <strong>44/94 (46.8%)</strong> (Figure 2).
            </li>
            <li>
              <strong>Any single measure vs. baseline (Benjamini–Hochberg 5% across months × 8 measures):</strong>{' '}
              informative in <strong>21/94 (22.3%)</strong> [Setting 1] and <strong>51/94 (54.3%)</strong> [Setting 2];
              failing in <strong>73/94 (77.7%)</strong> and <strong>43/94 (45.7%)</strong>. Without adjustment,
              correlated testing inflates apparent hits (even the collapsed constant-predictor U.S.-14 fit hit 64/94
              and 68/94 unadjusted before dropping to 0/94 after BH 5%).
            </li>
          </ul>

          <h3>Interactive 94-Month Timeline: Fixed-8 Minus Reference</h3>
          <div className="controls-bar">
            <div className="btn-group" role="group" aria-label="Spread setting for 94-month timeline">
              <span className="group-label">Setting:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={monthlySetting === 'setting1'}
                onClick={() => setMonthlySetting('setting1')}
              >
                Setting 1 (73/94 below zero)
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={monthlySetting === 'setting2'}
                onClick={() => setMonthlySetting('setting2')}
              >
                Setting 2 (44/94 below zero)
              </button>
            </div>
            <span className="badge h1">
              {monthlyBelowCount} / {rawData.monthlyFixed8.length} months below reference (
              {((monthlyBelowCount / rawData.monthlyFixed8.length) * 100).toFixed(1)}%)
            </span>
          </div>

          <div
            className="chart-box"
            role="img"
            aria-label={`Monthly bar chart from January 2019 to October 2026 showing student fixed-8 network gain minus constant-centre reference under ${monthlySetting === 'setting1' ? 'Setting 1 (73 of 94 months below zero)' : 'Setting 2 (44 of 94 months below zero)'}.`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rawData.monthlyFixed8} margin={{top: 10, right: 24, bottom: 34, left: 24}}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d9e2ec" />
                <XAxis
                  dataKey="month"
                  interval={11}
                  padding={{left: 20}}
                  tickMargin={8}
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Month (Jan 2019 – Oct 2026)', position: 'insideBottom', offset: -22, fontSize: 16, fill: '#172230'}}
                />
                <YAxis
                  tickMargin={8}
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Gain (log₁₀)', angle: -90, position: 'insideLeft', offset: -8, style: {textAnchor: 'middle'}, fontSize: 16, fill: '#172230'}}
                />
                <ReferenceLine y={0} stroke="#172230" strokeWidth={2} />
                <Tooltip
                  contentStyle={{fontSize: 16, borderRadius: 8, borderColor: '#163a5f'}}
                  formatter={(value: unknown) => [formatSigned(Number(value), 4), 'Monthly gain']}
                />
                <Bar dataKey={monthlySetting === 'setting1' ? 'gainSetting1' : 'gainSetting2'}>
                  {rawData.monthlyFixed8.map(item => {
                    const val = monthlySetting === 'setting1' ? item.gainSetting1 : item.gainSetting2;
                    return <Cell key={item.month} fill={val >= 0 ? '#0f6d4c' : '#8c1515'} />;
                  })}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          <h3>Analytical Partial Derivatives vs. Actual Single-Measure Gain (Weeks 3 &amp; 5 Complement)</h3>
          <p>
            After Joachim prompted this check based on Week 3&apos;s log-likelihood score and Week 5&apos;s
            neural-network chain rule, the AI computed exact analytical partial derivatives of each company-month&apos;s
            log₁₀ score with respect to each standardized input (verified against central finite differences to better
            than 0.000001 on non-switching rows across all 6 active frozen fits). Because the chain rule multiplies
            prediction sensitivity by the upstream error gradient, large derivatives often flag{' '}
            <strong>error levers</strong> rather than helpful predictors.
          </p>
          <div className="controls-bar">
            <div className="btn-group" role="group" aria-label="Sample for derivative inspection">
              <span className="group-label">Sample:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={derivPool === 'lockedPrimary2019'}
                onClick={() => setDerivPool('lockedPrimary2019')}
              >
                Locked Test (248 cos)
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={derivPool === 'trainCheck2019'}
                onClick={() => setDerivPool('trainCheck2019')}
              >
                Training-Side Check (179 cos)
              </button>
            </div>
            <div className="btn-group" role="group" aria-label="Setting for derivative inspection">
              <span className="group-label">Setting:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={derivSetting === 'setting1'}
                onClick={() => setDerivSetting('setting1')}
              >
                Setting 1
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={derivSetting === 'setting2'}
                onClick={() => setDerivSetting('setting2')}
              >
                Setting 2
              </button>
            </div>
            <span className="badge warn">
              Rank corr. (|derivative| vs. actual gain): {formatSigned(activeDeriv.spearmanDerivVsGain, 3)}
            </span>
          </div>

          <div
            className="chart-box tall"
            role="img"
            aria-label={`Bar chart comparing mean absolute derivative of score against actual single-measure score gain across the 8 fixed measures on ${derivPool === 'lockedPrimary2019' ? 'the primary locked test' : 'the powered training-side check'} under ${derivSetting === 'setting1' ? 'Setting 1' : 'Setting 2'}.`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={activeDeriv.measures}
                layout="vertical"
                margin={{top: 10, right: 24, bottom: 20, left: 265}}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#d9e2ec" />
                <XAxis
                  type="number"
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Value (log₁₀ scale)', position: 'insideBottom', offset: -10, fontSize: 16, fill: '#172230'}}
                />
                <YAxis type="category" dataKey="measure" width={258} tick={{fontSize: 16, fill: '#172230'}} />
                <ReferenceLine x={0} stroke="#172230" strokeWidth={2} />
                <Tooltip contentStyle={{fontSize: 16, borderRadius: 8, borderColor: '#163a5f'}} />
                <Legend wrapperStyle={{fontSize: 16, paddingTop: 12}} />
                <Bar dataKey="meanAbsDeriv" name="Mean |∂Score/∂z|" fill="#163a5f" />
                <Bar dataKey="counterfactualDelta" name="Actual gain vs. baseline" fill="#8c1515" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Fixed Measure</th>
                  <th className="num">Mean |∂Score/∂z|</th>
                  <th className="num">Mean Signed ∂</th>
                  <th className="num">Months #1 |∂|</th>
                  <th className="num">Gain vs. Baseline</th>
                  <th className="num">Months &gt; 0</th>
                  <th className="num">p &lt; 0.05 / BH 5%</th>
                </tr>
              </thead>
              <tbody>
                {activeDeriv.measures.map(m => (
                  <tr key={m.measure} className={m.measure.startsWith('Gov. Gross Debt') ? 'highlight-row' : undefined}>
                    <td>{m.measure}</td>
                    <td className="num">{m.meanAbsDeriv.toFixed(4)}</td>
                    <td className="num">{formatSigned(m.meanSignedDeriv, 4)}</td>
                    <td className="num">
                      {m.monthsRank1}/{m.countedMonths}
                    </td>
                    <td className="num">{formatSigned(m.counterfactualDelta, 4)}</td>
                    <td className="num">
                      {m.monthsPositive}/{m.countedMonths}
                    </td>
                    <td className="num">
                      {m.monthsP05} / {m.monthsBh5}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            By contrast, across the 3 active U.S.-only 14-measure fits, <strong>operating margin</strong> held the
            largest derivative magnitude in{' '}
            {rawData.derivativesFixed8.us14OperatingMarginContrast
              .map(r => `${r.rank1Setting1}/${r.countedMonths}`)
              .join(', ')}{' '}
            months (Setting 1) and contributed positively (
            {rawData.derivativesFixed8.us14OperatingMarginContrast
              .map(r => formatSigned(r.gainSetting1, 4))
              .join(', ')}
            ; Spearman +0.090 to +0.543 in Setting 1, +0.068 to +0.560 across both settings).
          </p>

          <h3>Saved Stage 6 Static Figures</h3>
          <div className="two-col">
            <figure className="figure-block">
              <img
                src={fig1Gain}
                alt="Saved Stage 6 Figure 1 showing gain over the constant-centre reference with widened 95 percent intervals for all 6 pooled models on the primary locked test under Setting 1 (left) and Setting 2 (right)."
              />
              <figcaption>
                <strong>Figure 1.</strong> Gain over the constant-centre reference on the primary locked test (left: Setting
                1; right: Setting 2), in log₁₀ probability density per company-month with widened 95% intervals.
                Past-price models (triangles) sit cleanly above zero; the fixed-8 network (circle) sits at −0.044
                (Setting 1) and +0.013 (Setting 2), both spanning zero.
              </figcaption>
            </figure>
            <figure className="figure-block">
              <img
                src={fig2Monthly}
                alt="Saved Stage 6 Figure 2 showing monthly gain of the fixed-8 neural network minus the constant-centre reference across all 94 months from January 2019 to October 2026 under Setting 1 (top, 73 below zero) and Setting 2 (bottom, 44 below zero)."
              />
              <figcaption>
                <strong>Figure 2.</strong> Monthly gain of the fixed-8 network minus each reference (top: Setting 1;
                bottom: Setting 2). Bars below zero mark months below reference: 73/94 (77.7%) in Setting 1 and 44/94
                (46.8%) in Setting 2.
              </figcaption>
            </figure>
          </div>
          </AutoGlossary>
        </section>

        {/* SECTION 6: HOW SURE ARE YOU? */}
        <section id="confidence" className="section-card">
          <h2>
            <FaBalanceScale aria-hidden="true" style={{marginRight: 8}} />
            How Sure Are You?
          </h2>
          <AutoGlossary sectionId="confidence" sectionLabel="How Sure Are You?">
          <p>
            Joachim concluded that his starting guess was wrong for monthly price predictions (longer or more fluid
            buy/sell horizons remain outside this project&apos;s scope). His guess defines two mutually exclusive,
            exhaustive hypotheses on the true failure-month share <em>p</em>
            <sub>fail</sub>: <strong>H₀: p<sub>fail</sub> ≤ 10%</strong> versus{' '}
            <strong>H₁: p<sub>fail</sub> &gt; 10%</strong>, with P(H₀ | data) + P(H₁ | data) = 100%.
          </p>
          <p>
            After Joachim prompted the AI for a relative-likelihood comparison of H₀ and H₁, the AI evaluated the exact
            observed 94-month binary failure sequences using an <strong>exact stationary 2-state Markov chain</strong>{' '}
            with long-run failure share <em>p</em> and positive persistence ρ ∈ [0, 1). Allowing ρ &gt; 0 lets a sticky
            H₀ chain generate long unbroken failure spells — giving H₀ a far stronger chance than an independent-month
            test. Three relative-likelihood ratios bracket the evidence: (1) the{' '}
            <strong>composite Bayes factor</strong> (averaging over p | H₀ ~ Uniform(0, 0.10), p | H₁ ~ Uniform(0.10,
            1), and ρ ~ Uniform(0, 1)); (2) the <strong>hardest-case boundary ratio</strong> (fixing H₀ at p = 10%
            while integrating over ρ); and (3) the prior-free <strong>Week 3 profile ratio</strong> (max<sub>H₁</sub> L
            / max<sub>H₀</sub> L). Alongside these, an autocorrelation-adjusted exact binomial test discounts month
            counts via n<sub>eff</sub> = max(2, n(1 − r₁)/(1 + r₁)) at p₀ = 10%.
          </p>

          <h3>Interactive Bayes &amp; Exact Markov Likelihood Explorer</h3>
          <div className="controls-bar">
            <div style={{flex: '1 1 300px'}}>
              <label htmlFor="hyp-def" className="group-label" style={{display: 'block', marginBottom: 4}}>
                Failure-month definition (94 primary months):
              </label>
              <select
                id="hyp-def"
                className="ui-select"
                value={hypDefId}
                onChange={e => setHypDefId(e.target.value)}
                style={{width: '100%'}}
              >
                {rawData.hypothesisPrimary12
                  .filter(r => r.settingKey === 'setting1')
                  .map(r => (
                    <option key={r.defId} value={r.defId}>
                      {r.label}
                      {r.valid ? '' : ' [TRAP]'}
                    </option>
                  ))}
              </select>
            </div>
            <div className="btn-group" role="group" aria-label="Setting for hypothesis explorer">
              <span className="group-label">Setting:</span>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={hypSetting === 'setting1'}
                onClick={() => setHypSetting('setting1')}
              >
                Setting 1
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={hypSetting === 'setting2'}
                onClick={() => setHypSetting('setting2')}
              >
                Setting 2
              </button>
            </div>
          </div>

          <div className="controls-bar">
            <div className="slider-control">
              <label htmlFor="prior-h0">
                Prior belief in H₀ (p<sub>fail</sub> ≤ 10%): <strong>{priorH0Pct}%</strong> pro-H₀ vs.{' '}
                <strong>{(100 - priorH0Pct).toFixed(priorH0Pct % 1 === 0 ? 0 : 1)}%</strong> pro-H₁
              </label>
              <input
                id="prior-h0"
                type="range"
                min={1}
                max={99}
                step={1}
                value={priorH0Pct}
                onChange={e => setPriorH0Pct(Number(e.target.value))}
              />
            </div>
            <div className="btn-group" role="group" aria-label="Quick prior presets">
              <button
                type="button"
                className="pill-btn"
                aria-pressed={priorH0Pct === 50}
                onClick={() => setPriorH0Pct(50)}
              >
                50 / 50 neutral
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={priorH0Pct === 90}
                onClick={() => setPriorH0Pct(90)}
              >
                90% pro-H₀
              </button>
              <button
                type="button"
                className="pill-btn"
                aria-pressed={priorH0Pct === 99}
                onClick={() => setPriorH0Pct(99)}
              >
                99% skeptical pro-H₀
              </button>
            </div>
          </div>

          {!selectedHypRow.valid && (
            <div className="info-panel warn-bg" style={{marginBottom: 14}}>
              <strong>Why this unadjusted single-measure row is flagged as a false-positive trap:</strong> Testing 8
              correlated measures per month with no multiple-testing adjustment inflates false hits severely — even the
              collapsed <em>constant-predictor</em> U.S.-only 14-measure network produced 64/94 (Setting 1) and 68/94
              (Setting 2) unadjusted single-measure &ldquo;hits&rdquo; before collapsing to 0/94 under Benjamini–Hochberg
              5% control.
            </div>
          )}

          <div className="posterior-grid">
            <div className={`posterior-box ${compPosterior.postH1 >= 0.5 ? 'h1-win' : 'h0-win'}`}>
              <h4 style={{margin: '0 0 6px'}}>Composite Markov Bayes Posterior</h4>
              <p style={{margin: '0 0 6px'}}>
                Failure count: <strong>{selectedHypRow.kFail} / 94</strong> (
                {(selectedHypRow.shareFail * 100).toFixed(1)}%) &nbsp;|&nbsp; log₁₀ BF₁₀:{' '}
                <strong>{formatSigned(selectedHypRow.markov.log10Bf10, 2)}</strong> (
                {formatOddsFromLog10(selectedHypRow.markov.log10Bf10)})
              </p>
              <div className="prob-bar-track" aria-hidden="true">
                <div className="prob-bar-h1" style={{width: `${(compPosterior.postH1 * 100).toFixed(2)}%`}} />
                <div className="prob-bar-h0" style={{width: `${(compPosterior.postH0 * 100).toFixed(2)}%`}} />
              </div>
              <p style={{margin: 0}}>
                <strong>P(H₁ | data): {formatPosteriorPct(compPosterior.postH1, compPosterior.log10PostOdds10)}</strong>{' '}
                &nbsp;|&nbsp;{' '}
                <strong>P(H₀ | data): {formatPosteriorPct(compPosterior.postH0, -compPosterior.log10PostOdds10)}</strong>
              </p>
            </div>

            <div className={`posterior-box ${bndPosterior.postH1 >= 0.5 ? 'h1-win' : 'h0-win'}`}>
              <h4 style={{margin: '0 0 6px'}}>Hardest-Case Boundary (p = 10%) Markov</h4>
              <p style={{margin: '0 0 6px'}}>
                Week 3 profile log₁₀ LR: <strong>{formatSigned(selectedHypRow.markov.log10Lr, 2)}</strong>{' '}
                &nbsp;|&nbsp; Boundary log₁₀ BF₁₀:{' '}
                <strong>{formatSigned(selectedHypRow.markov.log10Bf10Bnd, 2)}</strong> (
                {formatOddsFromLog10(selectedHypRow.markov.log10Bf10Bnd)})
              </p>
              <div className="prob-bar-track" aria-hidden="true">
                <div className="prob-bar-h1" style={{width: `${(bndPosterior.postH1 * 100).toFixed(2)}%`}} />
                <div className="prob-bar-h0" style={{width: `${(bndPosterior.postH0 * 100).toFixed(2)}%`}} />
              </div>
              <p style={{margin: 0}}>
                <strong>P(H₁ | data): {formatPosteriorPct(bndPosterior.postH1, bndPosterior.log10PostOdds10)}</strong>{' '}
                &nbsp;|&nbsp;{' '}
                <strong>P(H₀ | data): {formatPosteriorPct(bndPosterior.postH0, -bndPosterior.log10PostOdds10)}</strong>
              </p>
            </div>
          </div>

          <div className="controls-bar">
            <div className="slider-control">
              <label htmlFor="guess-p">
                Test any parameter guess for failure share <em>p</em>:{' '}
                <strong>{Math.round(guessP * 100)}%</strong> → profile log₁₀ score{' '}
                <strong>{markovAtGuess.log10Lik.toFixed(2)}</strong> (best persistence ρ ={' '}
                {markovAtGuess.bestRho.toFixed(2)}; gap vs. peak:{' '}
                <strong>{formatSigned(markovAtGuess.log10Lik - markovBestPoint.log10Lik, 2)}</strong>)
              </label>
              <input
                id="guess-p"
                type="range"
                min={0.02}
                max={0.98}
                step={0.02}
                value={guessP}
                onChange={e => setGuessP(Number(e.target.value))}
              />
            </div>
            <span className="badge navy">
              AR(1) lag-1 r₁ = {selectedHypRow.r1Raw.toFixed(3)} · 6-mo bootstrap P(p &gt; 10%) ={' '}
              {(selectedHypRow.bootstrap6.pBootGtP0 * 100).toFixed(1)}%
            </span>
          </div>

          <div
            className="chart-box"
            role="img"
            aria-label={`Line chart of the exact stationary 2-state Markov profile log10 likelihood across failure-share parameter p from 2% to 98% for ${selectedHypRow.label} under ${selectedHypRow.setting}. Peak occurs near ${Math.round(markovBestPoint.p * 100)}%.`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={markovCurve} margin={{top: 38, right: 24, bottom: 28, left: 24}}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d9e2ec" />
                <XAxis
                  dataKey="p"
                  type="number"
                  domain={[0, 1]}
                  ticks={[0.1, 0.25, 0.5, 0.75, 0.9]}
                  tickFormatter={v => `${Math.round(Number(v) * 100)}%`}
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Failure-month share parameter p', position: 'insideBottom', offset: -16, fontSize: 16, fill: '#172230'}}
                />
                <YAxis
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Profile log₁₀ L(p)', angle: -90, position: 'insideLeft', style: {textAnchor: 'middle'}, fontSize: 16, fill: '#172230'}}
                />
                <ReferenceLine
                  x={0.1}
                  stroke="#0f6d4c"
                  strokeWidth={2}
                  strokeDasharray="6 4"
                  label={{value: 'H₀ cutoff (10%)', position: 'top', offset: 10, fill: '#0f6d4c', fontSize: 16, style: {textAnchor: 'start'}}}
                />
                <ReferenceLine x={guessP} stroke="#8c1515" strokeWidth={2} />
                <Tooltip
                  contentStyle={{fontSize: 16, borderRadius: 8, borderColor: '#163a5f'}}
                  labelFormatter={val => `Failure share p = ${Math.round(Number(val) * 100)}%`}
                  formatter={(value: unknown) => [Number(value).toFixed(2), 'Profile log₁₀ L(p)']}
                />
                <Line type="monotone" dataKey="log10Lik" stroke="#163a5f" strokeWidth={3} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="chart-caption">
            Observed Markov transitions for this row: x₁={selectedHypRow.markov.transitions.x1}, n₀₀=
            {selectedHypRow.markov.transitions.n00}, n₀₁={selectedHypRow.markov.transitions.n01}, n₁₀=
            {selectedHypRow.markov.transitions.n10}, n₁₁={selectedHypRow.markov.transitions.n11}. Grid peaks at p ≈{' '}
            {Math.round(markovBestPoint.p * 100)}% (log₁₀ L = {markovBestPoint.log10Lik.toFixed(2)}). The green dashed
            line marks Joachim&apos;s 10% boundary; the crimson vertical line marks the slider parameter guess.
          </p>

          <h3>All 12 Primary Failure-Month Hypothesis Rows (Fixed-8, 94 Months)</h3>
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Setting</th>
                  <th>Definition</th>
                  <th className="num">Fail / 94 (%)</th>
                  <th className="num">AR(1) Binom. p</th>
                  <th className="num">Markov log₁₀ BF₁₀ (comp.)</th>
                  <th className="num">Boundary log₁₀ BF₁₀</th>
                  <th className="num">Week 3 log₁₀ LR</th>
                  <th className="num">99% Pro-H₀ → P(H₁)</th>
                  <th className="num">Boot. 95% CI</th>
                </tr>
              </thead>
              <tbody>
                {rawData.hypothesisPrimary12.map(row => (
                  <tr
                    key={`${row.settingKey}-${row.defId}`}
                    className={!row.valid ? 'warn-row' : row.defId === 'all_at_baseline_bh_5pct' ? 'highlight-row' : undefined}
                  >
                    <td>{row.setting}</td>
                    <td>{row.shortLabel}</td>
                    <td className="num">
                      {row.kFail}/94 ({(row.shareFail * 100).toFixed(1)}%)
                    </td>
                    <td className="num">{formatPValue(row.pBinomAr1)}</td>
                    <td className="num">{formatSigned(row.markov.log10Bf10, 2)}</td>
                    <td className="num">{formatSigned(row.markov.log10Bf10Bnd, 2)}</td>
                    <td className="num">{formatSigned(row.markov.log10Lr, 2)}</td>
                    <td className="num">
                      {formatPosteriorPct(row.markov.postH1P99Comp)} / {formatPosteriorPct(row.markov.postH1P99Bnd)}
                    </td>
                    <td className="num">
                      [{(row.bootstrap6.ci95Low * 100).toFixed(1)}%, {(row.bootstrap6.ci95High * 100).toFixed(1)}%]
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            Across all 5 valid definitions in both settings, even the single weakest comparison — the hardest-case
            boundary p = 10% Markov test on the stickiest 92/94 Benjamini–Hochberg 5% streak (+5.39, 2.47 × 10⁵ : 1;
            composite +6.02, far stricter than AR(1)&apos;s +88.49 because AR(1) sees r₁ = −0.022 and treats all 94
            months as independent) — shifts 50/50 odds to <strong>P(H₁ | data) ≥ 99.9996%</strong> and a skeptical{' '}
            <strong>99:1 pro-H₀ prior to ≥ 99.96%</strong>. On the complementary phrasing (&ldquo;is the share of truly
            informative months above 10%?&rdquo;), balanced-prior P(p<sub>good</sub> &gt; 10%) at p &lt; 0.05 is only
            17.0% [AR(1)] / 21.6% [Markov] in Setting 1 and 24.4% / 29.2% in Setting 2, dropping to 0.03% / 1.1% under
            BH 5%.
          </p>

          <h3>Cross-Model Check: All 52 Post-Cutoff Comparisons Using Any Student Measure</h3>
          <div className="controls-bar">
            <div className="btn-group" role="group" aria-label="Filter 52 cross-model comparisons">
              <span className="group-label">Filter:</span>
              {(
                [
                  ['all', 'All (52)'],
                  ['pooled', 'Pooled'],
                  ['us', 'U.S.-Only'],
                  ['nonPrice', 'Zero-Price Only'],
                  ['pastPrice', 'Uses Past Prices'],
                ] as Array<[CrossFilter, string]>
              ).map(([key, label]) => (
                <button
                  key={key}
                  type="button"
                  className="pill-btn"
                  aria-pressed={crossFilter === key}
                  onClick={() => setCrossFilter(key)}
                >
                  {label}
                </button>
              ))}
            </div>
            <span className="badge navy">Showing {filteredCrossRows.length} of 52</span>
          </div>

          <div className="table-scroll" style={{maxHeight: 420}}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Model</th>
                  <th>Evaluation Slice</th>
                  <th>Market</th>
                  <th>Past Prices?</th>
                  <th>Setting</th>
                  <th className="num">Below Ref.</th>
                  <th className="num">AR(1) log₁₀ BF₁₀</th>
                  <th className="num">Markov log₁₀ BF₁₀</th>
                  <th>Markov Favors</th>
                </tr>
              </thead>
              <tbody>
                {filteredCrossRows.map((row, idx) => (
                  <tr key={`${row.modelName}-${row.sliceName}-${row.setting}-${idx}`}>
                    <td>{row.modelName}</td>
                    <td>{row.sliceName}</td>
                    <td>{row.market}</td>
                    <td>{row.usesPastPrices ? 'Yes' : 'No'}</td>
                    <td>{row.setting}</td>
                    <td className="num">
                      {row.kFail}/{row.nMonths} ({(row.shareFail * 100).toFixed(1)}%)
                    </td>
                    <td className="num">{formatSigned(row.ar1Log10Bf10, 2)}</td>
                    <td className="num">{formatSigned(row.markovLog10Bf10, 2)}</td>
                    <td>
                      <span className={`badge ${row.markovLog10Bf10 > 0 ? 'h1' : 'h0'}`}>{row.favoredMarkov}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="chart-caption">
            Zero pooled feature-selected models chose any of Joachim&apos;s 8 pooled measures. Past-price U.S. selectors
            favored H₀ in 16/16 [AR(1)] and 15/16 [Markov] comparisons, but because they also used prior-month price
            range, their low failure rates cannot be attributed to Joachim&apos;s measures from model-level scores alone.
          </p>
          <div className="info-panel warn-bg">
            <h4>Six Key Limits Disclosed With These Results</h4>
            <ul className="compact-list" style={{marginBottom: 0}}>
              <li>
                <strong>Under-powered primary locked test:</strong> Kish effective count is 24.86 (&lt; 30 minimum,
                &ldquo;not established for the frame&rdquo;), though powered training-side checks agree.
              </li>
              <li>
                <strong>Post-hoc diagnostics:</strong> baseline counterfactuals and analytical partial derivatives were
                computed after scoring on frozen December 2018 or December 2022 weights.
              </li>
              <li>
                <strong>Chance timing alignment:</strong> real measures beat all 7 time-shifted versions (12–84 months)
                in 19/94 [Setting 1] and 20/94 [Setting 2] months, versus 11.8 expected by chance.
              </li>
              <li>
                <strong>Conditional independence contradicted for shock sizes:</strong> locked-test pooled signed
                correlation stayed near zero (+0.003 to +0.047; U.S.-only −0.123 to −0.148), yet |<em>r</em>
                <sub><em>m</em></sub>| and <em>r</em><sub><em>z</em></sub> remained strongly coupled (Pearson +0.587 to
                +0.649, distance correlation 0.622 to 0.687).
              </li>
              <li>
                <strong>Mild width-interval overconfidence:</strong> Hurdle Log-Normal 95% coverage ran 90.46%–94.30%
                on the primary locked test, consistent with pre-2019 heavier-tailed width evidence (+0.0081).
              </li>
              <li>
                <strong>Monthly-only price aggregates:</strong> datasets record monthly high, low, and close without
                intramonth dates, so these data cannot test whether the high or low occurred first within a month.
              </li>
            </ul>
          </div>
          </AutoGlossary>
        </section>

        {/* SECTION 7: GLOSSARY & SOURCES */}
        <section id="sources" className="section-card">
          <h2>
            <FaInfoCircle aria-hidden="true" style={{marginRight: 8}} />
            Plain-Words Glossary &amp; Sources
          </h2>
          <p>
            Beyond the course&apos;s core distributions (Bernoulli, binomial, Poisson, Normal), logistic regression, and
            small neural networks, the AI introduced the statistical concepts below to handle stock-price extremes,
            weighted sampling, multiple testing, calibration, and month-to-month correlation:
          </p>
          <p className="chart-caption" style={{marginTop: -6}}>
            Clicking a dotted-underlined term jumps directly to its definition below and displays a return link back to
            the exact clicked occurrence.
          </p>
          <div className="glossary-grid">
            {(
              [
                {
                  id: 'glossary-neutral-baseline' as GlossaryId,
                  title: 'Neutral baseline 0 (frozen-network counterfactual)',
                  body: (
                    <>
                      <strong>Standardized input 0 — not raw 0</strong> (not 0% GDP growth or 0% debt-to-GDP). Holding
                      the exact frozen network weights, abnormal-value gate cutoffs, calibrated residual spreads, and
                      evaluation rows fixed, replacing all 8 measures (<em>all-at-baseline</em>) or one measure at a
                      time (<em>one-at-baseline</em>) with neutral baseline 0 sets three inputs simultaneously: (a)
                      standardized network input = 0, (b) abnormal-value gate input = 0 (so the gate never triggers;
                      frozen cutoff is |<em>z</em>| &gt; 1.960), and (c) missingness flag = 0 (marked observed even on
                      originally missing rows, removing missingness signals too). For the 6 unsmoothed economy-level
                      measures (and U.S. real disposable income in the 14-measure U.S. fit), standardized 0 equals that
                      economy&apos;s own 2004–cutoff baseline-window mean (&ldquo;an average, non-surprising month for
                      that economy&rdquo;). For softsign-smoothed measures (money-supply growth and company ratios),
                      network input 0 is the training mean after softsign scaling while gate input 0 is the pre-softsign
                      center (economy baseline mean for money supply; training median for company ratios) — verified in
                      saved snapshots to cross 0 at gate inputs between −0.086 and +0.122, far below the 1.960 cutoff,
                      so the gate state is identical under both readings for every measure. For the fixed-8 network,
                      setting all 8 to neutral baseline 0 yields one constant predicted center (<em>m̂</em> = +0.0005,{' '}
                      <em>ẑ</em> = −1.9474 on the primary locked test), isolating the pure contribution of the 8
                      measures (−0.0108 in Setting 1, −0.0080 in Setting 2).
                    </>
                  ),
                },
                {
                  id: 'glossary-constant-centre-reference' as GlossaryId,
                  title: 'Constant-centre reference (no predictor measures)',
                  body: (
                    <>
                      A separate baseline model that takes no predictor inputs and outputs a single constant
                      training-mean center (<em>m̂</em> = −0.0003, <em>ẑ</em> = −1.9458 through December 2018) fitted
                      from training targets, paired with either Setting 1&apos;s spread (prior-month range width and
                      company size; primary locked-test score 0.5607) or Setting 2&apos;s constant spread (no price
                      information anywhere; σ<sub><em>m</em></sub> = 0.0539, σ<sub><em>z</em></sub> = 0.6521; primary
                      score 0.5127). Unlike neutral baseline 0 (which keeps the model&apos;s own spreads unchanged),
                      comparing a model against the constant-centre reference mixes center skill with spread-calibration
                      differences — which is why the fixed-8 network&apos;s small Setting 2 edge (+0.0132) came from its
                      wider calibrated log-width spread (0.696 vs. 0.652, worth +0.0215), not from its 8 measures
                      (−0.0080).
                    </>
                  ),
                },
                {
                  id: 'glossary-student-t' as GlossaryId,
                  title: 'Student-t distribution (parameter ν)',
                  body: (
                    <>
                      A bell-shaped curve like the Normal distribution, but with heavier tails controlled by ν so
                      occasional sharp stock-price jumps do not ruin the score or fit. For 2 &lt; ν ≤ 4, mean and
                      variance are finite while theoretical excess kurtosis is infinite.
                    </>
                  ),
                },
                {
                  id: 'glossary-hurdle-lognormal' as GlossaryId,
                  title: 'Hurdle log-normal distribution (parameter p̂₀)',
                  body: (
                    <>
                      A two-part story for non-negative range width <em>w</em>: one discrete chance <em>p̂</em>₀ for an
                      exact flat month (<em>H = L</em>), and (1 − <em>p̂</em>₀) times a Normal distribution on ln{' '}
                      <em>w</em> (including the 1/<em>w</em> change-of-variables factor) whenever <em>w &gt; 0</em>.
                    </>
                  ),
                },
                {
                  id: 'glossary-conditional-independence' as GlossaryId,
                  title: 'Conditional independence & covariance',
                  body: (
                    <>
                      Treating <em>m</em> and <em>w</em> as conditionally independent given inputs <em>X</em> and
                      spreads <em>S</em> means knowing <em>m</em>&apos;s leftover error gives no extra clue about{' '}
                      <em>w</em>&apos;s leftover error inside the model (conditional covariance = 0). High and low
                      prices still stay strongly dependent because <em>w ≥ 0</em> enforces <em>H ≥ L</em>.
                    </>
                  ),
                },
                {
                  id: 'glossary-density-jacobian' as GlossaryId,
                  title: 'Probability density & Jacobian |det J| = 1',
                  body: (
                    <>
                      For continuous targets, any exact point has probability 0. Density is the limit of probability
                      mass in a small 2D patch divided by its 2D area (so it can exceed 1). |det <em>J</em>| = 1 means
                      the map between (ln <em>H/A</em>, ln <em>L/A</em>) and (<em>m</em>, <em>w</em>) preserves 2D
                      patch area, giving identical density on <em>w &gt; 0</em>.
                    </>
                  ),
                },
                {
                  id: 'glossary-kurtosis-skewness' as GlossaryId,
                  title: 'Excess kurtosis & skewness',
                  body: (
                    <>
                      Skewness measures left/right asymmetry (0 for symmetric curves). Excess kurtosis measures
                      extreme-tail heaviness compared to a Normal distribution (0 for Normal; positive values mean
                      sharper outliers).
                    </>
                  ),
                },
                {
                  id: 'glossary-dcor' as GlossaryId,
                  title: 'Distance correlation (dCor)',
                  body: (
                    <>
                      A 0-to-1 dependence score that equals 0 only when two quantities are truly independent. Unlike
                      straight-line Pearson correlation, it also detects curved or shock-size relationships such as |
                      <em>r</em>
                      <sub><em>m</em></sub>| rising together with <em>r</em>
                      <sub><em>z</em></sub>.
                    </>
                  ),
                },
                {
                  id: 'glossary-roc-brier' as GlossaryId,
                  title: 'ROC-AUC & Brier skill score',
                  body: (
                    <>
                      Two checks for predicting up-vs.-down direction (<em>m &gt; 0</em>). ROC-AUC runs from 0.50
                      (coin-flip chance) to 1.00 (perfect ranking). Brier skill score compares probability error
                      against always guessing the average rate; 0 or below means zero directional gain.
                    </>
                  ),
                },
                {
                  id: 'glossary-calibration' as GlossaryId,
                  title: 'Calibrated, overconfident, underconfident & average gap',
                  body: (
                    <>
                      Course calibration terms. A 95% interval is calibrated if it traps roughly 95% of real outcomes,
                      overconfident if it traps fewer (too narrow), and underconfident if it traps more (too wide).
                      Average gap is the mean percentage-point mismatch across checked interval levels.
                    </>
                  ),
                },
                {
                  id: 'glossary-gru-ridge' as GlossaryId,
                  title: 'Recurrent neural network (GRU) & weighted ridge',
                  body: (
                    <>
                      Two AI comparison models using past prices: a Gated Recurrent Unit (GRU) updates a compact memory
                      across months; exponentially weighted ridge is a regularized linear model giving heavier weight to
                      recent patterns.
                    </>
                  ),
                },
                {
                  id: 'glossary-softsign-cv' as GlossaryId,
                  title: 'Softsign scaling & purged time-block CV',
                  body: (
                    <>
                      Softsign maps extreme ratios smoothly into (−1, 1) via <em>u</em> / (1 + |<em>u</em>|) without
                      losing ordering. Purged time-block cross-validation splits training into chronological blocks
                      with gaps around validation edges so future information never leaks during tuning.
                    </>
                  ),
                },
                {
                  id: 'glossary-kish' as GlossaryId,
                  title: 'Kish effective company count',
                  body: (
                    <>
                      Measures how many equally weighted companies a weighted sample behaves like: (Σw)² / Σw². Here
                      248 companies behave like 24.86 because 15 U.S. companies carry 75.9% of total weight.
                    </>
                  ),
                },
                {
                  id: 'glossary-bh' as GlossaryId,
                  title: 'Benjamini–Hochberg 5% control',
                  body: (
                    <>
                      Adjusts p-values when running many tests at once (e.g., 94 months or 94 × 8 measure-months) so
                      false positives are kept near 5% on average instead of piling up.
                    </>
                  ),
                },
                {
                  id: 'glossary-markov' as GlossaryId,
                  title: 'Stationary 2-state Markov chain',
                  body: (
                    <>
                      A correlated coin-flip story with long-run failure rate <em>p</em> and stickiness ρ ∈ [0, 1): if
                      a month fails, the next month is more likely to fail too, giving H₀ a fair chance on long failure
                      streaks.
                    </>
                  ),
                },
                {
                  id: 'glossary-bootstrap' as GlossaryId,
                  title: 'Circular block bootstrap',
                  body: (
                    <>
                      Resamples overlapping 6-month calendar blocks (10,000 draws) wrapping the end of the timeline
                      back to the start so uncertainty intervals preserve multi-month clustering.
                    </>
                  ),
                },
              ]
            ).map(card => (
              <div
                key={card.id}
                id={card.id}
                className={`glossary-item${glossaryJump?.termId === card.id ? ' glossary-active' : ''}`}
              >
                <strong>{card.title}</strong>
                <p>
                  <AutoGlossary
                    sectionId="sources"
                    sectionLabel="Plain-Words Glossary"
                    excludeIds={[card.id]}
                  >
                    {card.body}
                  </AutoGlossary>
                </p>
                {glossaryJump?.termId === card.id && glossaryJump.fromSectionId !== 'sources' && (
                  <a
                    href={`#${glossaryJump.fromElementId}`}
                    className="glossary-return-link"
                    onClick={e => {
                      const targetEl = document.getElementById(glossaryJump.fromElementId);
                      if (!targetEl) {
                        e.preventDefault();
                        document
                          .getElementById(glossaryJump.fromSectionId)
                          ?.scrollIntoView({behavior: 'smooth'});
                      }
                    }}
                  >
                    ↑ Back to exact spot in {glossaryJump.fromSectionLabel}
                  </a>
                )}
              </div>
            ))}
          </div>

          <h3>References (17 Active Data Providers + 1 Taiwan Open-Data License = 18 APA Entries)</h3>
          <p className="chart-caption">
            Only sources that actually supplied data into both the aligned training and locked-test panels (plus the
            mandatory Taiwan Open Government Data License v1.0) are listed below. Excluded, unused, and blocked
            candidate sources are documented in the repository.
          </p>
          <ol className="ref-list">
            {APA_REFERENCES.map(ref => (
              <li key={ref.url}>
                {ref.citation}
                <a href={ref.url} target="_blank" rel="noreferrer">
                  {ref.linkText}
                </a>
              </li>
            ))}
          </ol>
        </section>
      </main>

      <footer className="site-footer">
        <p style={{margin: '0 0 8px'}}>
          <strong>Data:</strong> Equity prices, filings, central-bank, fiscal, macroeconomic, and academic market
          archives from 17 active providers (Alpha Vantage; Baker, Bloom &amp; Davis EPU; BIS; Federal Reserve Board;
          Caldara &amp; Iacoviello GPR; CBC Taiwan; CEPREMAP/DBnomics; ECB; Kenneth R. French Data Library; IMF; OECD;
          Robert J. Shiller; TWSE; U.S. BLS; U.S. Treasury Fiscal Data; U.S. SEC EDGAR; Welch &amp; Goyal) plus Taiwan
          OGDL v1.0 license. Interactive explorer reads pre-computed Stage 4 and Stage 6 summary JSON (frozen December
          20, 2026) plus open pre-2019 training target summaries — zero live network requests.
        </p>
        <p style={{margin: 0}}>
          All mandatory provider notices (TWSE, CBC Taiwan, and BLS retrieval date December 15, 2026) appear verbatim
          under &ldquo;The Data.&rdquo;
        </p>
      </footer>
      </div>
    </GlossaryNavContext.Provider>
  );
}
