# Elasticsearch for Java

The ten Step factories use the named `elasticsearch` connection. Save the cluster REST endpoint, internal username and password in Dex Web Connections. The client resolves credentials on every attempt. See the [Elasticsearch setup instructions](../README.md).

| Operation | Runnable Flow | Success branch |
| --- | --- | --- |
| `updateDocument` | [JavaElasticsearchUpdateDocument](examples/io/superdurable/dexconnectors/elasticsearch/UpdateDocumentFlow.java) | `updated` |
| `createDocument` | [JavaElasticsearchCreateDocument](examples/io/superdurable/dexconnectors/elasticsearch/CreateDocumentFlow.java) | `created` |
| `indexDocument` | [JavaElasticsearchIndexDocument](examples/io/superdurable/dexconnectors/elasticsearch/IndexDocumentFlow.java) | `indexed` |
| `createIndex` | [JavaElasticsearchCreateIndex](examples/io/superdurable/dexconnectors/elasticsearch/CreateIndexFlow.java) | `present` |
| `deleteIndex` | [JavaElasticsearchDeleteIndex](examples/io/superdurable/dexconnectors/elasticsearch/DeleteIndexFlow.java) | `absent` |
| `deleteDocument` | [JavaElasticsearchDeleteDocument](examples/io/superdurable/dexconnectors/elasticsearch/DeleteDocumentFlow.java) | `absent` |
| `getIndex` | [JavaElasticsearchGetIndex](examples/io/superdurable/dexconnectors/elasticsearch/GetIndexFlow.java) | `found` |
| `listIndices` | [JavaElasticsearchListIndices](examples/io/superdurable/dexconnectors/elasticsearch/ListIndicesFlow.java) | `found` |
| `getDocument` | [JavaElasticsearchGetDocument](examples/io/superdurable/dexconnectors/elasticsearch/GetDocumentFlow.java) | `found` |
| `searchDocuments` | [JavaElasticsearchSearchDocuments](examples/io/superdurable/dexconnectors/elasticsearch/SearchDocumentsFlow.java) | `found` |

Document creation uses a provider-generated ID and a bounded send count. Partial updates merge absolute field values. Indexing replaces the entire source. Deleting an already absent document completes with `wasDeleted: false`. Search uses a Lucene query string and reads at most 100 hits per page. Retrieval returns the document source.

Start Dex with `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the server address and load the named connection through the [SDK project settings](../../../../sdkjava/README.md). Run the following commands from this package directory.

```sh
./gradlew --include-build ../../../../sdkjava elasticsearchWorker
```

The Worker registers all ten Flows. With Dex running, `./gradlew --include-build ../../../../sdkjava check dexDevTest` replays the Go scenarios and exercises retries against a local HTTP fixture.

```sh
for source in examples/io/superdurable/dexconnectors/elasticsearch/*Flow.java; do
  dexcli visualize "$source" --language java --schema-version 2.0 --lint app --open=false --json --out "/tmp/elasticsearch-$(basename "$source" .java)"
done
```

The FDG analyzer reports unresolved SDK Step types and an unreachable completion Step. It also reports unresolved start-input schemas for the free-form document creation, indexing, and update inputs and the empty index listing input. The Worker tests exercise the completion paths. The [Python examples](../python/README.md) provide manifest-backed graphs for configuring the connection in Dex Web.
