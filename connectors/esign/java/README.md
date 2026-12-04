# ESign connector for Java

The Worker accepts the ID of an existing signing flow. The `found` branch returns that ID and the numeric signing status. Temporary provider failures and rate limits retry under the Step policy.

Configure the `esign` connection with the application ID and secret from the [connector guide](../README.md). The Worker resolves both fields on every attempt and signs the request.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava eSignWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/esign/GetSignFlowStatusFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/esign-java
```
