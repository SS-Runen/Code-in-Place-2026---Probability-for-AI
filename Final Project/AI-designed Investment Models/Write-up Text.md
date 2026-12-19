# Month-to-month Changes in Prices of Publicly Traded Stocks

Joachim R. · Probability for AI, Fall 2026

## The question

Write one paragraph. What do you want to know, and who would care about the
answer? If you made a guess before you looked ("I was 70% sure that..."), say
it here.

I wanted to know what publicly available measures of business and economic performance could be processed to predict the monthly highest and lowest prices of a company's publicly traded stock. I chose to predict the highest and lowest stock price of each month to avoid the noisy hourly and daily changes to stock prices. The one-month time periods between prices to predict made this exercise potentially useful without having to check stock prices every day. Limiting the time period to one month was also my way of reducing the mathematics and statistics skills required to make good predictions. When I started, I was confident that inflation-adjusted or "real" measures of economic performance (e.g., inflation-adjusted GDP per capita, real disposable income per capita) and business profitability (e.g., operating profit, return on assets, debt ratios) would have strong causal links with or at least serve as good predictors of the highest and lowest price of a stock for a given month. I was very confident that cases in which one or a combination of features that included two or more of those metrics did not predict stock price changes were outliers. At the start, my opinion was that the proportion of months in which one or a combination of those metrics would not be good price predictors was 10% or less.

## The data

Say exactly where it came from, how much of it there is, and anything you
left out and why.

The data came from publicly available US SEC (United States Securities and Exchange Commission), and TWSE (Taiwan Stock Exchange) data. Many exchanges had vague or prohibitive terms of use that disallowed sharing data or information "derived from" data on their sites with "third parties" unless they gave written consent. US and TWSE company stock prices make up all the price data because they were the most complete series from the most permissive information sources I could find. Data on economic and business performance is biased toward "complete" data sources since I needed the economic and business performance data to answer my question. I accepted the risk that my models would not cover times where too many potential input features could not be calculated or extracted.

## The model

Write the probabilistic story step by step, and its parameters in words. For
example, "Each morning is late with chance θ₁ if it rains, θ₂ if not." Then
say how you found the parameters: by climbing the score, from a formula, or by
simulation.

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
