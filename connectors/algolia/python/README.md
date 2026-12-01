# Algolia connector for Python

Install with `pip install dex-connector-algolia==0.3.0`. The package requires
`dex-connectors-sdk==0.12.0` and implements every operation in the
[Algolia connector contract](../README.md).

| Operation | Factory | Happy branch |
| --- | --- | --- |
| `search` | `new_search_step` | `searched` |
| `getObject` | `new_get_object_step` | `found` |
| `listIndices` | `new_list_indices_step` | `listed` |
| `saveObject` | `new_save_object_step` | `saved` |
| `partialUpdateObject` | `new_partial_update_object_step` | `updated` |
| `deleteObject` | `new_delete_object_step` | `deleted` |

Write results include a stable record ID and the queued Algolia task ID. A
partial update sets only the supplied string attributes on an existing record.

Create a Dex Web connection named `algolia` using the
[authorization guide](../README.md#authorization). The Worker resolves the API
key at call time and transmits it in the `x-algolia-api-key` header.

## Run the examples

From `connectors/algolia/python`, run `uv sync`. Set
`DEX_FLOW_SERVICE_ADDRESS` to the address printed by `dexcli dev -open=false`
and run `uv run python -m examples.index_search.worker`.

- [`AlgoliaIndexSearch`](examples/index_search/flow.py) accepts
  `{"indexName":"products","query":"notebook"}`.
- [`AlgoliaIndexListing`](examples/index_search/index_maintenance.py) accepts
  `{"page":1,"hitsPerPage":20}`.
- [`AlgoliaTestRecordMaintenance`](examples/index_search/index_maintenance.py)
  accepts `{"indexName":"test-records","objectID":"example-1","name":"Updated"}`.
  Use a disposable record. The Flow looks it up, sets its display name, and
  queues deletion.

Generate the strict Flow Definition Graph 2.0 files with the same interpreter:

```sh
for flow in AlgoliaIndexListing AlgoliaTestRecordMaintenance; do
  dexcli visualize examples/index_search/index_maintenance.py --flow "$flow" \
    --python .venv/bin/python --schema-version 2.0 --json --open=false --out "/tmp/$flow"
done
```

Run `uv run pytest` for Go-recorded provider parity. Run
`uv run pytest examples/index_search/integration_test.py` against the local
Dex server to exercise the Worker, persistence, and retry behavior with
simulated Algolia responses.

For custom operation bindings, supply all six operations to
`new_connection_with_operations` using keyword arguments. For scripted tests,
`algoliamock.Mock` supplies default answers and lets tests set per-operation
responses.
