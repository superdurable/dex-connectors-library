# Alpha Vantage connector for Java

All six market-data Queries preserve Alpha Vantage’s decimal price strings. Configure the named `alphavantage` connection using the [authorization guide](../README.md#authorization). The client resolves the API key for each attempt. Alpha Vantage requires the key in the request URL, so keep full request URLs out of logs.

The examples wire the `found` branch. A quote, daily series, or exchange rate can also select `notFound`. A provider rate-limit notice in a successful HTTP response retries the Query. Market status validates every venue before filtering by region, and the market movers Query validates every entry before applying the limit to each list.

| Flow | Example input |
| --- | --- |
| [JavaAlphaVantageGetGlobalQuote](examples/io/superdurable/dexconnectors/alphavantage/GetGlobalQuoteFlow.java) | `{"symbol":"IBM"}` |
| [JavaAlphaVantageGetTimeSeriesDaily](examples/io/superdurable/dexconnectors/alphavantage/GetTimeSeriesDailyFlow.java) | `{"symbol":"IBM"}` |
| [JavaAlphaVantageSearchSymbols](examples/io/superdurable/dexconnectors/alphavantage/SearchSymbolsFlow.java) | `{"keywords":"IBM"}` |
| [JavaAlphaVantageGetCurrencyExchangeRate](examples/io/superdurable/dexconnectors/alphavantage/GetCurrencyExchangeRateFlow.java) | `{"fromCurrency":"USD","toCurrency":"JPY"}` |
| [JavaAlphaVantageGetMarketStatus](examples/io/superdurable/dexconnectors/alphavantage/GetMarketStatusFlow.java) | `{"region":"United States"}` |
| [JavaAlphaVantageGetTopGainersLosers](examples/io/superdurable/dexconnectors/alphavantage/GetTopGainersLosersFlow.java) | `{"limit":2}` |

## Run the examples

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Use the [Java SDK hosted-project setup](../../../sdkjava/README.md) to load the connection. The Worker registers all six Flows. From the Java package directory run

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava alphaVantageWorker
```

Generate the search example’s FDG 2.0 graph from this directory. Substitute the corresponding source file from the table to inspect another Query.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/alphavantage/SearchSymbolsFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/alphavantage-java-search
```

Provider conformance tests compare requests, outputs, branches, and retry decisions against the Go recordings. Each example integration test uses a real Dex Worker and a loopback provider that rate-limits the first call. Live market data and account entitlements require an authorized Alpha Vantage account.

The CLI currently reports unresolved SDK Step types in native graphs. To display all six bindings in Dex Web Connections, generate the corresponding [TypeScript example graphs](../typescript/examples/demo/README.md).
