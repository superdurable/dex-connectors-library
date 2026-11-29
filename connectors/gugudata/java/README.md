# GuGuData Java connector

Segment Chinese text into comma-separated words. The [example Flow](examples/io/superdurable/dexconnectors/gugudata/SegmentTextFlow.java) uses the static `gugudata` connection and completes on `segmented`.

Configure the `gugudata` connection in Dex Web and pass the project environment to the Worker. The client resolves credentials for each call. [Connection guide](../README.md)

From this directory, set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" guGuDataWorker`. Start `JavaGuGuDataSegmentText` with input `{"text":"计算机科学"}`.

Run `./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest` from this checkout to replay provider responses and verify the example across a Dex retry.

Generate the FDG 2.0 example graph from this directory with `dexcli visualize examples/io/superdurable/dexconnectors/gugudata/SegmentTextFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/gugudata-java-segment_text --open=false`. The source visualizer emits warnings for the SDK Query Step and its completion edge. The integration test exercises that transition on Dex.
