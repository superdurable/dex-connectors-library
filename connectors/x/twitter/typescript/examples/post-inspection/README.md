# X TypeScript post inspection

This runnable Flow calls `getPost` through the static `x-twitter` connection and persists the Post ID and text. Optional branches are unwired and fail the Flow when selected. Configure `access_token` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/x/twitter/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <post-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev -open=false` service.

Run `npm run check` for deterministic package checks. With `DEX_FLOW_SERVICE_ADDRESS` set to the local Dex service, run `npm run test:integration` for the real Worker and Client path.

The same Worker registers [XRecentAuthorPostsTypeScript](author-posts.ts). Start it with a public handle, for example `{"username":"ada"}`. It verifies the handle and returns up to ten recent Posts with their IDs and text. Pass a nonempty `nextToken` to a subsequent `searchRecentPosts` query with the same search expression to read another page.

Generate the source graph from a consumer project with this connector installed and its example copied under `examples/post-inspection/`.

```sh
dexcli visualize examples/post-inspection/author-posts.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/x-author-typescript --open=false
```
