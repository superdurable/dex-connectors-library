# Google Calendar Connector for Rust

`dex-connector-google-calendar` provides typed Dex Steps for reading, creating, and updating events and checking availability through the Google Calendar v3 API. The Steps support both Google OAuth and Workspace domain-wide delegation.

| Dex Step factory | Runnable Flow | Behavior |
| --- | --- | --- |
| `new_list_events_step` | [list_events](examples/list_events.rs) | Lists a page of events overlapping a bounded window. |
| `new_get_event_step` | [get_event](examples/get_event.rs) | Reads one event by ID. |
| `new_create_event_step` | [create_event](examples/create_event.rs) | Creates a timed or all-day event under a stable ID. |
| `new_update_event_step` | [update_event](examples/update_event.rs) | Reads the current event and patches selected fields with its ETag. |
| `new_query_free_busy_step` | [query_free_busy](examples/query_free_busy.rs) | Checks busy intervals for up to 50 calendars. |

Create the `google-calendar-scheduler` connection with the desired authorization method. For a local Worker, set `DEX_CONNECTOR_CONFIG_FILE` to the private Dex Web connection configuration file. A hosted Worker uses the project's `DEX_PROJECT_*` environment. Start `cargo run --example list_events` or another example in the table from this directory. Set `DEX_FLOW_SERVICE_ADDRESS` when the Dex service differs from `127.0.0.1:8801`. [Google Calendar authorization setup](../README.md#authorization)

For writes, choose a writable calendar in the Google Calendar picker or enter `primary` for the authorized account. Supply a nonblank title and both boundaries when creating an event. A timed boundary takes an RFC 3339 timestamp with an explicit offset and an IANA time zone. An all-day boundary takes a YYYY-MM-DD date, with an exclusive end and no time zone. Omit the create event ID to derive one from the Dex Call ID. An explicit ID must contain 5 to 1024 lowercase base32hex characters. Supply the Calendar event ID when updating. Go and Rust use the same ID for recovery, and Rust requires an ETag before dispatching a patch.

A write sends no guest notifications when `sendUpdates` is blank. Set it to `all` or `externalOnly` if the event should notify all guests or only guests outside Google Calendar, respectively. An update leaves omitted fields as they are. An empty description or guest list clears that field. [Google Calendar event and guest configuration](../README.md)

Generate either write example's Flow Definition Graph from this directory with `dexcli visualize examples/create_event.rs --open=false --json --out -` or the corresponding `examples/update_event.rs` command.

Run `cargo test --locked --tests` for Go-recorded scenarios and authorization agreement tests. With a Dex dev server running, run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --examples -- --ignored` to test the runnable Flows with a local Calendar responder. Google OAuth consent, Workspace token minting against Google, and live Calendar API calls remain unverified.

Until Rust Connector SDK 0.1.0 is published, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'` to the Cargo commands to use the SDK source in this checkout.
