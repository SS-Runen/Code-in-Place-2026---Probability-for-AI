Prompt to Gemini 4 Neon, thinking level set to High:
Is there any peer-reviewed research, institutional knowledge, rigorous case study, or replicable experiment that can be used to narrow down the list of economic measures (government debt-to-GDP ratio, real personal disposable income, measures of private debt, etc.) that potentially affect the prices of publicly traded stocks (market indexes, companies selected for a case study, etc.)? I have potential sources for deducing the effects of certain economic and business metrics on each other, but I want you to do research on their direct and indirect or "pass-through" effects on stock prices specifically. You may use other sources, do your own data collection, perform calculations using code, and use other research sources.
Effects of monetary tools in Japan and China on bank financing: https://www.ijcb.org/sites/default/files/journal/v16n3/ijcb-v16n3-window-guidance-interbank-rates-tracing-transition-monetary-policy-japan-and-china.pdf
Appendix to "From Window Guidance
to Interbank Rates": https://www.ijcb.org/sites/default/files/journalv16n3/ijcb-v16n3-ijcb20q2a8_appendix.pdf
"Effectiveness of Window Guidance and Financial Environment
― In light of Japan’s experience of financial liberalization and a bubble economy ―", https://www.boj.or.jp/en/research/wps_rev/rev_2010/data/rev10e04.pdf
"The Impact of Household Debt on Economic Growth via Consumption: Evidence from South Korea and China", DOI https://doi.org/10.1177/00219096261437668, https://journals.sagepub.com/doi/10.1177/00219096261437668
US Federal public debt: https://fred.stlouisfed.org/series/gfdegdq188s#
US Real Disposable Income: https://fred.stlouisfed.org/series/dspic96

Response:
Under the standard present-value decomposition of equity prices, any macroeconomic variable moves a stock price only if it alters one of three channels: **expected corporate cash flows**, **real risk-free discount rates**, or the **equity risk premium** (Bernanke & Kuttner, 2005). Peer-reviewed asset-pricing research narrows the field sharply because **raw headline macroeconomic levels rarely predict stock returns reliably out-of-sample** (Welch & Goyal, 2008; Goyal et al., 2024). Instead, stock prices respond primarily to **unanticipated policy or inflation surprises**, **medium-term private credit expansions**, **corporate credit spreads**, and **distributional ratios** linking output, consumption, and corporate profit shares.

---

## Triage of Candidate Economic Measures

| Economic Measure | Direct Effect on Stock Prices | Primary Pass-Through Channel | Empirical Signal Strength | Core Peer-Reviewed Evidence |
| --- | --- | --- | --- | --- |
| **Monetary Policy Surprises & Credit Transmission** | **High** (immediate, negative for surprise hikes) | Shifts in the **equity risk premium** and expected dividends; bank-lending volume under quantity controls | **Strongest** (high-frequency & regime-dependent) | Bernanke & Kuttner (2005); Angrick & Yoshino (2020); Fukumoto et al. (2010); Li et al. (2021) |
| **Private & Household Debt Growth** | **Asymmetric** (short-run boost, 1–3 yr negative return & crash risk) | Short-run consumption stimulus followed by debt-service drag, consumption contraction, and bank balance-sheet stress | **Strong** (medium-run return & crash predictor) | Baron & Xiong (2017); Mian et al. (2017); Hwang & Lee (2026) |
| **Corporate Credit Spreads** | **High** (negative when spreads widen) | Contraction in financial-intermediary risk-bearing capacity and credit supply to firms | **Strong** (both index and cross-section) | Chen et al. (1986); Gilchrist & Zakrajšek (2012) |
| **Government Debt-to-GDP (`GFDEGDQ188S`)** | **Moderate negative** over medium-to-long horizons | Upward pressure on private rates, expected future tax burden, corporate debt/capex crowding out, and fiscal-uncertainty premia on R&D firms | **Moderate** (strongest cross-sectionally on large safe issuers & R&D-heavy firms) | Wisniewski & Jackson (2021); Graham et al. (2014); Croce et al. (2019) |
| **Real Disposable Personal Income (`DSPIC96`)** | **Weak in raw levels**; **Moderate-to-Strong in ratios** | Passes through via consumption-wealth-income imbalances (`cay`), labor-income share of consumption, and wage pressure on corporate profit margins | **Conditional** (requires scaling against consumption, wealth, or GDP) | Lettau & Ludvigson (2001); Santos & Veronesi (2006); Greenwald et al. (2019) |
| **Headline GDP Growth** | **Weak or slightly negative** across long-run country levels | Only **news about future GDP growth** and the **corporate profit share** of output pass through; share dilution and multinational revenues break the raw domestic link | **Weak in levels**; **Moderate for growth surprises & profit share** | Ritter (2005); Vassalou (2003); Flannery & Protopapadakis (2002); Greenwald et al. (2019) |
| **Inflation & Yield Curve (Missing from Initial List)** | **High** (negative for inflation surprises; regime-dependent for rates) | Discount-rate repricing, expected monetary tightening, and nominal-contract friction | **Strong** (consistently priced across eras) | Chen et al. (1986); Flannery & Protopapadakis (2002); Goyal et al. (2024) |

