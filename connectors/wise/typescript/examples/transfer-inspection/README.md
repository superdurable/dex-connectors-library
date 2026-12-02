# Wise TypeScript operations

This runnable Flow calls `getTransfer` through the static `wise` connection and persists the selected transfer status. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/wise/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <transfer-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The same Worker registers all 14 operations. Start `WiseListProfilesTypeScript` with `{"maxProfiles":10}` to list the IDs and types of accessible profiles. The [operation Flows](operations.ts) show the other Flow types and their input models.
