# Customer.io connector for Rust

The four runnable Flows use the [Customer.io App API connection](../README.md). Start the customer lookup with an email, the campaign list with an empty object, or the detail lookup with a positive campaign ID. The metrics lookup also takes the start and end in UTC Unix seconds and a resolution of hours, days, weeks or months.

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. Run the Go-recorded provider scenarios and the Worker integration tests from this directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the project connection file. Run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_campaigns` to start the campaign-list Worker. The other example binaries are `get_customers_by_email`, `get_campaign` and `get_campaign_metrics`. To generate the FDG 2.0 for the campaign list, run

```sh
dexcli visualize examples/list_campaigns.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/customerio-rust
```

Dex CLI validates all four example graphs. It reports the SDK QueryStep as unresolved and its completion Step as unreachable in the static graph. The Worker integration tests execute each transition.
