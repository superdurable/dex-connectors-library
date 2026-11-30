# Honor connector for Java

The Worker accepts an Android package name. Each attempt exchanges the connection credentials for a short-lived token and looks up the owned app. The `found` branch returns its package name and numeric app ID. An empty result selects `notFound`.

Configure the `honor` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava honorWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/honor/LookupAppIDFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/honor-java
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/lookup-app-id/) also renders the connector binding in Dex Web.
