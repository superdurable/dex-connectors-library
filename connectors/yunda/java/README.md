# Yunda for Java

The [waybill balance Worker](examples/io/superdurable/dexconnectors/yunda/YundaWorker.java) runs `JavaYundaGetWaybillBalance` on the static `yunda` connection. Configure the Yunda application key, application secret, Baima partner ID and Baima secret using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains the remaining free and paid ordinary waybill counts.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew yundaWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/yunda/GetWaybillBalanceFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/yunda-java-flow
```
