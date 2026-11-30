# Kuaishou connector for Rust

Start the example with `{}` for the first page. Use the returned `nextCursor` as `cursor` to read another page. The `listed` branch returns public video metadata, including signed 64-bit engagement counts and creation times in Unix milliseconds.

Configure the `kuaishou` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web, then run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_user_videos`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/list_user_videos.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/kuaishou-rust
```

The CLI cannot resolve the SDK’s external query Step from this example file and marks its completion Step unreachable in the diagram. Use the [Go example](../go/examples/user-videos/) to display the full operation binding in Dex Web.
