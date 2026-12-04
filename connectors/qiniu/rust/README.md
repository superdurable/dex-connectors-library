# Qiniu connector for Rust

The Worker signs each request with the current key pair and returns the provider-ordered bucket names on the `listed` branch.

Configure the `qiniu` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_buckets`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/list_buckets.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/qiniu-rust
```

The CLI validates the FDG 2.0 file and reports warnings when it follows the generic SDK Query Step to the completion Step. The Worker integration test exercises that transition and checks the returned bucket names.
