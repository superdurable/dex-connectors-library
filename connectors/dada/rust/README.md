# Dada Rust connector

The [order status Flow](examples/query_order_status.rs) calls `queryOrderStatus` on the `dada` connection. Supply the merchant's original `orderID` (1–128 UTF-8 bytes). The result contains `orderID`, `statusCode`, and `statusMessage`.

Follow the [provider connection guide](../README.md) to obtain the application key, signing secret, and merchant source ID. Each request signs the JSON order ID and current Unix timestamp using Dada's MD5 algorithm. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The Worker loads its named connection with the SDK project loader. Run the example and provider tests from the package directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example query_order_status
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

Start `RustDadaQueryOrderStatus` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/query_order_status.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/dada-rust --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
