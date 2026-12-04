# Qiniu connector for Java

The Worker signs each request with the current key pair and returns the provider-ordered bucket names on the `listed` branch.

Configure the `qiniu` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

Set the [hosted project storage environment](../../../sdkjava/README.md) for the configured connection, then run `./gradlew --include-build ../../../sdkjava qiniuWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/qiniu/ListBucketsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/qiniu-java
```

The CLI validates the FDG 2.0 file and reports warnings when it follows the generic SDK Query Step to the completion Step. It also reports that it cannot infer the start form for the empty request. The Worker integration test exercises that transition and checks the returned bucket names.
