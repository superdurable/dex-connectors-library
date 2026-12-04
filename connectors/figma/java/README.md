# Figma connector for Java

The [Java Worker](examples/io/superdurable/dexconnectors/figma/FigmaWorker.java) registers all three Flows with the operation-specific factories on `FigmaSteps`. Configure a project connection named `figma` with a personal access token using the [connection guide](../README.md#connection). The client resolves the token for every attempt.

| Example | Input | Result |
| --- | --- | --- |
| [`getFile`](examples/io/superdurable/dexconnectors/figma/GetFileFlow.java) | File key | File metadata and the full document tree |
| [`getFileComments`](examples/io/superdurable/dexconnectors/figma/GetFileCommentsFlow.java) | File key | Comment IDs and messages in provider order |
| [`getFileNodes`](examples/io/superdurable/dexconnectors/figma/GetFileNodesFlow.java) | File key and 1–100 node IDs such as `1:2` | File metadata and a document subtree per returned node ID |

Reads default to 30 seconds and 8 MiB per response. A missing file selects `notFound`. The examples wire the successful branch and let Dex retry temporary provider failures. A response containing the connection token selects `defect`.

## Run from this directory

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex service address. The tests replay Go recordings and run each Flow through a real Worker with a local HTTP provider.


```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

With the Figma connection configured in the Dex project, start the Worker with `./gradlew --include-build ../../../sdkjava figmaWorker`.

Generate and lint the FDG 2.0 files.

```sh
dexcli visualize examples/io/superdurable/dexconnectors/figma/GetFileFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-java-get_file
dexcli visualize examples/io/superdurable/dexconnectors/figma/GetFileCommentsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-java-get_file_comments
dexcli visualize examples/io/superdurable/dexconnectors/figma/GetFileNodesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/figma-java-get_file_nodes
```
