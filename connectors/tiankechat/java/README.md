# TiankeChat connector for Java

Start the example with `{"page":2,"limit":10}` to request ten entries from the second page. An empty input uses page one and twenty entries. The client signs each request with a fresh nonce and timestamp. The `listed` branch returns pagination counts and each entry’s identifier, category, active flag, and hit count.

Configure the `tiankechat` connection using the [connector guide](../README.md). Both throttling and temporary outages retry under the Step policy.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

The Worker reads a hosted project snapshot using the application’s S3 client. Configure the hosted project environment as described in the [Java SDK guide](../../../sdkjava/README.md), then run `./gradlew --include-build ../../../sdkjava tiankechatWorker`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/tiankechat/ListKnowledgeEntriesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/tiankechat-java
```

The CLI cannot resolve the SDK’s external query Step from this example file and marks its completion Step unreachable in the diagram. It also cannot resolve the external start input for the launch form. Use the [Go example](../go/examples/knowledge-catalog/) to display the full operation binding in Dex Web.
