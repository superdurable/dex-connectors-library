# Pipedrive for Rust

The Rust package reads, creates, and updates persons, organizations, and
deals and upserts persons and organizations. Search returns partial records and list returns full records.
Use a Dex project connection named `pipedrive` with either a personal API token
or company OAuth. The [connector guide](../README.md#authentication) describes
both authorization paths and the endpoint and response size settings.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Get a record](examples/get_object.rs) | Collection and record ID | Full record with standard and custom JSON fields |
| [Search records](examples/search_objects.rs) | Collection, search term, optional filters and cursor | Page of partial records and a continuation cursor |
| [List records](examples/list_objects.rs) | Collection, optional filters and cursor | Page of full records and a continuation cursor |
| [Create a record](examples/create_object.rs) | Collection, naming field, and optional standard or custom fields | Created CRM record |
| [Update a record](examples/update_object.rs) | Collection, record ID, and standard or custom fields to set | Updated CRM record |
| [Upsert a record](examples/upsert_object.rs) | Person email or organization name, plus the fields to set | CRM record and whether the current attempt created it |

Use `persons`, `organizations`, or `deals` for the collection. Pass
`next_cursor` into the next search or list. List update filters accept RFC 3339
timestamps. Record IDs are decimal strings, and custom JSON field values
retain their original numeric precision.

Update sets absolute values. A retry applies the same PATCH when its previous
outcome is unknown. Create retries failures that were provably refused and
caps possible sends when the outcome is unknown. A later attempt reads back
a saved provider ID. The `uncertain` branch indicates that the record may exist.

Upsert searches for an exact identity before creating a record. More than one
match before a possible create selects `multipleMatches`. After an accepted
create returns an unreadable response, the Step searches for the identity and
reads back the record. If it saves the ID, retries continue from that ID.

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
retried and the returned record or page matches the Go recording. The create
example also verifies that three unconfirmed sends select `uncertain`. The
upsert example verifies that a retry after read-back fails uses the saved
ID and does not send another POST. The
visualizer reports an unresolved SDK Step type. The Worker tests exercise that
Step. OAuth renewal and company routing are exercised with simulated exchanges.
Live Pipedrive authorization and API requests remain unverified.
