# Qichacha Rust connector

Look up a mainland enterprise by its exact name or unified social credit code. The result contains its registered name, credit code when available, and registration status. The application must have API 410 entitlement. The connector signs each lookup with the application key, signing secret and current Unix timestamp. Each attempt may be billed.

The [example Flow](examples/get_enterprise_basic_details.rs) uses the `qichacha` connection, completes on `fetched` and leaves the other branches unwired. Follow the [connection guide](../README.md#configure-the-java-and-rust-examples-in-dex-web) to save the provider credentials. The Worker resolves them on each attempt. Supply the hosted project environment or set `DEX_CONNECTOR_CONFIG_FILE` to the local project file shown by Dex Web.

With Dex running and `DEX_FLOW_SERVICE_ADDRESS` set, start the Worker from this directory.

```sh
cargo run --example get_enterprise_basic_details
```

Start `RustQichachaGetEnterpriseBasicDetails` with `{"keyword":"示例科技有限公司"}`. Generate its FDG 2.0 graph and run the provider and Worker tests from this checkout.

```sh
dexcli visualize examples/get_enterprise_basic_details.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/qichacha-rust-flow
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

The tests check Go-recorded requests and outcomes. The Worker example completes against a local provider after a retry on a real Dex service. Live authorization and billing are unverified.
