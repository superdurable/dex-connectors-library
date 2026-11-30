# Mixpanel for Java

Use the package `io.superdurable:dex-connector-mixpanel:0.1.0`. The four typed Step factories use the static Dex Web connection `mixpanel`. Configure its service account and project ID using the [authorization guide](../README.md#authorization). The client resolves credentials on each attempt.

| Example | Flow type | Happy branch |
| --- | --- | --- |
| [trackEvent](examples/io/superdurable/dexconnectors/mixpanel/TrackEventFlow.java) | `JavaMixpanelTrackEvent` | `imported` |
| [exportEvents](examples/io/superdurable/dexconnectors/mixpanel/ExportEventsFlow.java) | `JavaMixpanelExportEvents` | `exported` |
| [queryProfiles](examples/io/superdurable/dexconnectors/mixpanel/QueryProfilesFlow.java) | `JavaMixpanelQueryProfiles` | `queried` |
| [listSavedCohorts](examples/io/superdurable/dexconnectors/mixpanel/ListSavedCohortsFlow.java) | `JavaMixpanelListSavedCohorts` | `listed` |

`trackEvent` derives a 36-character `$insert_id` from the Dex call identity. Resends keep the original event, time, distinct ID, and insert ID. `exportEvents` accepts an inclusive date range of at most 30 days and a limit from 1 to 100. Each result contains the event and its identity fields. `queryProfiles` preserves the provider’s decimal spelling for numeric profile IDs. `listSavedCohorts` validates the complete response before returning up to the requested limit (1 to 1000).

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Load the project settings for the [SDK](../../../sdkjava/README.md). Run the example Worker and generate the Flow Definition Graphs from this package directory.

```sh
./gradlew --include-build ../../../sdkjava mixpanelWorker

for source in examples/io/superdurable/dexconnectors/mixpanel/*Flow.java; do
  dexcli visualize "$source" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/mixpanel-$(basename "$source" .java)"
done
```

The Worker registers all four examples. The FDG analyzer can report an unresolved SDK Step and an unreachable completion Step. The integration tests exercise each completion with a real Dex Worker. To display the manifest-backed connection and operations in Dex Web, generate the graphs from the [Python examples](../python/README.md#example) in the same rendering directory.

With Dex running, execute `./gradlew --include-build ../../../sdkjava test dexDevTest` to replay the [Go scenarios](../../../conformance/connectors/mixpanel/scenarios.json) and exercise all four examples against a local Mixpanel HTTP service. Each example checks the result after a 503 retry.
