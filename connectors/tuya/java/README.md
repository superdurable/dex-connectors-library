# Tuya for Dex Java

The [Worker](examples/io/superdurable/dexconnectors/tuya/TuyaWorker.java) registers `JavaTuyaGetDeviceDetails` on the static `tuya` connection. Configure the Tuya cloud project credentials and data center in Dex Web using the [connector guide](../README.md).

Start the Flow with `{"deviceId":"device123"}`, substituting the ID of a device linked to the project. The result includes the device ID, name, online state, category, product ID, and pairing and update times in Unix seconds. On each attempt the Step obtains a fresh access token and signs the device request with it. Device local keys, status readings, and authorization material are excluded from the result.

With Dex running and the project configured, set `DEX_FLOW_SERVICE_ADDRESS` to the server address and start the Worker from this directory.

```sh
./gradlew tuyaWorker
```

Run the Go-recorded request tests, the Worker retry test and the Flow definition check with these commands.

```sh
./gradlew check dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/tuya/GetDeviceDetailsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/tuya-java-flow
```
