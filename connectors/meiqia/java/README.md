# Meiqia connector for Java

Find the [conversation Flow](examples/io/superdurable/dexconnectors/meiqia/GetConversationFlow.java) and its operation-specific Step factory in this package. Supply a positive signed 64-bit `conversationID`. The result contains the conversation ID, start and end timestamps, and main channel. A missing conversation selects `noData`. HTTP 408, 429 and 5xx responses retry under the Step policy. Responses default to 256 KiB and requests time out after 10 seconds.

Configure the `meiqia` project connection using the [connector guide](../README.md). The Worker resolves the access token on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava meiqiaWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/meiqia/GetConversationFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/meiqia-java
```
