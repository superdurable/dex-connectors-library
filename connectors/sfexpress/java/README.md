# SF Express for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/sfexpress/SFExpressWorker.java) registers `JavaSFExpressQueryRoutes` on the static `sfexpress` connection. Configure the customer code, checkword and route query service using the [connection guide](../README.md).

Start the Flow with `{"waybillNumber":"SF1234567890123"}`, substituting a waybill owned by the application. Each attempt signs a new route request. The result contains the waybill number and up to 100 events in provider order, each with the provider-local event time and opcode. An empty route history is valid. Addresses, contacts and delivery remarks are excluded from the result.

Set `DEX_FLOW_SERVICE_ADDRESS` to the running Dex server. Start the Worker from this directory.

```sh
./gradlew sFExpressWorker
```

Replay the Go fixtures, exercise the Worker retry and generate the Flow graph with these commands.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/sfexpress/QueryRoutesFlow.java --language java --schema-version 2.0 --lint app --open=false --json --out /tmp/sfexpress-java-flow
```
