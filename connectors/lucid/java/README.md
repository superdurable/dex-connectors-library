# Lucid Java connector

The three Queries run with the caller's `lucid` connection. List and search return document IDs, titles, and an opaque `nextPageToken`. Supply that token to read the next page. A document lookup returns its product, version, page count, and edit permission.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [JavaLucidListDocuments](examples/io/superdurable/dexconnectors/lucid/ListDocumentsFlow.java) | Optional `pageToken` | `DocumentsPage` |
| [JavaLucidGetDocument](examples/io/superdurable/dexconnectors/lucid/GetDocumentFlow.java) | Document UUID in `id` | `DocumentDetails` |
| [JavaLucidSearchDocuments](examples/io/superdurable/dexconnectors/lucid/SearchDocumentsFlow.java) | `keywords` and optional `pageToken` | `DocumentsPage` |

Configure a personal API key with the `DocumentReadonly` grant in the [Lucid connector authorization guide](../README.md). The example Worker reads `LUCID_API_KEY` and optional `LUCID_BASE_URL` from its environment. Applications with a loaded project can use `LucidClient.fromProject(project, "lucid")`. Set `DEX_FLOW_SERVICE_ADDRESS` to your Dex service. Run these commands from this package directory.

```sh
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" lucidWorker
./gradlew --include-build "$(cd ../../../sdkjava && pwd -P)" test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/lucid/ListDocumentsFlow.java --language java --schema-version 2.0 --lint app --json --out /tmp/lucid-list-java --open=false
```

The Worker tests return a local 503 on the first request and a recorded provider response on retry. They check both requests and the completed Flow result.

The current source visualizer reports an unresolved SDK Query Step and an unreachable completion Step. The Worker tests exercise that transition for each Flow.
