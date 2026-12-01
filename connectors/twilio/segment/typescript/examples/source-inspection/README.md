# Segment TypeScript source inspection

This runnable Flow calls `getSource` through the static `segment` connection and persists the selected Source identity. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/twilio/segment/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <source-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

## List Sources or run a test Source lifecycle

The same Worker registers [`SegmentSourceListing` and
`SegmentTestSourceLifecycle`](lifecycle.ts) for the static `segment` connection.

- Start `SegmentSourceListing` with `{"count":20}` to read the first page.
  Supply a returned cursor to continue listing.
- Start `SegmentTestSourceLifecycle` with
  `{"slug":"dex-test-source","metadataId":"<catalog ID>","name":"Dex test"}`.
  Use a test Workspace and a new slug. Find the ID for a Source type that
  requires no settings in the [Segment Sources catalog](https://docs.segmentapis.com/tag/Catalog/).
  The Flow creates a disabled Source, renames it, and deletes the created ID.

From `connectors/twilio/segment/typescript`, generate strict FDG 2.0:

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-twilio-segment
for flow in SegmentSourceListing SegmentTestSourceLifecycle; do
  dexcli visualize examples/source-inspection/lifecycle.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 \
    --json --open=false --out "/tmp/$flow"
done
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex server and run
`npm run test:integration`. The integration test exercises all five operations
and a simulated 503 during creation.
