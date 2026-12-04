# Mureka Java connector

Read the status of an existing generation task. The [example Flow](examples/io/superdurable/dexconnectors/kunlun/GetTaskStatusFlow.java) uses the static `kunlun` connection and completes on `found`.

Set `KUNLUN_API_KEY` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `MurekaClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew murekaWorker`. Start `JavaMurekaGetTaskStatus` with input `{"taskId":"task-123"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/kunlun/GetTaskStatusFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/kunlun-java-task --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
