# Keap TypeScript contact lookup

This runnable Flow reads one Keap contact with `getContact` through the static `keap` connection and persists its profile. Configure secret `personalAccessToken` in Dex Web Connections using the [connection guide](../../../README.md). Optional branches are unwired and fail the Flow when selected.

From `connectors/keap/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- 123`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Replace the sample ID with the ID of a contact in your Keap CRM.

The Worker registers the additional Keap Query Flows in [reads.ts](reads.ts). Start the Flow type declared in that file. Where a list returns a continuation cursor, pass it to the next call with the same filters.

The Worker registers the repeat-safe writes in [writes.ts](writes.ts). These Flow types change the configured Keap account. Each returns the documented resource metadata after Keap confirms the operation.

The Worker also registers the bounded writes in [bounded-writes.ts](bounded-writes.ts). A write can select `uncertain` when the send budget is exhausted without Keap confirming the outcome.
