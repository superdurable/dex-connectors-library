# MiniMax Token Plan usage for Java

The [Worker](examples/io/superdurable/dexconnectors/minimax/TokenPlanWorker.java) registers `JavaMiniMaxTokenPlan`. Start its Flow with `{}`. The `fetched` branch returns `modelGroups` in provider order. A group contains the provider label, reset times in Unix milliseconds, and any reported percentages and statuses for the five-hour and weekly windows. A missing reset time becomes zero. An omitted percentage or status remains absent.

For the standalone example, supply the Token Plan API key through the Worker environment variable `MINIMAX_API_KEY`. An application with a loaded Dex project can use `TokenPlan.fromProject(project, "minimax")` to read connection settings and resolve its credential per request. The [connection guide](../README.md) identifies where to obtain the secret. The connector supplies the bearer prefix.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run these commands from this package directory. The test replays Go provider scenarios and runs a Worker against a local HTTP server that returns 503 before success.

```sh
./gradlew --include-build ../../../sdkjava test dexDevTest
./gradlew --include-build ../../../sdkjava tokenPlanWorker
```

Generate the example's FDG 2.0 with the following command.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/minimax/TokenPlanWorker.java --language java --schema-version 2.0 --lint app --json --out /tmp/minimax-java-token-plan --open=false
```

The source visualizer reports the SDK Query Step as unresolved and its completion Step as unreachable. The Worker test exercises that transition.
