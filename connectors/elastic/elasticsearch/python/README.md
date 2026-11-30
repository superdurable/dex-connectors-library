# Elasticsearch Python connector

Use the typed Steps below for index management, document reads and writes, and search. Document source and index metadata may contain sensitive application data.

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Configure the named `elasticsearch` connection with the cluster REST endpoint and internal user in Dex Web Connections. Choose an account with permissions for the operations the Flow uses.

| Operation | Runnable Flow |
| --- | --- |
| `indexDocument` | [indexDocument](examples/document_index/flow.py) |
| `deleteDocument` | [deleteDocument](examples/document_delete/flow.py) |
| `searchDocuments` | [searchDocuments](examples/document_search/flow.py) |
| `createIndex` | [createIndex](examples/create_index/flow.py) |
| `deleteIndex` | [deleteIndex](examples/delete_index/flow.py) |
| `getIndex` | [getIndex](examples/get_index/flow.py) |
| `listIndices` | [listIndices](examples/list_indices/flow.py) |
| `getDocument` | [getDocument](examples/get_document/flow.py) |
| `createDocument` | [createDocument](examples/create_document/flow.py) |
| `updateDocument` | [updateDocument](examples/update_document/flow.py) |

A generated-ID creation checkpoints the returned ID for read-back. If an earlier send has an unknown outcome, the configured send cap bounds the number of possible creations. Stable-ID replacement and absolute field updates retry against the same document.

Run `uv run python -m examples.worker` from this package directory. Generate the Worker’s Flow Definition Graphs with the following command.

```sh
for source in examples/*/flow.py; do
  dexcli visualize "$source" --language python --schema-version 2.0 --lint app --open=false --json --out "/tmp/elasticsearch-$(basename "$(dirname "$source")")"
done
```
