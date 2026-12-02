# GitLab Flows (TypeScript)

The Worker registers the project lookup Flow and the operation Flows in `operations.ts`. The lookup reads a project through the static `gitlab` Dex Web connection. It persists the safe project request and result. The `found` branch completes the Flow; other provider branches fail when selected.

Configure the `gitlab` connection in Dex Web with a personal access token, then run the Worker with `npm run example:get-project`. In another shell, run `npm run example:get-project:start -- examples/get-project/input.example.json`. Set `DEX_FLOW_SERVICE_ADDRESS` for a Dex dev server at a nondefault address. `projectId` may be a numeric ID or namespace path.

Build and link the package, then generate and lint an FDG 2.0 graph from the TypeScript package directory.

```sh
npm run build
ln -sfn ../.. node_modules/@superdurable/connector-gitlab
dexcli visualize examples/get-project/operations.ts --flow GitLabDeleteReleaseTypeScript --schema-version 2.0 --lint app --json --out /tmp/gitlab-typescript-fdg --open=false
```

With `dexcli dev -open=false` running, set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration`. The tests use a real Dex Worker and local provider fixtures, including a release deletion that confirms absence on retry. Live GitLab authorization and API calls have not been verified.
