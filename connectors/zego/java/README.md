# Zego connector for Java

The Worker reads the current member count of a ZIM room. Each attempt signs a fresh nonce with the project ServerSecret. The `found` branch returns only the member count.

Configure the `zego` connection using the [connector guide](../README.md). The response limit is in bytes.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the [hosted project environment](../../../sdkjava/README.md) configured, run `./gradlew --include-build ../../../sdkjava zegoWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/zego/GetRoomUserCountFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/zego-java
```
