# Shortcut TypeScript story inspection

This runnable Flow calls `getStory` through the static `shortcut` connection, persists the selected fields, and completes. Optional branches are unwired and fail the Flow when selected. Configure `api_token` and leave `baseUrl` blank for the public API in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/shortcut/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <story-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

For strict FDG 2.0 verification, build the package and make its own package import visible to the analyzer:

```bash
npm run build
npm install --prefix examples/story-inspection --no-save --no-package-lock --ignore-scripts .
dexcli visualize examples/story-inspection/flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/shortcut-ts-fdg --open=false
```

The generated FDG must report `valid: true` with no diagnostics.

## Search and disposable story lifecycle

The same Worker registers both example Flows. Start one with a unique Flow ID in Dex Web.

| Flow type | Example input |
| --- | --- |
| `ShortcutStorySearchTypeScript` | `{"query":"type:chore","pageSize":25}` |
| `ShortcutTestStoryLifecycleTypeScript` | `{"workflowStateId":"678","title":"Dex disposable example","updatedTitle":"Dex renamed example"}` |

Choose a workflow state ID from a Shortcut workspace where you can create and remove test stories. The lifecycle creates a chore, renames it, and deletes that same story. Search returns a single page. Pass its `next` token with the same query and page size to retrieve another page.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-shortcut
for flow in ShortcutStorySearchTypeScript ShortcutTestStoryLifecycleTypeScript; do
  dexcli visualize examples/story-inspection/lifecycle.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

The integration test exercises all five operations against simulated Shortcut responses through a real Dex Worker. Live workspace behavior remains unverified.
