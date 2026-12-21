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

  // Interactive state: Exact Markov & Bayes hypothesis explorer
  const [hypSetting, setHypSetting] = useState<SettingKey>('setting1');
  const [hypDefId, setHypDefId] = useState<string>('all_at_baseline_bh_5pct');
  const [priorH0Pct, setPriorH0Pct] = useState<number>(50);
  const [guessP, setGuessP] = useState<number>(0.1);

  // Interactive state: 52-row cross-model table filter
  const [crossFilter, setCrossFilter] = useState<CrossFilter>('all');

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
    setSimA(prev => Math.min(500, prev * 2));
    setSimH(prev => Math.min(600, prev * 2));
    setSimL(prev => Math.min(500, prev * 2));
  };

  return (
    <div className="page-shell">
      <header className="hero">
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

          <div className="kpi-grid">
            <div className="kpi-card">
              <p className="kpi-label">Primary Fixed-8 Gain (Setting 1)</p>
              <p className="kpi-value accent">−0.0442</p>
              <p className="kpi-note">0.5165 vs. 0.5607 reference (0.903× density); Setting 2: +0.0132 from wider spread</p>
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
              <h4>What the Student (Joachim R.) Decided</h4>
              <ul>
                <li>Set the research question and initial ≤ 10% failure-month guess before locked-test scoring.</li>
                <li>Narrowed horizon scope to same-month and next-month across December 2018 and December 2022 cutoffs.</li>
                <li>Chose the permitted data-source policy and banned exchange/country flags (anti-jurisdiction-leakage rule).</li>
                <li>Designed the 2-layer 128-neuron tanh neural network, normal assumption, and abnormal-value gate concept.</li>
                <li>Approved data-lock freezes and sequential test-set openings; reviewed reports and numbers (not raw code).</li>
              </ul>
            </div>
            <div className="info-panel accent-bg">
              <h4>What the AI Models Decided &amp; Executed</h4>
              <ul>
                <li>
                  Anthropic&apos;s <strong>Fable 5.2</strong> (used moderately in Claude Desktop) and Google&apos;s{' '}
                  <strong>Gemini 4 Neon, Hydrogen, and Helium</strong> (used heavily in Google Antigravity) executed
                  the technical work after Joachim prompted them.
                </li>
                <li>
                  Proposed the scale-free (m, w) target transformation and <strong>decided on the log₁₀ likelihood scoring metric</strong>{' '}
                  (Student-t + hurdle log-normal) after Joachim asked for a scoreable method.
                </li>
                <li>
                  Inspected provider terms; built and ran data collection, privacy guards, unit tests, gap audits,
                  preprocessing, L-BFGS-B fitting, cross-validation, spread calibration, and SHA-256 freezing.
                </li>
                <li>
                  Proposed the Kish effective company count; designed and computed all analytical partial derivatives,
                  exact 2-state Markov likelihoods, block-bootstrap intervals, and this React website from saved Stage 6
                  outputs.
                </li>
              </ul>
            </div>
          </div>
          <p className="chart-caption">
            Authorship is recorded entry by entry in the repository&apos;s append-only decision log. In every step where
            an AI model proposed, decided, or calculated something on the student&apos;s prompt, that work is attributed
            to the AI rather than described as joint execution.
          </p>
        </section>

        {/* SECTION 2: THE DATA */}
        <section id="data" className="section-card">
          <h2>
            <FaDatabase aria-hidden="true" style={{marginRight: 8}} />
            The Data
          </h2>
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
            Training weighted companies inversely by sampling probability so no company&apos;s history length dominated.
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
        </section>

        {/* SECTION 3: THE MODEL */}
        <section id="model" className="section-card">
          <h2>
            <FaFlask aria-hidden="true" style={{marginRight: 8}} />
            The Model
          </h2>
          <p>
            Joachim asked the AI for a prediction target that scaled monthly stock price changes proportionally to each
            stock&apos;s price, so a one-dollar move in a ten-dollar stock would not look the same as a one-dollar move
            in a hundred-dollar stock. The AI proposed two continuous targets derived from each month&apos;s
            split-adjusted highest price <em>H</em> and lowest price <em>L</em> relative to the prior month&apos;s close{' '}
            <em>A</em>:
          </p>

          <MathBlock label="Scale-free target formulas: midpoint m equals one half times natural log of H times L over A squared; width w equals natural log of H over L">
            <span>
              <em>m</em> = <Frac num="1" den="2" /> ln(
              <Frac num="H · L" den={<span>A<sup>2</sup></span>} />) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
              <em>w</em> = ln(<Frac num="H" den="L" />) &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
              softsign(<em>u</em>) = <Frac num="u" den="1 + |u|" />
            </span>
          </MathBlock>

          <p>
            The midpoint <em>m</em> measures where the monthly price range sits relative to <em>A</em> (positive means
            shifted up, negative means shifted down), while <em>w</em> measures how wide the range is (zero if{' '}
            <em>H = L</em>). Joachim treated both stock prices and (<em>m</em>, <em>w</em>) as continuous quantities
            and designed a small two-layer neural network to relate input measures to (<em>m</em>, <em>w</em>) without
            imposing a rigid linear link: <strong>128 hidden neurons</strong> with a hyperbolic-tangent (tanh)
            activation function (the smallest power of two exceeding the raw input column count before preprocessing),
            feeding <strong>2 linear output neurons</strong> predicting midpoint <em>m̂</em> and log-width{' '}
            <em>ẑ</em> = ln <em>w</em>.
          </p>

          <p>
            <strong>Normal assumption &amp; abnormal-value gate.</strong> To keep the model understandable given his
            December 2026 background, Joachim assumed each measure is normally distributed during stable periods around
            its baseline-overlap-window (January 2004–cutoff) mean and variance — despite credible AI warnings that
            empirical normality failed. Because correlated economic measures violate the independent, identically
            distributed Bernoulli requirement for a binomial count of threshold crossings, Joachim avoided a binomial
            distribution and designed an abnormal-value gate with two trainable parameters initialized at 80%: a
            two-sided normal tail threshold (lower 10% and upper 10% tails treated as abnormal) and a minimum share of
            abnormal measures needed to trigger the gate. When triggered, each abnormal measure receives a learned
            multiplier greater than 1 to amplify its influence.
          </p>

          <p>
            <strong>How the AI fitted the parameters.</strong> Continuous parameters — each measure&apos;s multiplier
            mapped smoothly into (1, 5) via{' '}
            <span className="math-inline">1 + 4 / (1 + e<sup>−α</sup>)</span>, all hidden/output weights and biases,
            and two internal scale parameters — were fitted by quasi-Newton gradient descent (L-BFGS-B, up to 200
            iterations) minimizing the L2-regularized negative training log-likelihood (Student-<em>t</em> for{' '}
            <em>m</em> plus log-normal for positive width <em>w &gt; 0</em>, equivalent to regularized maximum
            likelihood). Because the gate switches abruptly, its two cutoff parameters (two-sided tail searched over 5%,
            20%, 30%; abnormal share searched over 15%, 20%, 30%, 50%) and L2 weight penalty (0.01, 0.1, 1.0) were
            chosen by inner purged time-block cross-validation strictly inside pre-cutoff training data. Residual
            forecast spreads (Setting 1 and Setting 2) were then calibrated strictly on out-of-fold inner residuals so
            uncertainty was not understated by in-sample fit errors.
          </p>

          <div className="info-panel warn-bg">
            <span className="sim-tag">Simulated illustrative example — not real company data</span>
            <h4>Try the Scale-Free Target Formula (m, w)</h4>
            <p>
              Adjust the made-up prices below or click &ldquo;Double all prices (2×)&rdquo; to verify why the AI
              proposed (<em>m</em>, <em>w</em>): scaling <em>A</em>, <em>H</em>, and <em>L</em> together leaves both{' '}
              <em>m</em> and <em>w</em> unchanged.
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
              <button type="button" className="pill-btn" onClick={doubleSimPrices}>
                Double all prices (2×)
              </button>
            </div>
            <p style={{margin: 0}}>
              <strong>Midpoint m:</strong> {formatSigned(simTargets.m, 4)} (geometric center{' '}
              {simTargets.geomMeanRatio.toFixed(3)}× A) &nbsp;|&nbsp; <strong>Log-width w:</strong>{' '}
              {simTargets.w.toFixed(4)} (high/low ratio {simTargets.highLowRatio.toFixed(3)}×) &nbsp;|&nbsp;{' '}
              <strong>softsign(m / 0.10):</strong> {formatSigned(softsign(simTargets.m / 0.1), 3)}
            </p>
          </div>
        </section>

        {/* SECTION 4: THE TEST */}
        <section id="test" className="section-card">
          <h2>The Test</h2>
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
        </section>

        {/* SECTION 5: RESULTS */}
        <section id="results" className="section-card">
          <h2>
            <FaChartBar aria-hidden="true" style={{marginRight: 8}} />
            Results
          </h2>
          <p>
            After Joachim prompted the AI for a scoring method, the AI decided on the score and computed every figure
            below strictly from saved locked-test files. Each model&apos;s outputs (<em>m̂</em>, <em>ẑ</em> for ln{' '}
            <em>w</em>) locate a joint probability density: a heavy-tailed Student-<em>t</em> distribution for{' '}
            <em>m</em> and a zero-width hurdle probability plus a log-normal distribution for <em>w &gt; 0</em>. The{' '}
            <strong>score</strong> is the company-weighted mean base-10 logarithm (log₁₀) of the density assigned to
            observed (<em>m</em>, <em>w</em>); higher is better, and a gain Δ means 10<sup>Δ</sup>× higher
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
            Baseline predictions were constructed in two ways: (1) a <strong>zero-input constant-centre reference</strong>{' '}
            fitted with no economic or company measures paired with each setting&apos;s spread; and (2){' '}
            <strong>frozen-network counterfactuals</strong> holding exact frozen weights, gate cutoffs, and spreads
            unchanged while replacing either all 8 fixed measures (<em>all-at-baseline</em>) or one measure at a time
            (<em>one-at-baseline</em>) with the neutral training centre 0 and missingness flag 0.
          </p>

          <h3>Interactive Model Comparison (Gain over Zero-Input Reference)</h3>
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
            aria-label={`Horizontal bar chart showing log10 score gain over the zero-input reference for 6 pooled models on ${activeLeaderboardTitle} under ${lbSetting === 'setting1' ? 'Setting 1' : 'Setting 2'}.`}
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
                  <th className="num">m Part / w Part</th>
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
                      {formatSigned(e.gainM, 4)} / {formatSigned(e.gainW, 4)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="info-panel accent-bg">
            <h4>Why Setting 2&apos;s Small +0.0132 Edge Did Not Come From the 8 Measures</h4>
            <p>
              Holding the exact frozen fixed-8 network constant and replacing all 8 actual measures with neutral
              training baselines <strong>raised</strong> the score in both settings: Setting 1 scored{' '}
              <strong>0.5165</strong> with actual measures vs. <strong>0.5272</strong> at baseline (<strong>−0.0108</strong>);
              Setting 2 scored <strong>0.5259</strong> with actual measures vs. <strong>0.5338</strong> at baseline (
              <strong>−0.0080</strong>). The small Setting 2 advantage over the zero-input reference (0.5259 vs. 0.5127,
              +0.0132) came solely from the network&apos;s wider calibrated log-width spread (<strong>0.696 vs. 0.652</strong>),
              not from information inside the 8 measures. On the December 2022 next-month re-fit, fixed-8 collapsed to a
              constant predictor (as did the December 2018 next-month U.S.-14 fit). The 3 active U.S.-only 14-measure
              fits (+0.0009 vs. Setting 1 reference / +0.0481 vs. baseline on 2019–2026 same-month locked; +0.0358 /
              +0.0601 on 2023–2026 next-month locked; +0.0176 / +0.0392 on powered training-side) still trailed
              past-price models.
            </p>
          </div>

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
            aria-label={`Monthly bar chart from January 2019 to October 2026 showing student fixed-8 network gain minus zero-input reference under ${monthlySetting === 'setting1' ? 'Setting 1 (73 of 94 months below zero)' : 'Setting 2 (44 of 94 months below zero)'}.`}
          >
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={rawData.monthlyFixed8} margin={{top: 10, right: 20, bottom: 26, left: 16}}>
                <CartesianGrid strokeDasharray="3 3" stroke="#d9e2ec" />
                <XAxis
                  dataKey="month"
                  interval={11}
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Month (Jan 2019 – Oct 2026)', position: 'insideBottom', offset: -16, fontSize: 16, fill: '#172230'}}
                />
                <YAxis
                  tick={{fontSize: 16, fill: '#172230'}}
                  label={{value: 'Gain (log₁₀)', angle: -90, position: 'insideLeft', style: {textAnchor: 'middle'}, fontSize: 16, fill: '#172230'}}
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
            Inspired by Week 3&apos;s log-likelihood score and Week 5&apos;s neural-network chain rule, the AI computed
            exact analytical partial derivatives of each company-month&apos;s log₁₀ score with respect to each
            standardized input (verified against central finite differences to better than 0.000001 on non-switching
            rows across all 6 active frozen fits). Because the chain rule multiplies prediction sensitivity by the
            upstream error gradient, large derivatives often flag <strong>error levers</strong> rather than helpful
            predictors.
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
                alt="Saved Stage 6 Figure 1 showing gain over the zero-input reference with widened 95 percent intervals for all 6 pooled models on the primary locked test under Setting 1 (left) and Setting 2 (right)."
              />
              <figcaption>
                <strong>Figure 1.</strong> Gain over the zero-input reference on the primary locked test (left: Setting
                1; right: Setting 2), in log₁₀ probability density per company-month with widened 95% intervals.
                Past-price models (triangles) sit cleanly above zero; the fixed-8 network (circle) sits at −0.044
                (Setting 1) and +0.013 (Setting 2), both spanning zero.
              </figcaption>
            </figure>
            <figure className="figure-block">
              <img
                src={fig2Monthly}
                alt="Saved Stage 6 Figure 2 showing monthly gain of the fixed-8 neural network minus the zero-input reference across all 94 months from January 2019 to October 2026 under Setting 1 (top, 73 below zero) and Setting 2 (bottom, 44 below zero)."
              />
              <figcaption>
                <strong>Figure 2.</strong> Monthly gain of the fixed-8 network minus each reference (top: Setting 1;
                bottom: Setting 2). Bars below zero mark months below reference: 73/94 (77.7%) in Setting 1 and 44/94
                (46.8%) in Setting 2.
              </figcaption>
            </figure>
          </div>
        </section>

        {/* SECTION 6: HOW SURE ARE YOU? */}
        <section id="confidence" className="section-card">
          <h2>
            <FaBalanceScale aria-hidden="true" style={{marginRight: 8}} />
            How Sure Are You?
          </h2>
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
            <strong> Key limits:</strong> primary locked Kish effective count is 24.86 (&lt; 30, &ldquo;not established
            for the frame&rdquo;, though powered training-side checks agree); baseline and derivative diagnostics are
            post hoc on frozen weights; and chance alignment occurs (real measures beat all 7 time-shifted versions by
            12–84 months in 19/94 [Setting 1] and 20/94 [Setting 2] months vs. 11.8 expected by chance).
          </p>
        </section>

        {/* SECTION 7: GLOSSARY & SOURCES */}
        <section id="sources" className="section-card">
          <h2>
            <FaInfoCircle aria-hidden="true" style={{marginRight: 8}} />
            Plain-Words Glossary &amp; Sources
          </h2>
          <p>
            Beyond the course&apos;s core distributions (Bernoulli, binomial, Poisson, Normal), logistic regression, and
            small neural networks, the AI introduced the six statistical concepts below to handle stock-price extremes,
            weighted sampling, multiple testing, and month-to-month correlation:
          </p>
          <div className="glossary-grid">
            <div className="glossary-item">
              <strong>Student-t distribution</strong>
              A bell-shaped curve like the Normal distribution, but with heavier tails so occasional sharp stock-price
              jumps do not ruin the score or fit.
            </div>
            <div className="glossary-item">
              <strong>Hurdle log-normal distribution</strong>
              A two-part story for non-negative range width <em>w</em>: one chance for an exact zero-width month (
              <em>H = L</em>), and a Normal distribution on ln <em>w</em> whenever <em>w &gt; 0</em>.
            </div>
            <div className="glossary-item">
              <strong>Kish effective company count</strong>
              Measures how many equally weighted companies a weighted sample behaves like: (Σw)² / Σw². Here 248
              companies behave like 24.86 because 15 U.S. companies carry 75.9% of total weight.
            </div>
            <div className="glossary-item">
              <strong>Benjamini–Hochberg 5% control</strong>
              Adjusts p-values when running many tests at once (e.g., 94 months or 94 × 8 measure-months) so false
              positives are kept near 5% on average instead of piling up.
            </div>
            <div className="glossary-item">
              <strong>Stationary 2-state Markov chain</strong>
              A correlated coin-flip story with long-run failure rate <em>p</em> and stickiness ρ ∈ [0, 1): if a month
              fails, the next month is more likely to fail too, giving H₀ a fair chance on long failure streaks.
            </div>
            <div className="glossary-item">
              <strong>Circular block bootstrap</strong>
              Resamples overlapping 6-month calendar blocks (10,000 draws) wrapping the end of the timeline back to the
              start so uncertainty intervals preserve multi-month clustering.
            </div>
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
          OGDL v1.0 license. Interactive explorer reads pre-computed Stage 6 summary JSON (frozen December 20, 2026) —
          zero live network requests.
        </p>
        <p style={{margin: 0}}>
          All mandatory provider notices (TWSE, CBC Taiwan, and BLS retrieval date December 15, 2026) appear verbatim
          under &ldquo;The Data.&rdquo;
        </p>
      </footer>
    </div>
  );
}
