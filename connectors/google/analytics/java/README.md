# Google Analytics 4 for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/googleanalytics/AnalyticsWorker.java) registers six Flows on the static `google-analytics-4` connection. Configure Google OAuth, the Data API and the Admin API using the [connector setup guide](../README.md).

| Flow | Input | Result |
| --- | --- | --- |
| JavaGoogleAnalyticsRunReport | Property ID, dates, dimensions, metrics and optional limit and offset | One page of report rows and total row count |
| JavaGoogleAnalyticsRunRealtimeReport | Property ID, dimensions, metrics and optional minute range and limit | One page of realtime rows and total row count |
| JavaGoogleAnalyticsGetProperty | Property ID | Property name, display name, time zone and currency |
| JavaGoogleAnalyticsListProperties | Account ID and optional page size and token | Property metadata and next token |
| JavaGoogleAnalyticsListDataStreams | Property ID and optional page size and token | Stream identities and next token |
| JavaGoogleAnalyticsListAudiences | Property ID and optional page size and token | Audience identities, descriptions and next token |

Use numeric IDs. A zero page size requests 50 Admin API resources. A zero report limit requests 100 rows. Pass a returned page token to the next Admin API request. The default realtime window covers the current minute and the preceding 29.

From this directory, start the Worker with the Dex project connection available.

```sh
./gradlew --include-build ../../../../sdkjava analyticsWorker
```

Run the Go-recorded cases and OAuth refresh tests with `./gradlew --include-build ../../../../sdkjava check`. Start Dex, set `DEX_FLOW_SERVICE_ADDRESS`, and run `./gradlew --include-build ../../../../sdkjava dexDevTest` to exercise all six Flows with local Data and Admin API servers. Inspect an example graph with the following command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/googleanalytics/RunRealtimeReportFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/ga4-java-realtime
```
