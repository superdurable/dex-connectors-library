# ThreatBook for Java

The [IP reputation Worker](examples/io/superdurable/dexconnectors/threatbook/ThreatBookWorker.java) runs the `JavaThreatBookCheckIPReputation` Flow. Configure the static `threatbook` connection with a Cloud API key using the [connection guide](../README.md). Supply one inbound IPv4 or IPv6 literal in `ipAddress`. The Flow returns the verdict, confidence, severity and up to twenty threat labels.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew threatbookWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/threatbook/CheckIPReputationFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/threatbook-java-flow
```
