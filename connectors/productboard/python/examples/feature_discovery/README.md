# Productboard Python feature discovery

This runnable Flow calls `listFeatures` through the static `productboard` connection, persists the selected page, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/productboard/python`, run `uv run python -m examples.feature_discovery.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `ProductboardFeatureDiscoveryPython` with a unique Flow ID and input `{"pageCursor":""}`. Copy the returned `nextCursor` into `pageCursor` to read another page.

Run `uv run pytest -q` for deterministic package tests. With `DEX_FLOW_SERVICE_ADDRESS` set to the local Dex service, run `uv run pytest examples/feature_discovery/integration_test.py -q` for the real Worker and Client path.


## Feature and note Flows

The same Worker registers the Flows in [`operations.py`](operations.py). Start them by Flow type with a Dex Client and the matching JSON input. Substitute IDs returned by your Productboard account.

| Flow type | Example input |
| --- | --- |
| `ProductboardGetFeaturePython` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardCreateFeaturePython` | `{"name":"Roadmap","parentComponentId":"223e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardRenameFeaturePython` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000","name":"Roadmap"}` |
| `ProductboardDeleteFeaturePython` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardListNotesPython` | `{"pageCursor":"cursor-1"}` |
| `ProductboardGetNotePython` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardCreateTextNotePython` | `{"content":"<p>Feedback.</p>","name":"Example note"}` |
| `ProductboardRenameNotePython` | `{"name":"Renamed note","noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardArchiveNotePython` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardDeleteNotePython` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |

Use a component UUID as the parent when creating a feature. Note creation sends content to Productboard and returns only the note metadata. Reconcile an `uncertain` creation in Productboard before issuing a new create. Feature and note deletion is permanent.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the Python package directory.

```sh
dexcli visualize examples/feature_discovery/operations.py --flow ProductboardGetNotePython --python .venv/bin/python \
  --schema-version 2.0 --lint app --json --out - --open=false
```
