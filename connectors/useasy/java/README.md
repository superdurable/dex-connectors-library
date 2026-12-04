# Useasy for Java

The [agent directory Worker](examples/io/superdurable/dexconnectors/useasy/UseasyWorker.java) runs the `JavaUseasyListAgents` Flow. Configure the static `useasy` connection using the [authorization guide](../README.md). Set `page` and `pageSize` on the Flow input. Zero selects page one and a page size of twenty. Each result contains the agent IDs, work numbers, enabled states and pagination totals.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew useasyWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/useasy/ListAgentsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/useasy-java-flow
```
