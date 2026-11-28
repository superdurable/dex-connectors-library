# Lucid Python document discovery

This runnable Flow calls `listDocuments` through the static `lucid` connection, persists the selected page, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/lucid/python`, run `uv run python -m examples.document_discovery.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `LucidDocumentDiscoveryPython` with a unique Flow ID and input `{"pageToken":""}`. Copy the returned `nextPageToken` into `pageToken` to read another page.

Run `uv run pytest -q` for deterministic package tests. With `DEX_FLOW_SERVICE_ADDRESS` set to the local Dex service, run `uv run pytest examples/document_discovery/integration_test.py -q` for the real Worker and Client path.

The same Worker also registers `LucidSearchDocumentDetailsPython`. Start that Flow in Dex Web with `{"keywords":"roadmap","pageToken":""}`. It returns the first match’s metadata in `document`, or `null` when the search page is empty. The optional `pageToken` selects a subsequent page. See the [Flow source](search_details.py).

Generate the Flow graph from the package directory with the following command.

```sh
uv run dexcli visualize examples/document_discovery/search_details.py --language python --schema-version 2.0 --lint app --json --out /tmp/lucid-python-search --open=false
```
