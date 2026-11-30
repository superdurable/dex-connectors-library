# Qiyuesuo for Java

The [contract directory Worker](examples/io/superdurable/dexconnectors/qiyuesuo/QiyuesuoWorker.java) runs the `JavaQiyuesuoListContracts` Flow. Configure the static `qiyuesuo` connection using the [authorization guide](../README.md). Set `offset` and `limit` on the Flow input. Zero starts at the first contract and selects a limit of twenty. Results contain contract IDs and statuses, the total count and the next offset.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew qiyuesuoWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/qiyuesuo/ListContractsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/qiyuesuo-java-flow
```
