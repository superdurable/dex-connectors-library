# Mixpanel connector for Python

Install with `pip install dex-connector-mixpanel==0.2.0`. The package requires
`dex-connectors-sdk==0.1.0` and `dex-python-sdk>=1.28.0`, and implements all four
Mixpanel operations with the
same branches, defaults, and failure classification as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `trackEvent` | `new_track_event_step` | `imported` | `providerRejected`, `invalidResponse`, `defect` |
| `exportEvents` | `new_export_events_step` | `exported` | `providerRejected`, `invalidResponse`, `defect` |
| `queryProfiles` | `new_query_profiles_step` | `queried` | `providerRejected`, `invalidResponse`, `defect` |
| `listSavedCohorts` | `new_list_saved_cohorts_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |

`trackEvent` posts one event to `/import?strict=1` with the caller's stable
`time` and `distinct_id` and a UUID-shaped `$insert_id` derived from the SHA-256
of the stable call ID, so Mixpanel deduplicates retries. Property names `time`,
`distinct_id`, `$insert_id`, `ip`, and blank names select `defect`. Only a
strict confirmation of one imported record selects `imported`.

`exportEvents` reads raw JSONL for an inclusive `YYYY-MM-DD` range of at most
30 days with a limit from 1 through 100, and returns only each event's name,
distinct ID, time, and insert ID. Raw exports may contain duplicates.

`queryProfiles` reads up to one profile identity. Numeric identities retain the exact decimal spelling supplied by Mixpanel. `listSavedCohorts` accepts a limit from 1 to 1000 and returns each cohort’s ID, name and member count in provider order. Both queries use the project’s `queryBaseUrl`.

All four operations retry on 408, 409, 429, 5xx, and transport failures; 401 and
403 select `providerRejected` with authentication and authorization kinds.
`trackEvent` is declared `repeatOnUnknown: safe`, so it also retries any other
status that is not a definite refusal and a malformed or oversized confirmation.

## Authorization

Create a Dex Web connection named `mixpanel` as described in the
[connector README](../README.md#authorization). The service-account username
and secret travel only in the HTTP Basic `Authorization` header and are
resolved for every attempt.

## Example

[`examples/event_track`](examples/event_track/flow.py) imports one event and
fixes a missing timestamp to the Flow start time. Run the Worker with
`uv run python -m examples.event_track.worker` after `dexcli dev` has loaded
a project containing the `mixpanel` connection.

The same Worker serves [raw event exports](examples/export_events/flow.py), [profile queries](examples/profile_query/flow.py) and [saved cohort lists](examples/saved_cohorts/flow.py). In Dex Web, start `MixpanelProfileQuery` with `distinctID` or `MixpanelSavedCohorts` with `limit`. To inspect the graphs from the Python package directory, run the following commands.

```sh
for example in export_events profile_query saved_cohorts; do
  dexcli visualize "examples/$example/flow.py" --language python --python .venv/bin/python --lint app --schema-version 2.0 --json --open=false --out "/tmp/mixpanel-$example"
done
```

## Tests

`mixpanelmock.Mock` scripts all four operations and defaults to the manifest
answers. Run `uv run pytest tests` for provider parity and manifest contract
checks.

With a local Dex server running, set `DEX_FLOW_SERVICE_ADDRESS` to its address and run `uv run pytest examples/profile_query/integration_test.py`. This exercises all three read operations, retry after a provider 503, and persisted signed 64-bit timestamps using a local HTTP server.
