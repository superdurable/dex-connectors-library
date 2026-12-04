# Suxin connector for Java

The Worker lists the organizations accessible to the connected application. Each attempt obtains a short-lived token and a user ID. The `listed` branch returns each organization’s ID, name, entity type and certification status. The Flow starts with `{}`.

Configure the `suxin` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava suxinWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/suxin/ListOrganizationsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/suxin-java
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/organization-directory/) also renders the connector binding in Dex Web.
