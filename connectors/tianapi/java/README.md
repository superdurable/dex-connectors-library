# TianAPI Java connector

Look up one Chinese calendar date. The [example Flow](examples/io/superdurable/dexconnectors/tianapi/GetHolidayStatusFlow.java) uses the static `tianapi` connection and completes on `found`.

Set `TIANAPI_KEY` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `TianAPIClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" tianAPIWorker`. Start `JavaTianAPIGetHolidayStatus` with input `{"date":"2021-01-01"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/tianapi/GetHolidayStatusFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/tianapi-java-summary --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
