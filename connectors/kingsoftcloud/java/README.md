# Kingsoft Cloud IAM for Java

The [IAM user directory Worker](examples/io/superdurable/dexconnectors/kingsoftcloud/KingsoftCloudWorker.java) runs the `JavaKingsoftCloudListUsers` Flow. Configure the static `kingsoftcloud` connection with your access key ID and secret access key using the [connection guide](../README.md). Leave `marker` empty for the first page. Set `maxItems` to 1–100, or use zero for the default of 100. Each page returns user IDs and names. When `hasMore` is true, pass `nextMarker` as the next input marker.

Start the Worker from this directory with the project configuration available and Dex running.

```sh
./gradlew kingsoftcloudWorker
```

Run the Go-recorded provider cases and the Dex integration test with the following commands. Set `DEX_FLOW_SERVICE_ADDRESS` when using a server outside the default address of `127.0.0.1:8801`.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/kingsoftcloud/ListUsersFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/kingsoftcloud-java-flow
```
