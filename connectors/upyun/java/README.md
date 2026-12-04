# Upyun connector for Java

The Worker signs a storage usage request with the operator password. The `read` branch returns the configured bucket’s storage usage in bytes.

Configure the `upyun` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

Set the [hosted project storage environment](../../../sdkjava/README.md) for the configured connection, then run `./gradlew --include-build ../../../sdkjava upyunWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/upyun/GetServiceUsageFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/upyun-java
```
