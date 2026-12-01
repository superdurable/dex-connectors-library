# Miro connector for Java

The [Miro Worker](examples/io/superdurable/dexconnectors/miro/MiroWorker.java) registers five read-only Flows. Configure a [Miro connection](../README.md) named `miro` and grant the Miro app `boards:read`. The client resolves the connection's access token on every attempt. Requests default to 15 seconds and successful response bodies to 1 MiB.

| Dex Flow | Start input | Result |
| --- | --- | --- |
| [JavaMiroGetBoard](examples/io/superdurable/dexconnectors/miro/GetBoardFlow.java) | `boardId` | Board ID and name |
| [JavaMiroListBoards](examples/io/superdurable/dexconnectors/miro/ListBoardsFlow.java) | Optional `query`, zero-based `offset`, `limit` from 1 to 50 | Board IDs and names, offset, total |
| [JavaMiroListBoardItems](examples/io/superdurable/dexconnectors/miro/ListBoardItemsFlow.java) | `boardId`, optional `cursor` from the preceding page, `limit` from 10 to 50 | Item IDs, types, available text, next cursor |
| [JavaMiroGetBoardItem](examples/io/superdurable/dexconnectors/miro/GetBoardItemFlow.java) | `boardId`, `itemId` | Item ID, type, available text |
| [JavaMiroListBoardMembers](examples/io/superdurable/dexconnectors/miro/ListBoardMembersFlow.java) | `boardId`, zero-based `offset`, `limit` from 1 to 50 | Member IDs and roles, offset, total |

Applications can use the typed factories in `MiroSteps` to wire the matching queries from `MiroClient`. The examples return the successful result and fail the Flow on other terminal branches. Transport failures, rate limits, and transient provider responses retry according to the manifest.

## Run and verify

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its Dex server address. From this package directory, build the package, replay the Go scenarios, and run all five example Flows against a local Miro HTTP fixture. The composite build supplies the Java connector SDK from this checkout.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
```

To run the Worker with a real Miro connection, supply the hosted project's configuration through the Worker environment as described in the [Java SDK project configuration example](../../../sdkjava/README.md).

```sh
./gradlew --include-build ../../../sdkjava miroWorker
```

Generate the FDG 2.0 graph for each Flow with application lint.

```sh
for flow in GetBoard ListBoards ListBoardItems GetBoardItem ListBoardMembers; do
  dexcli visualize "examples/io/superdurable/dexconnectors/miro/${flow}Flow.java" \
    --language java --flow "JavaMiro${flow}" --schema-version 2.0 \
    --lint app --open=false --json --out "/tmp/miro-java-${flow}"
done
```