---

## Direct vs. Pass-Through Mechanics by Variable

### 1. Monetary Policy, Bank Financing, and Credit Spreads

Your sources on Japan and China show that the institutional transmission regime dictates which monetary variable hits corporate financing—and by extension equities. In bank-dominated systems relying on credit quotas, **window guidance** directly constrains loan volumes, but financial liberalization and capital-market development erode its effectiveness and shift transmission toward interbank interest rates (Angrick & Yoshino, 2020; Fukumoto et al., 2010). During Japan's late-1980s liberalization, weakened window guidance combined with loose conditions fed credit expansion directly into equity and real-estate asset bubbles (Fukumoto et al., 2010). In China's hybrid system, empirical evidence confirms that monetary policy still transmits through both interest-rate and credit/liquidity channels as rate marketization progresses (Li et al., 2021).

In market-based rate-targeting regimes like the United States, **only the unanticipated component** of policy moves stock prices:

* **Surprise effect:** Bernanke and Kuttner (2005) separate Federal Reserve target changes into expected and surprise components using fed funds futures and find that an unanticipated 100-basis-point cut lifts broad U.S. equities by roughly 4%–4.7% on the announcement day, while expected changes have virtually no statistically significant effect. Crucially, the largest share of that price move comes not from mechanical changes in the risk-free discount rate, but from **lower expected future excess returns (the equity risk premium)** and higher expected dividends.
* **Credit-supply pass-through:** Rather than relying on policy rates alone, Gilchrist and Zakrajšek (2012) decompose corporate bond yields to isolate the excess bond premium. Spikes in this premium signal a drop in financial-sector risk-bearing capacity, which contracts credit supply and transmits rapidly into weaker economic output and equity selloffs.

### 2. Private & Household Debt (Credit Cycles)

Private debt is one of the strongest empirically verified *asymmetric* drivers of stock prices—confirming and extending the mechanism in your South Korea and China study.

* **Consumption pass-through:** Hwang and Lee (2026) find that household debt in South Korea and China supports growth in the short run via consumption, but exerts a statistically significant **negative long-run effect** as debt burdens constrain future spending (e.g., in China, positive short-run coefficients of 0.069 to 0.168 reverse to −0.133 and −0.096 in the long run). Across 30 countries from 1960 to 2012, Mian et al. (2017) establish the same macro pattern: medium-run surges in household debt-to-GDP predict lower subsequent GDP growth, higher unemployment, and systematic **negative growth forecast errors**.
* **Direct equity-price impact:** Baron and Xiong (2017) connect this credit cycle directly to stock markets across 20 developed economies. Rapid bank credit expansion predicts **lower subsequent equity returns and heightened market crash risk** over 1-to-3-year horizons—especially for bank stocks—because investors extrapolate recent economic strength and neglect tail risk during credit booms.

### 3. Government Debt-to-GDP (`GFDEGDQ188S`)

Public debt affects equities primarily through **three indirect pass-through channels** rather than immediate revenue shocks:

* **Aggregate interest-rate and tax-expectation drag:** Examining international equity markets, Wisniewski and Jackson (2021) find that government debt expansion reduces subsequent stock returns not by increasing investment risk directly, but by exerting **upward pressure on private interest rates** and signaling a **higher future tax burden**.
* **Corporate balance-sheet crowding out:** Across a century of U.S. publicly traded nonfinancial firms, Graham et al. (2014) document a robust negative correlation between government leverage and both **corporate debt issuance** and **corporate capital investment**. Because Treasuries compete with safe corporate debt in investor portfolios, a one-standard-deviation increase in government leverage corresponds to a one-third standard-deviation drop in corporate leverage—an effect nearly twice as strong for **large, financially healthy firms** whose bonds are close substitutes for government debt.
* **Fiscal-uncertainty discount on innovative firms:** Croce et al. (2019) demonstrate a distinct cross-sectional risk channel: elevated government debt-to-GDP amplifies fiscal uncertainty, raising the required return (cost of equity) on **R&D-intensive, innovation-driven firms**, which depresses their stock valuations and slows future innovation.

