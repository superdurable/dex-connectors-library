# Pinecone connector for Python

Install with `pip install dex-connector-pinecone==0.2.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`. It implements all eight
operations and replays the Go-recorded provider cases.

In 0.2.0, custom connection bindings must supply the six added operations. The
package's connection factories supply them automatically.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `upsertVectors` | `new_upsert_vectors_step` | `upserted` | `providerRejected`, `invalidResponse`, `defect` |
| `queryVectors` | `new_query_vectors_step` | `queried` | `providerRejected`, `invalidResponse`, `defect` |
| `fetchVectors` | `new_fetch_vectors_step` | `fetched` | `providerRejected`, `invalidResponse`, `defect` |
| `listVectorIDs` | `new_list_vector_ids_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `describeIndexStats` | `new_describe_index_stats_step` | `described` | `providerRejected`, `invalidResponse`, `defect` |
| `updateVector` | `new_update_vector_step` | `updated` | `providerRejected`, `invalidResponse`, `defect` |
| `deleteVectors` | `new_delete_vectors_step` | `deleted` | `providerRejected`, `invalidResponse`, `defect` |
| `clearNamespace` | `new_clear_namespace_step` | `cleared` | `providerRejected`, `invalidResponse`, `defect` |

`upsertVectors` posts 1 through 1000 vectors with unique stable IDs to
`/vectors/upsert`; replacing by ID makes a retry safe. Coordinates are rounded
to 32-bit floats and written exactly as the Go module writes them. Only an
`upsertedCount` from zero through the batch size selects `upserted`.
`queryVectors` posts one dense vector and a `topK` from 1 through 10000 to
`/query` and returns Pinecone's JSON, which must contain a `matches` list,
untouched in `data`.

Every request sends `X-Pinecone-Api-Version: 2025-04`. Queries can select
`invalidResponse` for malformed, incomplete, or oversized JSON. Writes retry
when the response does not confirm acceptance or a definite refusal.

## Authorization

Create a Dex Web connection named `pinecone` as described in the
[connector README](../README.md#authorization-and-configuration), with the
index host as `baseUrl`. The API key travels only in the `Api-Key` header and
is resolved for every attempt.

## Example

[`examples/sample_pinecone`](examples/sample_pinecone/flow.py) upserts the start
input's vectors. Run the Worker with
`uv run python -m examples.sample_pinecone.worker` after `dexcli dev` has
loaded a project containing the `pinecone` connection. The same Worker registers
the six [vector management Flows](examples/sample_pinecone/operations.py). To read
index counts, start `PineconeDescribeIndexStatsPython` with a unique Flow ID and
input `{}`.

## Tests

`pineconemock.Mock` scripts all eight operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

With `DEX_FLOW_SERVICE_ADDRESS` pointed at `dexcli dev`, run `uv run pytest examples/sample_pinecone/integration_test.py` to exercise the six management Flows across real Dex. Live Pinecone authorization and API calls remain unverified.
