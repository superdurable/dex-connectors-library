# FastGPT Java connector

Read metadata for a FastGPT knowledge base. The [example Flow](examples/io/superdurable/dexconnectors/fastgpt/GetDatasetDetailsFlow.java) uses the static `fastgpt` connection and completes on `found`.

Configure the `fastgpt` connection in Dex Web and pass the project environment to the Worker. The client resolves credentials for each call. [Connection guide](../README.md)

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" fastGPTWorker`. Start `JavaFastGPTGetDatasetDetails` with input `{"id":"65abc9bd9d1448617cba5e6c"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/fastgpt/GetDatasetDetailsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/fastgpt-java-get_dataset_details --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
