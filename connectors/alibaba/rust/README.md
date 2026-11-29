# Alibaba Rust connector

The [ECS regions Flow](examples/describe_regions.rs) calls `describeRegions` on the `alibaba` connection. Pass `{}` to read region IDs, localized names, endpoints and availability, including sold-out regions. Each request uses ACS3-HMAC-SHA256 with a fresh nonce. Follow the [connection guide](../README.md) to configure the access key ID and signing secret. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example describe_regions
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustAlibabaDescribeRegions` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned region list. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/describe_regions.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/alibaba-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