### 4. Real Disposable Personal Income (`DSPIC96`) and GDP

Raw growth in domestic GDP or personal income is the most common false signal in equity modeling.

* **Why raw GDP growth fails:** Across 16 countries over a century, Ritter (2005) documents a **zero-to-slightly-negative correlation** between real per-capita GDP growth and real equity returns. Three structural leakages break the link: (a) much of economic growth accrues to labor, new private startups, or newly issued equity shares that dilute existing stockholders; (b) listed firms are often multinationals whose earnings depend on global rather than domestic output; and (c) anticipated high growth is already capitalized into high starting valuation multiples.
* **What actually passes through from output and income:**
* *Future GDP news:* While realized GDP announcements fail to move aggregate U.S. stock returns once narrower releases are included (Flannery & Protopapadakis, 2002), Vassalou (2003) shows that a portfolio tracking **news about future GDP growth** is a priced systematic risk factor explaining cross-sectional equity returns.
* *Factor shares (profits vs. wages):* Greenwald et al. (2019) decompose the massive rise in U.S. market equity since 1989 and show that **real economic growth explained only about 25%** of the gain, whereas shifts in **factor shares**—allocating a larger slice of corporate output to after-tax corporate profits rather than labor compensation—were the dominant fundamental driver. Consequently, rising `DSPIC96` has an **ambiguous net effect** on stocks: higher household income boosts consumer-facing revenues, but if driven by labor-share gains that compress profit margins, it reduces aggregate equity value.
* *Income-consumption-wealth ratios:* `DSPIC96` becomes predictive when combined with consumption and aggregate wealth. Lettau and Ludvigson (2001) show that the cointegrating residual (`cay`) forecasts aggregate stock returns, while Santos and Veronesi (2006) show that the **ratio of labor income to total consumption** predicts 1-to-4-year returns better than the dividend yield alone because it shifts how much consumption risk investors hedge through equities.



---

## Narrowing the Field: A Replicable Shortlist

Empirical screening studies warn against overfitting macro models. Testing 17 U.S. macro announcements, Flannery and Protopapadakis (2002) narrowed significant equity movers to **six releases**: three nominal (**CPI, PPI, and a monetary aggregate**) and three real (**balance of trade, employment report, and housing starts**). Similarly, Chen et al. (1986) established that priced systematic risk concentrates in **industrial production growth, inflation surprises, corporate credit spreads, and the yield-curve term spread**. Most importantly, Goyal et al. (2024) re-tested dozens of widely cited macro equity predictors through 2022 and confirmed that **the vast majority fail out-of-sample**, leaving only a small subset—such as **short-term Treasury yields** and the **aggregate investment rate**—with historically consistent predictive power.

If you are building an analytical or econometric framework to map macro variables to stock indexes or company groups, narrow your inputs to **five transformed variables** rather than raw macro levels:

1. **Monetary & Rate Surprises + Short-Term Yields:** Use policy-rate *surprises* (e.g., fed funds futures changes or interbank-rate shocks) for short-horizon index moves, and short-term Treasury yields / yield-curve slope for discount-rate regimes (Bernanke & Kuttner, 2005; Goyal et al., 2024).
2. **Corporate Credit Spreads / Excess Bond Premium:** Track Baa–Treasury spreads or the Gilchrist–Zakrajšek EBP as the fastest real-time proxy for financial-sector credit contraction (Chen et al., 1986; Gilchrist & Zakrajšek, 2012).
3. **Multi-Year Private Credit-to-GDP Growth (3-to-5-Year Change):** Use the medium-term *acceleration* in household and bank credit relative to GDP—not the static level—to flag negative future expected returns and crash risk, especially in financial and consumer-cyclical stocks (Baron & Xiong, 2017; Mian et al., 2017; Hwang & Lee, 2026).
4. **Corporate Profit Share & Scaled Income Ratios:** Pair `DSPIC96` with personal consumption and corporate after-tax profits (`E/Y`) rather than regressing stock prices on raw `DSPIC96` or GDP (Lettau & Ludvigson, 2001; Santos & Veronesi, 2006; Greenwald et al., 2019).
5. **Sovereign Debt-to-GDP Change (`GFDEGDQ188S`) for Cross-Sectional & Long-Horizon Risk:** Use sustained fiscal debt expansion to assess long-horizon return drag, capex crowding out among large investment-grade issuers, and valuation pressure on R&D-heavy growth sectors (Graham et al., 2014; Croce et al., 2019; Wisniewski & Jackson, 2021).

---

## References

