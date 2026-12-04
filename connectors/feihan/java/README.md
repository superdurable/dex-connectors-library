# Feihan Java connector

The [order status Flow](examples/io/superdurable/dexconnectors/feihan/QueryRechargeOrderFlow.java) calls `queryRechargeOrder` on the `feihan` connection. Supply the merchant's original `merchantOrderId` (1–64 printable ASCII characters, without spaces). The result contains `merchantOrderId`, and `rechargeStatus`.

Follow the [provider connection guide](../README.md) to obtain the project ID, password and KeyStr. The client sends the signed form over HTTPS. Status 0 means processing, 1 means successful, and 9 means failed. A missing order takes the optional `providerRejected` branch. Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex service.

Configure the [hosted project environment](../../../sdkjava/README.md) before starting the Worker. It resolves the named connection and reads its credentials on each call.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" feihanWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
```

Start `JavaFeihanQueryRechargeOrder` to run the Flow. The integration test uses a local HTTP fixture that returns 503 once and checks the retried request and returned order status. To inspect the FDG 2.0 source graph, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/feihan/QueryRechargeOrderFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/feihan-java --open=false
```

The source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker test exercises this transition.
