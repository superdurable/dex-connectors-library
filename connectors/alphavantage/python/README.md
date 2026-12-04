# Alpha Vantage connector for Python

Install with `pip install dex-connector-alphavantage==0.2.0`. The package
requires `dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and
implements all six manifest Queries with
the same branches, defaults, and failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `getGlobalQuote` | `new_get_global_quote_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getTimeSeriesDaily` | `new_get_time_series_daily_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

| `searchSymbols` | `new_search_symbols_step` | `found` | `providerRejected`, `invalidResponse`, `defect` |
| `getCurrencyExchangeRate` | `new_get_currency_exchange_rate_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getMarketStatus` | `new_get_market_status_step` | `found` | `providerRejected`, `invalidResponse`, `defect` |
| `getTopGainersLosers` | `new_get_top_gainers_losers_step` | `found` | `providerRejected`, `invalidResponse`, `defect` |

The quote and daily-series Queries take a ticker symbol of 1 to 25 letters, digits, `.`, `_`, or `-`.
Alpha Vantage reports problems in HTTP 200 bodies: a `Note`, or an
`Information` message about rate limits, call frequency, or requests per day,
retries as a rate limit; another `Information` or an `Error Message` selects
`providerRejected`; an empty quote or series selects `notFound`. HTTP 404 selects `notFound` for quote, daily series, and currency exchange. The other Queries select `providerRejected`. HTTP 408, 429, 5xx, and transport failures retry. The daily
series is returned newest day first.

## Authorization

Create a Dex Web connection named `alphavantage` as described in the
[connector README](../README.md#authorization). Alpha Vantage accepts the API
key only as the `apikey` query parameter, so the key is part of each request
URL; it is resolved for every attempt.

## Example

[`examples/demo`](examples/demo/flow.py) reads a quote and records it. Run the
Worker with `uv run python -m examples.demo.worker` after `dexcli dev` has
loaded a project containing the `alphavantage` connection.

## Tests

`alphavantagemock.Mock` scripts all six Queries and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

## Market data examples

These five Flows use the `alphavantage` connection. The example Worker registers them alongside the quote Flow.

| Operation | Runnable Flow | Flow input |
| --- | --- | --- |
| `getTimeSeriesDaily` | [AlphaVantageGetTimeSeriesDailyPython](examples/demo/get_time_series_daily.py) | `{"symbol":"IBM"}` |
| `searchSymbols` | [AlphaVantageSearchSymbolsPython](examples/demo/search_symbols.py) | `{"keywords":"IBM"}` |
| `getCurrencyExchangeRate` | [AlphaVantageGetCurrencyExchangeRatePython](examples/demo/get_currency_exchange_rate.py) | `{"fromCurrency":"USD","toCurrency":"JPY"}` |
| `getMarketStatus` | [AlphaVantageGetMarketStatusPython](examples/demo/get_market_status.py) | `{"region":"United States"}` |
| `getTopGainersLosers` | [AlphaVantageGetTopGainersLosersPython](examples/demo/get_top_gainers_losers.py) | `{"limit":2}` |

Custom connections upgrading to 0.2.0 must provide all six operations. The generated mock supplies defaults for each.

With a local Dex service running, use `uv run pytest -q examples/demo/market_data_integration_test.py` to exercise each Flow against a loopback provider that rate-limits the first attempt.

From the package directory, generate the strict Flow Definition Graph for a market-data example with `uv run dexcli visualize examples/demo/search_symbols.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --open=false --out /tmp/alphavantage-search-symbols`.
