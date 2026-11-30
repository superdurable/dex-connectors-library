# OKKI connector for Rust

The [customer field Flow](examples/list_customer_fields.rs) registers the `listCustomerFields` Query on the project's `okki` connection. Start `RustOkkiListCustomerFields` with `{}`. The `listed` branch returns at most 500 field definitions in provider order. Each definition contains the ID as text, the label, and the numeric type code.

Follow the [connection guide](../README.md#connection) to register the company client ID and secret in Dex Web. The project provider exchanges them for a company-scoped token and persists its expiry. An expired token can be renewed after HTTP 401. The Query repeats the read at most once per attempt with the replacement. HTTP 429, 408, server errors, and provider codes of 500 or higher use the Step retry policy.

From this directory, start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the service address and supply the saved project through `DEX_CONNECTOR_CONFIG_FILE`. Build, test and start the Worker with

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_customer_fields
```

Generate the FDG 2.0 graph with

```sh
dexcli visualize examples/list_customer_fields.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/okki-rust-fields
```

The static graph analyzer reports an unresolved connector Step. The real-Dex test exercises the company token grant, expiry, 401 renewal and a 503 retry using a local provider fixture. Live OKKI authorization and tenant metadata remain unverified.
