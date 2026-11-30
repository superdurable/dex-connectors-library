# Elasticsearch TypeScript connector

Use the typed Steps below for index management, document reads and writes, and search. Document source and index metadata may contain sensitive application data.

Start Dex with `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. Configure the named `elasticsearch` connection with the cluster REST endpoint and internal user in Dex Web Connections. Choose an account with permissions for the operations the Flow uses.

| Operation | Runnable Flow |
| --- | --- |
| `indexDocument` | [indexDocument](examples/provider-operations/document-index-flow.ts) |
| `deleteDocument` | [deleteDocument](examples/provider-operations/document-delete-flow.ts) |
| `searchDocuments` | [searchDocuments](examples/provider-operations/document-search-flow.ts) |
| `createIndex` | [createIndex](examples/provider-operations/create-index-flow.ts) |
| `deleteIndex` | [deleteIndex](examples/provider-operations/delete-index-flow.ts) |
| `getIndex` | [getIndex](examples/provider-operations/get-index-flow.ts) |
| `listIndices` | [listIndices](examples/provider-operations/list-indices-flow.ts) |
| `getDocument` | [getDocument](examples/provider-operations/get-document-flow.ts) |
| `createDocument` | [createDocument](examples/provider-operations/create-document-flow.ts) |
| `updateDocument` | [updateDocument](examples/provider-operations/update-document-flow.ts) |

A generated-ID creation checkpoints the returned ID for read-back. If an earlier send has an unknown outcome, the configured send cap bounds the number of possible creations. Stable-ID replacement and absolute field updates retry against the same document.

Run `npm ci` and `npm run example:worker` from the package directory. The [example README](examples/provider-operations/README.md) includes FDG 2.0 generation commands.
