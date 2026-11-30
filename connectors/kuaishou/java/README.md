# Kuaishou connector for Java

Start the example with `{}` for the first page. Use the returned `nextCursor` as `cursor` to read another page. The `listed` branch returns public video metadata, including signed 64-bit engagement counts and creation times in Unix milliseconds.

Configure the `kuaishou` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava kuaishouWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/kuaishou/ListUserVideosFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/kuaishou-java
```

The CLI cannot resolve the SDK’s external query Step from this example file and marks its completion Step unreachable in the diagram. It also cannot resolve the external start input for the launch form. Use the [Go example](../go/examples/user-videos/) to display the full operation binding in Dex Web.
