# Google Calendar Connector for Rust

`dex-connector-google-calendar` provides typed Dex Steps for reading events and checking availability through the Google Calendar v3 API. The Steps support both Google OAuth and Workspace domain-wide delegation.

| Dex Step factory | Runnable Flow | Behavior |
| --- | --- | --- |
| `new_list_events_step` | [list_events](examples/list_events.rs) | Lists a page of events overlapping a bounded window. |
| `new_get_event_step` | [get_event](examples/get_event.rs) | Reads one event by ID. |
| `new_query_free_busy_step` | [query_free_busy](examples/query_free_busy.rs) | Checks busy intervals for up to 50 calendars. |

Create the `google-calendar-scheduler` connection with the desired authorization method. For a local Worker, set `DEX_CONNECTOR_CONFIG_FILE` to the private Dex Web connection configuration file. A hosted Worker uses the project's `DEX_PROJECT_*` environment. Start `cargo run --example list_events` or another example in the table from this directory. Set `DEX_FLOW_SERVICE_ADDRESS` when the Dex service differs from `127.0.0.1:8801`. [Google Calendar authorization setup](../README.md#authorization)

Run `cargo test --locked --tests` for Go-recorded scenarios and authorization agreement tests. With a Dex dev server running, run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --examples -- --ignored` to test the runnable Flows with a local Calendar responder. Google OAuth consent, Workspace token minting against Google, and live Calendar API calls remain unverified.

Until Rust Connector SDK 0.1.0 is published, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'` to the Cargo commands to use the SDK source in this checkout.
