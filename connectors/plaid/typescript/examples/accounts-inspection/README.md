# Plaid TypeScript accounts inspection

This runnable Flow calls `getAccounts` through the static `plaid` connection and persists the selected account routing summaries. Optional branches are unwired and fail the Flow when selected. Configure `client_id`, `secret`, and `access_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/plaid/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <accounts-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

The same Worker serves two additional Flow types. Start `PlaidItemInspectionTypeScript` with input `{}` to read the linked Item's identity, institution and products. Start `PlaidItemDisconnectionTypeScript` with `{}` only to offboard the linked Item. Removal invalidates the connection's access token. Each Flow operates on the Item bound to the static `plaid` connection.

Generate each example’s FDG 2.0 graph from the TypeScript package directory. Link the local package so Dex CLI can read its connector descriptor.

```sh
mkdir -p node_modules/@superdurable
test -e node_modules/@superdurable/connector-plaid || ln -s ../.. node_modules/@superdurable/connector-plaid
dexcli visualize examples/accounts-inspection/flow.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-typescript-flow
dexcli visualize examples/accounts-inspection/item-inspection.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-typescript-item-inspection
dexcli visualize examples/accounts-inspection/item-disconnection.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-typescript-item-disconnection
```
