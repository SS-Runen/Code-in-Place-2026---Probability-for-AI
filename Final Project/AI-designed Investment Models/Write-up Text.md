# Month-to-month Changes in Prices of Publicly Traded Stocks

Joachim R. · Probability for AI, Fall 2026

## The question

Write one paragraph. What do you want to know, and who would care about the
answer? If you made a guess before you looked ("I was 70% sure that..."), say
it here.

I wanted to know what publicly available measures of business and economic performance could be processed to predict the monthly highest and lowest prices of a company's publicly traded stock. I chose to predict the highest and lowest stock price of each month to avoid the noisy hourly and daily changes to stock prices. The one-month time periods between prices to predict made this exercise potentially useful without having to check stock prices every day. Limiting the time period to one month was also my way of reducing the mathematics and statistics skills required to make good predictions. When I started, I was confident that inflation-adjusted or "real" measures of economic performance (e.g., inflation-adjusted GDP growth, real disposable income per capita) and business profitability (e.g., operating profit, return on assets, debt ratios) would have strong causal links with or at least serve as good predictors of the highest and lowest price of a stock for a given month. I was very confident that cases in which one or a combination of features that included two or more of those metrics did not predict stock price changes were outliers. At the start, my opinion was that the proportion of months in which one or a combination of those metrics would not be good price predictors was 10% or less.

I used Anthropic's Fable 5.2 model with Claude Desktop moderately and heavily used Google's Gemini 4 Neon, Hydrogen, and Helium models with Google Antigravity as substitutes for the Coding Agent provided during the PAI 2026 guided assignments. After selecting what data sources and metrics I wanted, I trusted the models to extract, process, and check the integrity of the data according to my prompts. I asked the models to perform checks of data completenes and other data integrity checks. I read the reports and results of the models but did not the code they ran. I also used the Gemini 4 models to check for necessary pre-processing steps to make the metrics suitable for processing by the models I specified.

## The data

Say exactly where it came from, how much of it there is, and anything you
left out and why.

The data came from publicly available US SEC (United States Securities and Exchange Commission), and TWSE (Taiwan Stock Exchange) data. Many exchanges had vague or prohibitive terms of use that disallowed sharing data or information "derived from" data on their sites with "third parties" unless they gave written consent. US and TWSE company stock prices make up all the price data because they were the most complete series from the most permissive information sources I could find. Data on economic and business performance is biased toward "complete" data sources since I needed the economic and business performance data to answer my question. I accepted the risk that my models would not cover times where too many potential input features could not be calculated or extracted.

## The model

Write the probabilistic story step by step, and its parameters in words. For
example, "Each morning is late with chance θ₁ if it rains, θ₂ if not." Then
say how you found the parameters: by climbing the score, from a formula, or by
simulation.

I asked AI for a prediction "target" that quantified the change to a stock's price relative to the previous month and which also quantified the highest and lowest stock price for a month adjusted for the stock value. Adjustments were made so that the raw change in price was measured proportionately against the stock price. If raw changes to stock price were used as a metric, a one-dollar change to a ten-dollar stock would could be treated similarly to a one-dollar change to a hundred-dollar stock. The AI proposed a pair of numbers denoted $m$ and $w$.

I consider stock prices a continuous quantity that can take on an uncountably infinite number of values. The measure of price change are logarithms of ratios calculated from stock prices, so I assumed that the target values to predict, $(m, n)$, were also continuous values. I did not choose a distribution model for the relationship between the metrics and prices. My intent was to use a small neural network to learn parameters that modelled the relationship between the measures and the quantifications of stock price change. I did assume that the values of the metrics during periods of economic and business stability were normally distributed. I chose the normal distribution as the most suitable distribution to model the economic and business measures' values. It is a continuous distribution that may be used to approximate some other distributions. It is a good de-facto assumed distribution because the values observed by measuring real-life events often occur according to a normal probability distribution. I also believed using the normal distribution would keep my model explainable or paritally explainable given my skill level in December 2026, despite the AI models' credible warnings that they had empirical evidence that my assumption about normality did not "hold."

During periods of stable economic and business operation, I expected a percentage of the values of economic and business "measures" or performance "metrics" I guessed were good predictors of stock prices to remain within a threshold of probability. The percentage of economic and business measures within the threshold was a trainable parameter I initially set at 80%. I did not model this with a binomial distirubtion since many of the metrics I used as input features were highly correlated, failing the requirement to have independent identically distributed Bernoulli trials to model the number of target events or "successes" using a binomial distribution. The thershold at which a measure's value was considered "normal" is also a trainable parameter that I initially set at 80%. My intent was to initially treat any measure value that was so low it only had a ten percent or less chance of being that low lower as abnormal. I also intended to initially treat metric values that were so high that there was only a 10% or less chance of being that high or higher as abnormal. I assumed that each economic and business metric had its own normal distribution. According to that assumption, the values of each economic and business metric were governed by probabilities normally distributed around a mean approximated by the a mean value calculated during a baseline period of economic stability. The variance of each economic or business measure was estimated based on the same period. If a sufficient percentage of economic or business metrics performance metrics crossed the threshold, my model would assign a multiple with an initial value randomly assigned but guaranteed to be greater than one to each metric that crossed the threshold. My intent was to force the model to adjust its predictions more based on the abnormal metrics. The multiples corresponding to each measure were also trainable parameters.

## The test

Say how you checked your answer on data your model never saw: your locked
test set, how big it was, and when you opened it.

Models were scored based on their predictions of the highest and lowest price of a given month. The main training data set time period was capped at December 2018 (2018-12). I wanted to test if I could find a model that could correctly predict stock prices despite the COVID-19, 2022 Russia-Ukraine War, AI-era (approximately 2023) and 2025 US-Israel-Iran War shocks. I scored models on several cut-offs. One scoring round was one models trained on data up to 2018-12 with data from 2019-01 (January 2019) up to 2026-11 (November 2026). Another scoring 

## Results

Show one or two figures, each with a caption that says what to see in it.
Give the numbers with their units.

## How sure are you?

Say how sure you are of your answer, and why. What would change your mind? If
you made a guess at the start, were you right?

## Sources

List every dataset and outside source.