Angrick, S., & Yoshino, N. (2020). From window guidance to interbank rates: Tracing the transition of monetary policy in Japan and China. *International Journal of Central Banking*, 16(3), 279–316.

Baron, M., & Xiong, W. (2017). Credit expansion and neglected crash risk. *The Quarterly Journal of Economics*, 132(2), 713–764. [https://doi.org/10.1093/qje/qjx004](https://doi.org/10.1093/qje/qjx004)

Bernanke, B. S., & Kuttner, K. N. (2005). What explains the stock market's reaction to Federal Reserve policy? *The Journal of Finance*, 60(3), 1221–1257. [https://doi.org/10.1111/j.1540-6261.2005.00760.x](https://doi.org/10.1111/j.1540-6261.2005.00760.x)

Chen, N.-F., Roll, R., & Ross, S. A. (1986). Economic forces and the stock market. *The Journal of Business*, 59(3), 383–403. [https://doi.org/10.1086/296344](https://doi.org/10.1086/296344)

Croce, M. M., Nguyen, T. T., Raymond, S., & Schmid, L. (2019). Government debt and the returns to innovation. *Journal of Financial Economics*, 132(3), 205–225. [https://doi.org/10.1016/j.jfineco.2018.11.010](https://doi.org/10.1016/j.jfineco.2018.11.010)

Flannery, M. J., & Protopapadakis, A. A. (2002). Macroeconomic factors do influence aggregate stock returns. *The Review of Financial Studies*, 15(3), 751–782.

Fukumoto, T., Higashi, M., Inamura, Y., & Kimura, T. (2010). *Effectiveness of window guidance and financial environment—In light of Japan's experience of financial liberalization and a bubble economy* (Bank of Japan Review, 2010-E-4). Bank of Japan.

Gilchrist, S., & Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review*, 102(4), 1692–1720. [https://doi.org/10.1257/aer.102.4.1692](https://doi.org/10.1257/aer.102.4.1692)

Goyal, A., Welch, I., & Zafirov, A. (2024). A comprehensive 2022 look at the empirical performance of equity premium prediction. *The Review of Financial Studies*, 37(11), 3490–3557.

Graham, J., Leary, M. T., & Roberts, M. R. (2014). *How does government borrowing affect corporate financing and investment?* (NBER Working Paper No. 20581). National Bureau of Economic Research. [https://doi.org/10.3386/w20581](https://doi.org/10.3386/w20581)

Greenwald, D. L., Lettau, M., & Ludvigson, S. C. (2019). *How the wealth was won: Factor shares as market fundamentals* (NBER Working Paper No. 25769). National Bureau of Economic Research.

Hwang, K., & Lee, J. (2026). The impact of household debt on economic growth via consumption: Evidence from South Korea and China. *Journal of Asian and African Studies*, 61(6), 4974–4996. [https://doi.org/10.1177/00219096261437668](https://doi.org/10.1177/00219096261437668)

Lettau, M., & Ludvigson, S. (2001). Consumption, aggregate wealth, and expected stock returns. *The Journal of Finance*, 56(3), 815–849. [https://doi.org/10.1111/0022-1082.00347](https://doi.org/10.1111/0022-1082.00347)

Li, H., Ni, J., Xu, Y., & Zhan, M. (2021). Monetary policy and its transmission channels: Evidence from China. *Pacific-Basin Finance Journal*, 68, 101621. [https://doi.org/10.1016/j.pacfin.2021.101621](https://doi.org/10.1016/j.pacfin.2021.101621)

Mian, A., Sufi, A., & Verner, E. (2017). Household debt and business cycles worldwide. *The Quarterly Journal of Economics*, 132(4), 1755–1817. [https://doi.org/10.1093/qje/qjx017](https://doi.org/10.1093/qje/qjx017)

Ritter, J. R. (2005). Economic growth and equity returns. *Pacific-Basin Finance Journal*, 13, 489–503. [https://doi.org/10.1016/j.pacfin.2005.07.001](https://doi.org/10.1016/j.pacfin.2005.07.001)

Santos, T., & Veronesi, P. (2006). Labor income and predictable stock returns. *The Review of Financial Studies*, 19(1), 1–44.

Vassalou, M. (2003). News related to future GDP growth as a risk factor in equity returns. *Journal of Financial Economics*, 68(1), 47–73.

Welch, I., & Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *The Review of Financial Studies*, 21(4), 1455–1508. [https://doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014)

Wisniewski, T. P., & Jackson, P. M. (2021). Government debt expansion and stock returns. *International Journal of Finance & Economics*, 26(4), 5017–5030. [https://doi.org/10.1002/ijfe.2052](https://doi.org/10.1002/ijfe.2052)
