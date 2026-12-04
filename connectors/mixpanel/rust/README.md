# Mixpanel for Rust

Use the package `dex-connector-mixpanel = "=0.1.0"`. The four typed Step factories use the static Dex Web connection `mixpanel`. Configure its service account and project ID using the [authorization guide](../README.md#authorization). The client resolves credentials on each attempt.

| Example | Flow type | Happy branch |
| --- | --- | --- |
| [trackEvent](examples/track_event.rs) | `RustMixpanelTrackEvent` | `imported` |
| [exportEvents](examples/export_events.rs) | `RustMixpanelExportEvents` | `exported` |
| [queryProfiles](examples/query_profiles.rs) | `RustMixpanelQueryProfiles` | `queried` |
| [listSavedCohorts](examples/list_saved_cohorts.rs) | `RustMixpanelListSavedCohorts` | `listed` |

`trackEvent` derives a 36-character `$insert_id` from the Dex call identity. Resends keep the original event, time, distinct ID, and insert ID. `exportEvents` accepts an inclusive date range of at most 30 days and a limit from 1 to 100. Each result contains the event and its identity fields. `queryProfiles` preserves the provider’s decimal spelling for numeric profile IDs. `listSavedCohorts` validates the complete response before returning up to the requested limit (1 to 1000).

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Load the project settings for the [SDK](../../../sdkrust/README.md). Run the example Worker and generate the Flow Definition Graphs from this package directory.

```sh
cargo run --example track_event

for source in examples/*.rs; do
  dexcli visualize "$source" --language rust --schema-version 2.0 --lint app --open=false --json --out "/tmp/mixpanel-$(basename "$source" .rs)"
done
```

Each example is a separate Worker. Select `track_event`, `export_events`, `query_profiles`, or `list_saved_cohorts` with `--example`. The FDG analyzer can report an unresolved SDK Step and an unreachable completion Step. The integration tests exercise each completion with a real Dex Worker. To display the manifest-backed connection and operations in Dex Web, generate the graphs from the [Python examples](../python/README.md#example) in the same rendering directory.

With Dex running, execute `cargo test --locked --all-targets` to replay the [Go scenarios](../../../conformance/connectors/mixpanel/scenarios.json) and exercise all four examples against a local Mixpanel HTTP service. Each example checks the result after a 503 retry.
