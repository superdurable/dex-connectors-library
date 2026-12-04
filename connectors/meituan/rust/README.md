# Meituan Rust connector

The [order status Flow](examples/query_order_status.rs) calls `queryOrderStatus` on the `meituan` connection. Supply a positive `deliveryId` and the provider's `meituanOrderId` (1–32 printable ASCII characters without spaces). The Flow returns both IDs, the merchant order ID, the delivery state, and the Unix timestamp of the last status change.

Follow the [connection guide](../README.md) for the application key and secret. Each call signs the ordered form fields and current Unix timestamp using Meituan's SHA-1 algorithm. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example query_order_status
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustMeituanQueryOrderStatus` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/query_order_status.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/meituan-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
