# Cloudflare connector for Python

Install with `pip install dex-connector-cloudflare==0.2.0`. The package requires
`dex-connectors-sdk==0.14.0` and `dex-python-sdk>=1.28.0`. It implements all eight
[Cloudflare operations](../README.md).

In 0.2.0, custom connection bindings must supply the six added operations.
The package's connection factories supply them automatically.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listZones` | `new_list_zones_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `purgeCacheByURLs` | `new_purge_cache_by_urls_step` | `purged` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createDNSRecord` | `new_create_dns_record_step` | `created` | `providerRejected`, `uncertain`, `defect` |
| `purgeEntireCache` | `new_purge_entire_cache_step` | `purged` | `notFound`, `providerRejected`, `defect` |
| `listDNSRecords` | `new_list_dns_records_step` | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `getDNSRecord` | `new_get_dns_record_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `updateDNSRecord` | `new_update_dns_record_step` | `updated` | `notFound`, `providerRejected`, `defect` |
| `deleteDNSRecord` | `new_delete_dns_record_step` | `deleted` | `notFound`, `providerRejected`, `defect` |

`listZones` reads the first page of `/zones` and requires `success: true` with
a `result` list. `purgeCacheByURLs` posts 1 through 30 absolute HTTP or HTTPS
URLs without user information to `/zones/<zoneId>/purge_cache`; repeating the
same purge has the same effect, so retries are safe. Acceptance does not
guarantee a cache miss.

Go-recorded scenarios verify response classification and retries for all eight
operations, including bounded DNS creation and read-back by record ID.

## Authorization

Create a Dex Web connection named `cloudflare` as described in the
[connector README](../README.md#authorization). The API token travels only in
the `Authorization: Bearer` header and is resolved for every attempt.

## Example

[`examples/cloudflare_lookup`](examples/cloudflare_lookup/flow.py) lists the
first zone page. Run the Worker with
`uv run python -m examples.cloudflare_lookup.worker` after `dexcli dev` has
loaded a project containing the `cloudflare` connection. The same Worker registers
[six DNS and cache Flows](examples/cloudflare_lookup/operations.py).

## Tests

`cloudflaremock.Mock` scripts all eight operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

With `DEX_FLOW_SERVICE_ADDRESS` set to a running `dexcli dev` service, run `uv run pytest examples/cloudflare_lookup/integration_test.py` to verify the six Flows against local provider fixtures. Live Cloudflare authorization and API calls remain unverified.
