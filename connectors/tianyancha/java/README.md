# Tianyancha Java connector

Read selected business registration facts for one company. The [example Flow](examples/io/superdurable/dexconnectors/tianyancha/GetCompanyProfileFlow.java) uses the static `tianyancha` connection and completes on `found`.

Set `TIANYANCHA_API_KEY` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `TianyanchaClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew tianyanchaWorker`. Start `JavaTianyanchaGetCompanyProfile` with input `{"keyword":"平安银行股份有限公司"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/tianyancha/GetCompanyProfileFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/tianyancha-java-company-profile --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
