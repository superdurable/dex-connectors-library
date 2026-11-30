# Elasticsearch for Rust

The four Step factories use the named `elasticsearch` connection. Save the cluster REST endpoint, internal username and password in Dex Web Connections. The client resolves credentials on every attempt. See the [Elasticsearch setup instructions](../README.md).

| Operation | Runnable Flow | Success branch |
| --- | --- | --- |
| `indexDocument` | [RustElasticsearchIndexDocument](examples/index_document.rs) | `indexed` |
| `deleteDocument` | [RustElasticsearchDeleteDocument](examples/delete_document.rs) | `absent` |
| `getDocument` | [RustElasticsearchGetDocument](examples/get_document.rs) | `found` |
| `searchDocuments` | [RustElasticsearchSearchDocuments](examples/search_documents.rs) | `found` |

Both mutations use a stable document ID. Indexing replaces the entire source. Deleting an already absent document completes with `wasDeleted: false`. Search uses a Lucene query string and reads at most 100 hits per page. Retrieval returns the document source.

Start Dex with `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to the server address and load the named connection through the [SDK project settings](../../../../sdkrust/README.md). Run the following commands from this package directory.

```sh
cargo run --locked --example get_document
```

Each example serves its own Flow. Select `get_document`, `search_documents`, `index_document` or `delete_document` with `--example`. With Dex running, `cargo test --locked --all-targets` replays the Go scenarios and exercises each Flow through a 503 retry.

```sh
for source in examples/*.rs; do
  dexcli visualize "$source" --language rust --schema-version 2.0 --lint app --open=false --json --out "/tmp/elasticsearch-$(basename "$source" .rs)"
done
```

The FDG analyzer reports unresolved SDK Step types and an unreachable completion Step. For the indexing example it also reports an unresolved start-input schema for the free-form JSON source. The Worker tests exercise the completion paths. The [Python examples](../python/README.md) provide manifest-backed graphs for configuring the connection in Dex Web.
