# Zoho CRM Connector for Rust

`dex-connector-zoho-crm` provides typed Dex Steps for reading Zoho CRM v8 records and field metadata. The Steps use the connector's hosted OAuth methods across all seven supported Zoho data centers.

| Runnable Flow | Operation |
| --- | --- |
| [find_records](examples/find_records.rs) | Find records by field filters using COQL. |
| [get_record](examples/get_record.rs) | Fetch a record by module and ID. |
| [list_modified_records](examples/list_modified_records.rs) | Page through modified records using a timestamp and record ID watermark. |
| [list_module_fields](examples/list_module_fields.rs) | Fetch configured field metadata for a module. |

Create a Zoho CRM connection named `zoho-crm-sales` using the appropriate data center. For a local Worker, set `DEX_CONNECTOR_CONFIG_FILE` to the private Dex Web connection configuration file. A hosted Worker uses the Dex `DEX_PROJECT_*` environment. Set `DEX_FLOW_SERVICE_ADDRESS` if the Dex service differs from `127.0.0.1:8801`. Start the Worker from this package directory with `cargo run --example get_record` or one of the other example names above. [Zoho CRM OAuth setup](../README.md#zoho-setup)

Run the Go-recorded HTTP scenarios and generated authorization agreement cases with `cargo test --locked --tests`. With a Dex dev server running, use `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --examples -- --ignored` to verify that each Flow retries an HTTP 503 and returns the expected output. Those tests use synthetic credentials and a local HTTP responder. Zoho account authorization and live CRM responses remain unverified.

Until `dex-connectors-sdk` 0.1.0 is published, append `--config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'` to the Cargo commands to build against the SDK in this checkout.
