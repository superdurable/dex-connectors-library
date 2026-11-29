# Contentful connector for Python

Install with `pip install dex-connector-contentful==0.2.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements the
eight Content Delivery API Queries with the same
branches, defaults, and failure classification as the Go module. Each output
keeps the provider's JSON response untouched in `data`.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `getEntry` | `new_get_entry_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listEntries` | `new_list_entries_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getAsset` | `new_get_asset_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listAssets` | `new_list_assets_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getContentType` | `new_get_content_type_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listContentTypes` | `new_list_content_types_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getSpace` | `new_get_space_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listLocales` | `new_list_locales_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |

Space, environment, and resource IDs must be letters, digits, `_`, or `-`; each collection accepts `limit` up to 1000 and a nonnegative `skip`. 408, 409, 429, 5xx, and transport failures retry. HTTP 404
selects `notFound` where the operation declares it; other non-200 responses
select `providerRejected` with authentication (401), authorization (403), or
validation (400, 422) failure kinds. A successful body without the expected
top-level shape is `invalidResponse`.

## Authorization

Create a Dex Web connection named `contentful` as described in the
[connector README](../README.md#authorization-and-configuration). The Content Delivery API token travels only in the `Authorization: Bearer` header and is resolved for every attempt.

## Example

[`examples/sample_contentful`](examples/sample_contentful/flow.py) runs one
`getEntry` read and records the result. Run the Worker with
`uv run python -m examples.sample_contentful.worker` after `dexcli dev` has
loaded a project containing the `contentful` connection.

## Tests

`contentfulmock.Mock` scripts all eight Queries and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.


[InspectDeliveryFlow](examples/sample_contentful/delivery.py) reads one of `space`,
`asset`, `assets`, `contentType`, `contentTypes`, or `locales`. Supply the
space ID, the environment for environment resources, and the resource ID for
single asset and content-type reads. Collection pages accept a limit and offset.

With a local Dex service, run the example's real Worker test and lint its graph:

```sh
uv run pytest examples/sample_contentful/integration_test.py
uv run dexcli visualize examples/sample_contentful/delivery.py --language python --schema-version 2.0 --lint app --json --open=false
```
