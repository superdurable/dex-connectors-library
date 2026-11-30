# Getui connector for Java

The Worker reads one historical day of push delivery totals. Enter a date in YYYY-MM-DD format before today in China Standard Time (UTC+8). Getui authenticates the app with a SHA-256 signature over the app key, millisecond timestamp, and MasterSecret. The client reuses the token until the final minute of its lifetime. A report with provider code 10001 invalidates the token and retries.

Configure the named `getui` connection using the [connector guide](../README.md). The `found` branch returns six signed 64-bit counts. A displayed count of -1 means Getui has no display metric.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the [hosted project environment](../../../sdkjava/README.md) configured, run `./gradlew --include-build ../../../sdkjava getuiWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/getui/GetDailyPushReportFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/getui-java
```
