# OpenSearch for Java

The four Step factories use the named `opensearch` connection. Save the cluster REST endpoint, internal username and password in Dex Web Connections. The client resolves credentials on every attempt. See the [OpenSearch setup instructions](../README.md).

| Operation | Runnable Flow | Success branch |
| --- | --- | --- |
| `indexDocument` | [JavaOpenSearchIndexDocument](examples/io/superdurable/dexconnectors/opensearch/IndexDocumentFlow.java) | `indexed` |
| `deleteDocument` | [JavaOpenSearchDeleteDocument](examples/io/superdurable/dexconnectors/opensearch/DeleteDocumentFlow.java) | `absent` |
| `getDocument` | [JavaOpenSearchGetDocument](examples/io/superdurable/dexconnectors/opensearch/GetDocumentFlow.java) | `found` |
| `searchDocuments` | [JavaOpenSearchSearchDocuments](examples/io/superdurable/dexconnectors/opensearch/SearchDocumentsFlow.java) | `found` |

Both mutations use a stable document ID. Indexing replaces the entire source. Deleting an already absent document completes with `wasDeleted: false`. Search uses a Lucene query string and reads at most 100 hits per page. Retrieval returns the source and its version.

Start Dex with `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the server address and load the named connection through the [SDK project settings](../../../sdkjava/README.md). Run the following commands from this package directory.

```sh
./gradlew --include-build ../../../sdkjava openSearchWorker
```

The Worker registers all four Flows. With Dex running, `./gradlew --include-build ../../../sdkjava check dexDevTest` replays the Go scenarios and exercises retries against a local HTTP fixture.

```sh
for source in examples/io/superdurable/dexconnectors/opensearch/*Flow.java; do
  dexcli visualize "$source" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/opensearch-$(basename "$source" .java)"
done
```

The FDG analyzer reports unresolved SDK Step types and an unreachable completion Step. For the indexing example it also reports an unresolved start-input schema for the free-form JSON source. The Worker tests exercise the completion paths. The [Python examples](../python/README.md) provide manifest-backed graphs for configuring the connection in Dex Web.
