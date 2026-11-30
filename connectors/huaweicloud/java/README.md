# Huawei Cloud IAM connector for Java

Start the Flow with `{}` to list projects accessible to the configured IAM user. Each attempt obtains a new domain-scoped token before listing projects. The `found` branch returns the ID, name, enabled flag and domain ID for each project.

Configure the `huaweicloud` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava huaweicloudWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/huaweicloud/ListAccessibleProjectsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/huaweicloud-java
```

Dex CLI v1.48.1 reports an unresolved SDK `QueryStep` and an unreachable completion Step in this source graph. The Worker integration test exercises that transition. The [Go example](../go/examples/list-projects/) also renders the connector binding in Dex Web.
