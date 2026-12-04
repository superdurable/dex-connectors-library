# Iterable TypeScript user inspection

This runnable Flow calls `getUser` through the static `iterable` connection and persists the selected user identity. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/iterable/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <email>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The same Worker registers six Flows in [operations.ts](operations.ts) for user lookup by ID, profile upsert and deletion, list subscribe and unsubscribe, and event tracking. Start `IterableGetUserByIDTypeScript` with a unique Flow ID and input `{"userId":"example-user-id"}`. Use an ID from **Audience > Users** in your Iterable project.

Run `npm run test:integration` with `DEX_FLOW_SERVICE_ADDRESS` pointed at `dexcli dev`. The local tests run all six Flows against Go-recorded provider responses and confirm that a retried tracking request reuses its event ID.
