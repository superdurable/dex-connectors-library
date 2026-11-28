# Zhihu daily API quotas for Rust

The [Worker](examples/list_quotas.rs) registers `RustZhihuQuotaList`. Start its Flow with `{}`. The `listed` branch returns the enabled APIs in provider order. Each entry contains `apiId`, `apiName`, `totalQuota`, `totalUsed`, and `remainingQuota`. An empty list is a successful result.

The Worker loads the static `zhihu` connection from the Dex project environment. Configure its `access_secret` in Dex Web Connections. The [connection guide](../README.md) identifies where to obtain the secret. The connector supplies the bearer prefix and Unix timestamp.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run these commands from this package directory. The test replays Go provider scenarios and runs a Worker against a local HTTP server that returns 503 before success.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example list_quotas
```

Generate the example's FDG 2.0 with the following command.

```sh
dexcli visualize examples/list_quotas.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/zhihu-rust-quota-list --open=false
```

The source visualizer reports the SDK Query Step as unresolved. The Worker test exercises that transition.
