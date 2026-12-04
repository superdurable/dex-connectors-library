# BaishanCloud connector for Rust

The Worker accepts a CDN domain name and returns its ID, name, acceleration type, service status and assigned CNAME. An empty domain list selects `notFound`. Temporary outages and rate limits retry under the Step policy.

Configure the `baishancloud` connection with a CDN API token using the [connector guide](../README.md). The Worker resolves credentials on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example describe_domain`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/describe_domain.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/baishancloud-rust
```
