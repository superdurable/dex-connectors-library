# Klaviyo connector for Python

Install with `pip install dex-connector-klaviyo==0.2.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements the
manifest queries `getProfile` and `listProfiles` and the mutation `createEvent` with the
same branches, defaults, and failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `getProfile` | `new_get_profile_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createEvent` | `new_create_event_step` | `accepted` | `providerRejected`, `defect` |
| `listProfiles` | `new_list_profiles_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |

`createEvent` sends the SHA-256 hex digest of the stable call ID as the
event's `unique_id`, so Klaviyo deduplicates retries; only HTTP 202 selects
`accepted`. All three operations retry on 408, 409, 429, 5xx, and transport
failures; 401 and 403 select `providerRejected` with authentication and
authorization kinds. Every request sends `revision: 2026-10-15`.

## Authorization

Create a Dex Web connection named `klaviyo` as described in the
[connector README](../README.md#authorization). The private API key travels
only in the `Authorization: Klaviyo-API-Key` header and is resolved for every
attempt.

## Example

[`examples/profile_event`](examples/profile_event/flow.py) submits one event
for a profile email. Run the Worker with
`uv run python -m examples.profile_event.worker` after `dexcli dev` has loaded
a project containing the `klaviyo` connection.

## Tests

`klaviyomock.Mock` scripts both operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

## Profile directory

The [profile directory Flow](examples/profile_directory/flow.py) reads a single page through the named `klaviyo` connection with `profiles:read` access. Set the page size to 1–100 or use zero for 20. A blank email includes all visible profiles. Pass the returned cursor into the next request until it is empty. The Flow stores profile IDs, available email addresses, and the cursor.

From this package directory, run the Worker and generate its FDG 2.0 graph with the configured project and a running Dex service.

```sh
uv run python -m examples.profile_directory.worker
uv run dexcli visualize examples/profile_directory/flow.py --python .venv/bin/python --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/klaviyo-profiles-python
```
