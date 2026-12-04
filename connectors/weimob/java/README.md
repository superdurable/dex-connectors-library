# Weimob for Java

The [store profile Worker](examples/io/superdurable/dexconnectors/weimob/WeimobWorker.java) runs `JavaWeimobGetStoreBasic` on the static `weimob` connection. Configure the client ID, client secret and optional shop ID using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains the BOS ID, store name and any logo URL or description supplied by Weimob.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew weimobWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/weimob/GetStoreBasicFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/weimob-java-flow
```
