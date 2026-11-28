# Dedao Java connector

Read the status of an existing note-save task. The [example Flow](examples/io/superdurable/dexconnectors/dedao/GetNoteTaskStatusFlow.java) uses the static `dedao` connection and completes on `found`.

Set `DEDAO_API_KEY` and `DEDAO_CLIENT_ID` in the Worker environment using the [connection guide](../README.md). Applications with a loaded Dex project can use `DedaoClient.fromProject` to resolve credentials at call time.

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" dedaoWorker`. Start `JavaDedaoGetNoteTaskStatus` with input `{"taskID":"69c3995e99f5a67e"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/dedao/GetNoteTaskStatusFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/dedao-java-task --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
