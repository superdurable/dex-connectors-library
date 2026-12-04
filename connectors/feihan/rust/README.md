# Feihan Rust connector

The [order status Flow](examples/query_recharge_order.rs) calls `queryRechargeOrder` on the `feihan` connection. Supply the merchant's original `merchantOrderId` (1–64 printable ASCII characters, without spaces). The result contains `merchantOrderId`, and `rechargeStatus`.

Follow the [provider connection guide](../README.md) to obtain the project ID, password and KeyStr. The client sends the signed form over HTTPS. Status 0 means processing, 1 means successful, and 9 means failed. A missing order takes the optional `providerRejected` branch. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

Set `DEX_CONNECTOR_CONFIG_FILE` to the connection file saved by Dex Web. The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example query_recharge_order
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustFeihanQueryRechargeOrder` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/query_recharge_order.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/feihan-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
