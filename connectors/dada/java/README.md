# Dada Java connector

The [order status Flow](examples/io/superdurable/dexconnectors/dada/QueryOrderStatusFlow.java) calls `queryOrderStatus` on the `dada` connection. Supply the merchant's original `orderID` (1–128 UTF-8 bytes). The result contains `orderID`, `statusCode`, and `statusMessage`.

Follow the [provider connection guide](../README.md) to obtain the application key, signing secret, and merchant source ID. Each request signs the JSON order ID and current Unix timestamp using Dada's MD5 algorithm. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

The example Worker reads `DADA_APP_KEY`, `DADA_APP_SECRET`, and `DADA_SOURCE_ID` from its environment. `DADA_BASE_URL` selects an optional trusted API endpoint. Applications with a loaded project can use `DadaClient.fromProject(project, "dada")` to resolve credentials at call time.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" dadaWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaDadaQueryOrderStatus` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/dada/QueryOrderStatusFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/dada-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
