# Wrike TypeScript task inspection

This runnable Flow calls `getTask` through the static `wrike` connection and persists the selected task status. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/wrike/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <task-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

## List tasks or run a test task lifecycle

The same Worker registers [`WrikeTaskListing` and
`WrikeTestTaskLifecycle`](lifecycle.ts) for the static `wrike` connection.

- Start `WrikeTaskListing` with `{"folderId":"IEAFOLDER","pageSize":20}`.
  Replace the example ID with the ID from a Wrike folder URL or API response.
  Supply the returned continuation token as `nextPageToken` to continue.
- Start `WrikeTestTaskLifecycle` with
  `{"folderId":"IEAFOLDER","title":"Dex test task","updatedTitle":"Dex test renamed"}`.
  Use a test folder with permission to create, update, and delete tasks. The
  Flow creates a task, renames it, and moves that task to the Recycle Bin.

From `connectors/wrike/typescript`, generate strict FDG 2.0:

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-wrike
for flow in WrikeTaskListing WrikeTestTaskLifecycle; do
  dexcli visualize examples/task-inspection/lifecycle.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 \
    --json --open=false --out "/tmp/$flow"
done
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex server and run
`npm run test:integration`. The fixture exercises all five operations and
a simulated 503 during creation.
