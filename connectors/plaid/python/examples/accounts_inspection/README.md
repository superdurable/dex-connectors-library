# Plaid Python accounts inspection

This runnable Flow calls `getAccounts` through the static `plaid` connection, persists the selected account routing summaries, and completes. Optional branches are unwired and fail the Flow when selected. Configure `client_id`, `secret`, and `access_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/plaid/python`, run `uv run python -m examples.accounts_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `PlaidAccountsInspectionPython` with a unique Flow ID and input `{"itemId":"item_123456"}`. Replace the sample Item ID with one returned by Plaid.

The same Worker serves two additional Flow types. Start `PlaidItemInspectionPython` with input `{}` to read the linked Item's identity, institution and products. Start `PlaidItemDisconnectionPython` with `{}` only to offboard the linked Item. Removal invalidates the connection's access token. Each Flow operates on the Item bound to the static `plaid` connection.

Generate each example's FDG 2.0 graph from the language package directory.

```sh
dexcli visualize examples/accounts_inspection/flow.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-python-flow
dexcli visualize examples/accounts_inspection/item_inspection.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-python-item_inspection
dexcli visualize examples/accounts_inspection/item_disconnection.py --language python --schema-version 2.0 --lint app --open=false --json --out /tmp/plaid-python-item_disconnection
```
