# UCloud connector for Rust

The Worker signs one GetRegion query for the configured account. Start the Flow with `{}`. The `found` branch returns each accessible region and zone, with its numeric ID, name, default flag, and bitmap.

Configure the `ucloud` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web, then run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_region`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_region.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/ucloud-rust
```

Dex CLI currently reports an unresolved SDK `QueryStep` and an unreachable completion Step when rendering this source. The integration test follows that transition through a real Worker. The [Go example](../go/examples/region-list/) renders the manifest-backed connection and its query in Dex Web.
