# Tushare Java connector

Look up one Chinese exchange trading date. The [example Flow](examples/io/superdurable/dexconnectors/tushare/GetTradingDayFlow.java) uses the static `tushare` connection and completes on `found`.

Set `TUSHARE_TOKEN` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `TushareClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" tushareWorker`. Start `JavaTushareGetTradingDay` with input `{"exchange":"SSE","date":"20261113"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/tushare/GetTradingDayFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/tushare-java-summary --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
