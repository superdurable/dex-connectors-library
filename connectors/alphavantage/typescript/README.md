# Alpha Vantage TypeScript connector

`@superdurable/connector-alphavantage` provides all six market-data Queries in version 0.2.0. It uses Connector SDK 0.13.0 and Dex 1.45.4 or later. Each Query resolves the API key per attempt and preserves price and volume strings. The package exports generated operation Step factories, definitions,
models, and scripted mocks through `alphavantagemock`.

Install with `npm install @superdurable/connector-alphavantage`. The
[runnable demo](examples/demo/README.md) shows the static `alphavantage`
connection and a real Dex Worker. It wires only `found`; optional branches
fail the Flow if selected. Provider reads retry on HTTP 429, 408, 5xx,
transport errors, and Alpha Vantage rate limit notices.

Configure Dex Web Connections with the secret `api_key` from
[Alpha Vantage API key support](https://www.alphavantage.co/support/api-key/).
The provider requires this key in the `apikey` URL query parameter; treat
HTTP request URL logs as secret-bearing. Leave `baseUrl`, `timeout`, and
`maxResponseBytes` blank for their manifest defaults. The package resolves
the key at call time and never stores it in Flow input or output.

From this directory, run `npm ci && npm run check`. Conformance tests replay
the Go recording at `conformance/connectors/alphavantage/scenarios.json`.
Run `npm run integration:demo` against `dexcli dev` for a credential-free,
real Worker and Client check. Live Alpha Vantage authorization and provider quota response variants require a provider account.

## Market data examples

These five Flows use the `alphavantage` connection. The example Worker registers them alongside the quote Flow.

| Operation | Runnable Flow | Flow input |
| --- | --- | --- |
| `getTimeSeriesDaily` | [AlphaVantageGetTimeSeriesDailyTypeScript](examples/demo/get-time-series-daily.ts) | `{"symbol":"IBM"}` |
| `searchSymbols` | [AlphaVantageSearchSymbolsTypeScript](examples/demo/search-symbols.ts) | `{"keywords":"IBM"}` |
| `getCurrencyExchangeRate` | [AlphaVantageGetCurrencyExchangeRateTypeScript](examples/demo/get-currency-exchange-rate.ts) | `{"fromCurrency":"USD","toCurrency":"JPY"}` |
| `getMarketStatus` | [AlphaVantageGetMarketStatusTypeScript](examples/demo/get-market-status.ts) | `{"region":"United States"}` |
| `getTopGainersLosers` | [AlphaVantageGetTopGainersLosersTypeScript](examples/demo/get-top-gainers-losers.ts) | `{"limit":2}` |

Custom connections upgrading to 0.2.0 must provide all six operations. The generated mock supplies defaults for each.

With a local Dex service running, use `npm run integration:market` to exercise each Flow against a loopback provider that rate-limits the first attempt.
