# Ashby TypeScript candidate inspection

This runnable Flow calls `getCandidate` through the static `ashby` connection and persists the selected candidate profile. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/ashby/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <candidate-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The Worker registers the additional Ashby Query Flows in [reads.ts](reads.ts). Start the Flow type declared in that file. Where a list returns a continuation cursor, pass it to the next call with the same filters.

The Worker registers the repeat-safe writes in [writes.ts](writes.ts). These Flow types change the configured Ashby account. Each returns the documented resource metadata after Ashby confirms the operation.

The Worker also registers the bounded writes in [bounded-writes.ts](bounded-writes.ts). A create can select `uncertain` after an unconfirmed provider response. `changeApplicationStage` checks the current application stage before resending a potentially accepted request.
