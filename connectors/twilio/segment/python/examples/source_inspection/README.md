# Segment Python source inspection

This runnable Flow calls `getSource` through the static `segment` connection, persists the selected Source identity, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/twilio/segment/python`, run `uv run python -m examples.source_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `SegmentSourceInspectionPython` with a unique Flow ID and input `{"sourceId":"source123"}`. Replace the sample source ID with one returned by Segment.

## List Sources or run a test Source lifecycle

The same Worker registers [`SegmentSourceListing` and
`SegmentTestSourceLifecycle`](lifecycle.py) for the static `segment` connection.

- Start `SegmentSourceListing` with `{"count":20}` to read the first page.
  Supply a returned cursor to continue listing.
- Start `SegmentTestSourceLifecycle` with
  `{"slug":"dex-test-source","metadataId":"<catalog ID>","name":"Dex test"}`.
  Use a test Workspace and a new slug. Find the ID for a Source type that
  requires no settings in the [Segment Sources catalog](https://docs.segmentapis.com/tag/Catalog/).
  The Flow creates a disabled Source, renames it, and deletes the created ID.

From `connectors/twilio/segment/python`, generate strict FDG 2.0 for both Flows:

```sh
for flow in SegmentSourceListing SegmentTestSourceLifecycle; do
  dexcli visualize examples/source_inspection/lifecycle.py --flow "$flow" \
    --python .venv/bin/python --schema-version 2.0 --json --open=false --out "/tmp/$flow"
done
```

Run `uv run pytest examples/source_inspection/integration_test.py` with
`DEX_FLOW_SERVICE_ADDRESS` set to the local Dex server. It exercises all five
operations and a simulated 503 during creation.
