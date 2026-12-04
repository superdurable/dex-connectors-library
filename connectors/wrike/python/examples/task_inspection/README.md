# Wrike Python task inspection

This runnable Flow calls `getTask` through the static `wrike` connection, persists the selected task status, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/wrike/python`, run `uv run python -m examples.task_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `WrikeTaskInspectionPython` with a unique Flow ID and input `{"taskId":"IEAAAABC"}`. Replace the sample task ID with one returned by Wrike.

## List tasks or run a test task lifecycle

The same Worker registers [`WrikeTaskListing` and
`WrikeTestTaskLifecycle`](lifecycle.py) for the static `wrike` connection.

- Start `WrikeTaskListing` with `{"folderId":"IEAFOLDER","pageSize":20}`.
  Replace the example ID with the ID from a Wrike folder URL or API response.
  Supply the returned continuation token as `nextPageToken` to continue.
- Start `WrikeTestTaskLifecycle` with
  `{"folderId":"IEAFOLDER","title":"Dex test task","updatedTitle":"Dex test renamed"}`.
  Use a test folder with permission to create, update, and delete tasks. The
  Flow creates a task, renames it, and moves that task to the Recycle Bin.

From `connectors/wrike/python`, generate strict FDG 2.0:

```sh
for flow in WrikeTaskListing WrikeTestTaskLifecycle; do
  dexcli visualize examples/task_inspection/lifecycle.py --flow "$flow" \
    --python .venv/bin/python --schema-version 2.0 --json --open=false --out "/tmp/$flow"
done
```

Run `uv run pytest examples/task_inspection/integration_test.py` against
the local Dex server. The fixture exercises all five operations and a
simulated 503 during creation.
