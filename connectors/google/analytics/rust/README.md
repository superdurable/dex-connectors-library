# Google Analytics 4 for Dex Rust

The six example Workers load the static `google-analytics-4` OAuth connection. Follow the [connector setup guide](../README.md) to enable the Data and Admin APIs, configure the redirect URI and authorize the Google account.

| Example | Input | Result |
| --- | --- | --- |
| [run_report](examples/run_report.rs) | Numeric property ID, inclusive dates, dimensions, metrics, limit and offset | Ordered rows and total matching row count |
| [run_realtime_report](examples/run_realtime_report.rs) | Property ID, dimensions, metrics, minute range and limit | Realtime rows and total matching row count |
| [get_property](examples/get_property.rs) | Property ID | Name, display name, time zone and currency |
| [list_properties](examples/list_properties.rs) | Numeric account ID, page size and page token | Property metadata and next page token |
| [list_data_streams](examples/list_data_streams.rs) | Property ID, page size and page token | Stream identities, display names, types and next page token |
| [list_audiences](examples/list_audiences.rs) | Property ID, page size and page token | Audience identities, display names, descriptions and next page token |

Both reports require at least one metric. A zero report limit requests 100 rows. With both realtime minute fields zero, the report includes the current minute and the preceding 29. A zero Admin API page size requests 50 resources. Use the returned token to continue.

Start a Worker with its project connection configured and Dex running. Use the example name from the table to select an operation.

```sh
cargo run --locked --example run_realtime_report
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server. The tests replay Go-recorded provider calls and OAuth refresh cases, and run the six examples through a real Worker with a loopback provider.

```sh
cargo test --locked --all-targets
dexcli visualize examples/run_realtime_report.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/ga4-rust-realtime
```
