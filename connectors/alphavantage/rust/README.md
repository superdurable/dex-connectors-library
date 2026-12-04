# Alpha Vantage connector for Rust

All six market-data Queries preserve Alpha Vantage’s decimal price strings. Configure the named `alphavantage` connection using the [authorization guide](../README.md#authorization). The client resolves the API key for each attempt. Alpha Vantage requires the key in the request URL, so keep full request URLs out of logs.

The examples wire the `found` branch. A quote, daily series, or exchange rate can also select `notFound`. A provider rate-limit notice in a successful HTTP response retries the Query. Market status validates every venue before filtering by region, and the market movers Query validates every entry before applying the limit to each list.

| Flow | Example input |
| --- | --- |
| [RustAlphaVantageGetGlobalQuote](examples/get_global_quote.rs) | `{"symbol":"IBM"}` |
| [RustAlphaVantageGetTimeSeriesDaily](examples/get_time_series_daily.rs) | `{"symbol":"IBM"}` |
| [RustAlphaVantageSearchSymbols](examples/search_symbols.rs) | `{"keywords":"IBM"}` |
| [RustAlphaVantageGetCurrencyExchangeRate](examples/get_currency_exchange_rate.rs) | `{"fromCurrency":"USD","toCurrency":"JPY"}` |
| [RustAlphaVantageGetMarketStatus](examples/get_market_status.rs) | `{"region":"United States"}` |
| [RustAlphaVantageGetTopGainersLosers](examples/get_top_gainers_losers.rs) | `{"limit":2}` |

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web. From the Rust package directory run the tests and start the Worker for the chosen example.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example search_symbols
```

Generate the search example’s FDG 2.0 graph from this directory. Substitute the corresponding source file from the table to inspect another Query.

```sh
dexcli visualize examples/search_symbols.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/alphavantage-rust-search
```

Provider conformance tests compare requests, outputs, branches, and retry decisions against the Go recordings. Each example integration test uses a real Dex Worker and a loopback provider that rate-limits the first call. Live market data and account entitlements require an authorized Alpha Vantage account.

The CLI currently reports unresolved SDK Step types in native graphs. To display all six bindings in Dex Web Connections, generate the corresponding [TypeScript example graphs](../typescript/examples/demo/README.md).
