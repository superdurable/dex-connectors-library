# Shortcut Python story inspection

This runnable Flow calls `getStory` through the static `shortcut` connection, persists selected Story metadata, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_token` and leave `baseUrl` blank for the public API in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/shortcut/python`, run `uv run python -m examples.story_inspection.worker` with the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start Flow type `ShortcutStoryInspectionPython` with a unique Flow ID and input `{"storyId":"12345"}`. Replace the sample ID with a real Story ID.

For strict FDG 2.0 verification, run:

```bash
dexcli visualize examples/story_inspection/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/shortcut-python-fdg --open=false
```

The integration test exercises a real Dex Worker and Client against a local provider fake and retries a 503 before persisting the response.

## Search and disposable story lifecycle

The same Worker registers both example Flows. Start one with a unique Flow ID in Dex Web.

| Flow type | Example input |
| --- | --- |
| `ShortcutStorySearchPython` | `{"query":"type:chore","pageSize":25}` |
| `ShortcutTestStoryLifecyclePython` | `{"workflowStateId":"678","title":"Dex disposable example","updatedTitle":"Dex renamed example"}` |

Choose a workflow state ID from a Shortcut workspace where you can create and remove test stories. The lifecycle creates a chore, renames it, and deletes that same story. Search returns a single page. Pass its `next` token with the same query and page size to retrieve another page.

```sh
for flow in ShortcutStorySearchPython ShortcutTestStoryLifecyclePython; do
  dexcli visualize examples/story_inspection/lifecycle.py --flow "$flow" --python .venv/bin/python \
    --schema-version 2.0 --lint app --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 uv run pytest examples/story_inspection/integration_test.py
```

The integration test exercises all five operations against simulated Shortcut responses through a real Dex Worker. Live workspace behavior remains unverified.
