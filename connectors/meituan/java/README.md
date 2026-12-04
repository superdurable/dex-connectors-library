# Meituan Java connector

The [order status Flow](examples/io/superdurable/dexconnectors/meituan/QueryOrderStatusFlow.java) calls `queryOrderStatus` on the `meituan` connection. Supply a positive `deliveryId` and the provider's `meituanOrderId` (1–32 printable ASCII characters without spaces). The Flow returns both IDs, the merchant order ID, the delivery state, and the Unix timestamp of the last status change.

Follow the [connection guide](../README.md) for the application key and secret. Each call signs the ordered form fields and current Unix timestamp using Meituan's SHA-1 algorithm. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `MEITUAN_APP_KEY` and `MEITUAN_SECRET` from its environment. `MEITUAN_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `MeituanClient.fromProject(project, "meituan")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" meituanWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaMeituanQueryOrderStatus` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/meituan/QueryOrderStatusFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/meituan-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
