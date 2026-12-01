# Pipedrive for Rust

The Rust package supports reading a person, organization, or deal by ID,
searching one page of partial records, and listing one page of full records.
Use a Dex project connection named `pipedrive` with either a personal API token
or company OAuth. The [connector guide](../README.md#authentication) describes
both authorization paths and the endpoint and response size settings.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get a record](examples/get_object.rs) | Collection and record ID | Full record with standard and custom JSON fields |
| [Search records](examples/search_objects.rs) | Collection, search term, optional filters and cursor | Page of partial records and a continuation cursor |
| [List records](examples/list_objects.rs) | Collection, optional filters and cursor | Page of full records and a continuation cursor |

Use `persons`, `organizations`, or `deals` for the collection. Pass
`next_cursor` into the next search or list. List update filters accept RFC 3339
timestamps. Record IDs are decimal strings, and custom JSON field values
retain their original numeric precision.

Run a Worker against a configured Dex development service with the project
connection environment set.

```sh
cargo run --example get_object --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'
```

The checkout currently supplies the Rust connector SDK. Set
`DEX_FLOW_SERVICE_ADDRESS` to the development service and run the complete test
suite from this directory.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"'
dexcli visualize examples/get_object.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/pipedrive-rust-get-object
```

Each Flow's Worker test uses a loopback HTTP fixture and checks that a 503 is
retried and the returned record or page matches the Go recording. The
visualizer reports an unresolved SDK Step type. The Worker tests exercise that
Step. OAuth renewal and company routing are exercised with simulated exchanges.
Live Pipedrive authorization and API requests remain unverified.
