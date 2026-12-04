# Quanshi connector for Java

The Worker lists the rooms accessible to the connected application. Each attempt obtains a short-lived token and a user ID. The `listed` branch returns each room’s ID, name, capacity and numeric status. The Flow starts with `{}`.

Configure the `quanshi` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava quanshiWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/quanshi/ListRoomsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/quanshi-java
```

Dex CLI currently reports an unresolved SDK `QueryStep` and an unreachable completion Step when rendering this source. The integration test follows that transition through a real Worker. The [Go example](../go/examples/room-directory/) renders the manifest-backed connection and its query in Dex Web.
