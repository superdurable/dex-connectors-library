# XingyAPI connector for Java

The Worker accepts the instance GUID from the XingyAPI console. The `checked` branch returns the login status and the exact decimal account ID. An offline instance returns an empty account ID. Temporary upstream failures and rate limits retry under the Step policy.

Configure the `xingyapi` connection with an API key using the [connector guide](../README.md). The Worker resolves the key on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the project connection configured, run `./gradlew --include-build ../../../sdkjava xingyAPIWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/xingyapi/GetInstanceOnlineStatusFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/xingyapi-java
```
