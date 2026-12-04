# Iterable Python user inspection

This runnable Flow calls `getUser` through the static `iterable` connection, persists the selected user identity, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections using the [connection guide](../../../README.md).

From `connectors/iterable/python`, run `uv run python -m examples.user_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `IterableUserInspectionPython` with a unique Flow ID and input `{"email":"user@example.com"}`. Replace the sample email with one returned by Iterable.

The same Worker registers six Flows in [operations.py](operations.py) for user lookup by ID, profile upsert and deletion, list subscribe and unsubscribe, and event tracking. Start `IterableGetUserByIDPython` with a unique Flow ID and input `{"userId":"example-user-id"}`. Use an ID from **Audience > Users** in your Iterable project.

Run `uv run pytest examples/user_inspection/integration_test.py` with `DEX_FLOW_SERVICE_ADDRESS` pointed at `dexcli dev`. The local tests run all six Flows against Go-recorded provider responses and confirm that a retried tracking request reuses its event ID.
