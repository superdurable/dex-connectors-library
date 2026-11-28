# ZoomEye account quota for Java

The [Worker](examples/io/superdurable/dexconnectors/zoomeye/AccountQuotaWorker.java) registers `JavaZoomEyeAccountQuota` on the static `zoomeye` connection. Start the Flow with `{}`. Its result contains `plan`, `generalPoints`, and `zoomeyePoints`. Both point balances are strings so leading zeros and long balances survive a round trip through Dex.

For the standalone example, supply `ZOOMEYE_API_KEY` through the Worker environment and set `DEX_FLOW_SERVICE_ADDRESS` to your running Dex service. Run this command from the connector's Java directory.

```sh
./gradlew --include-build ../../../../sdkjava accountQuotaWorker
```

Applications that already load a Dex project can call `AccountQuota.fromProject(project, "zoomeye")` to read its settings and resolve the configured credential on each call. The [connection guide](../README.md) describes the API key.

Run the Go scenario replay and the Dex Worker test with `./gradlew --include-build ../../../../sdkjava test dexDevTest`. The Worker test loads a project connection and contacts a loopback HTTP server that returns 503 before success. Generate the example's FDG with the following command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/zoomeye/AccountQuotaWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/zoomeye-java-account-quota --open=false
```

The source visualizer reports the SDK Query Step as unresolved and its completion Step as unreachable. The Worker test exercises this transition.
