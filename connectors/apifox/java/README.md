# Apifox Java connector

Summarize a project’s exported OpenAPI definition. The [example Flow](examples/io/superdurable/dexconnectors/apifox/GetProjectAPISummaryFlow.java) uses the static `apifox` connection and completes on `found`.

Set `APIFOX_ACCESS_TOKEN` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `ApifoxClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" apifoxWorker`. Start `JavaApifoxGetProjectAPISummary` with input `{"projectID":"123"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/apifox/GetProjectAPISummaryFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/apifox-java-summary --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
