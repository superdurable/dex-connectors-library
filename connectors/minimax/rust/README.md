# MiniMax Token Plan usage for Rust

The [Worker](examples/get_token_plan_remains.rs) registers `RustMiniMaxTokenPlan`. Start its Flow with `{}`. The `fetched` branch returns `modelGroups` in provider order. A group contains the provider label, reset times in Unix milliseconds, and any reported percentages and statuses for the five-hour and weekly windows. A missing reset time becomes zero. An omitted percentage or status remains absent.

The Worker loads the static `minimax` connection from the Dex project environment. Configure its `api_key` in Dex Web Connections. The [connection guide](../README.md) identifies where to obtain the secret. The connector supplies the bearer prefix.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run these commands from this package directory. The test replays Go provider scenarios and runs a Worker against a local HTTP server that returns 503 before success.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --locked --example get_token_plan_remains
```

Generate the example's FDG 2.0 with the following command.

```sh
dexcli visualize examples/get_token_plan_remains.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/minimax-rust-token-plan --open=false
```

The source visualizer reports the SDK Query Step as unresolved. The Worker test exercises that transition.
