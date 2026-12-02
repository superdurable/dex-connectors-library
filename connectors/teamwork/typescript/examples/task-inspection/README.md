# Teamwork TypeScript task inspection

This runnable Flow calls `getTask` through the static `teamwork` connection and persists the selected task status. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/teamwork/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <task-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The Worker also registers [Flows for the other eight operations](operations.ts). Each accepts its typed operation input and returns the successful provider response. The integration suite runs all eight against a controlled provider and checks that task creation retries after HTTP 503.
