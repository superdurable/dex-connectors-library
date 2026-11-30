# OneNET for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/onenet/OneNetWorker.java) registers `JavaOneNetQueryDeviceDetail` with the static `onenet` connection. Configure the OneNET user ID, product ID and secret access key in Dex Web using the [connection guide](../README.md).

Start the Flow with a JSON object such as `{"deviceName":"sensor-01"}`. Device names occupy 1–256 UTF-8 bytes and must have no control characters or surrounding whitespace. The result contains the product ID, device name, status, description and creation and last-activity timestamps. Each attempt signs the request with the current connection credentials. The default timeout is 15 seconds and the default response limit is 65,536 bytes.

With Dex running, set `DEX_FLOW_SERVICE_ADDRESS` to its address and start the Worker.

```sh
./gradlew oneNetWorker
```

Run the recorded provider scenarios, the Worker retry test and the Flow graph check from this directory.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/onenet/QueryDeviceDetailFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/onenet-java-flow
```
