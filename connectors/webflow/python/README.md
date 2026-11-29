# Webflow connector for Python

Version 0.2.0 provides six Webflow CMS Query Steps. Each returns the provider
document in `data`. Collection and item detail reads use the `found` branch.
List operations use `listed`.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listCollectionItems` | `new_list_collection_items_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getCollectionItem` | `new_get_collection_item_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listCollections` | `new_list_collections_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getCollection` | `new_get_collection_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listLiveCollectionItems` | `new_list_live_collection_items_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getLiveCollectionItem` | `new_get_live_collection_item_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |

Site, collection, and item IDs must be 24 hexadecimal characters. Both item list operations accept `limit` up to 100 and a nonnegative `offset`. 408, 409, 429, 5xx, and transport failures retry. HTTP 404
selects `notFound` where the operation declares it; other non-200 responses
select `providerRejected` with authentication (401), authorization (403), or
validation (400, 422) failure kinds. A successful body without the expected
top-level shape is `invalidResponse`.

## Authorization

Create a Dex Web connection named `webflow` as described in the
[connector README](../README.md#authorization-and-configuration). The site API token travels only in the `Authorization: Bearer` header and is resolved for every attempt.

## Example

[`examples/sample_webflow`](examples/sample_webflow/flow.py) runs one
`listCollectionItems` read and records the result. Run the Worker with
`uv run python -m examples.sample_webflow.worker` after `dexcli dev` has
loaded a project containing the `webflow` connection.

The same Worker serves `WebflowCollectionSchema`. Given a site ID, this Flow
lists the site's collections and returns the first collection's schema. An
empty site completes with `data` set to null. [Collection schema Flow](examples/sample_webflow/collection_schema.py)

## Tests

The generated `webflowmock.Mock` supplies all six Queries. Applications that
construct a connection with `new_connection_with_operations` must now supply the
four additional Queries. Run `uv run pytest tests` for the provider suite.

With a local Dex server running, set `DEX_FLOW_SERVICE_ADDRESS` and run
`uv run pytest examples/sample_webflow/integration_test.py` to exercise retries,
schema discovery, and an empty site. To generate the FDG 2.0 graph, run
`uv run dexcli visualize examples/sample_webflow/collection_schema.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/webflow-schema`.
