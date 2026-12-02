# Google Tag Manager TypeScript examples

The account Flow lists accessible accounts and persists their paths and names. The resource inspection Flows read one item or one page using the same static `google-tag-manager` connection. Configure Google OAuth in Dex Web using the [connector guide](../../../README.md).

Run `npm run example:worker` from this package with the project's `DEX_PROJECT_*` environment and a running `dexcli dev`. Start one of these Flow types in Dex Web with a unique Flow ID. Replace the sample paths with paths from the connected account.

| Flow type | Input |
| --- | --- |
| `GoogleTagManagerAccountsTypeScript` | `{}` |
| `TagManagerGetAccountTypeScript` | `{"path":"accounts/123456"}` |
| `TagManagerListWorkspacesTypeScript` | `{"parentPath":"accounts/123456/containers/987654"}` |
| `TagManagerListVariablesTypeScript` | `{"parentPath":"accounts/123456/containers/987654/workspaces/1"}` |
| `TagManagerGetVariableTypeScript` | `{"path":"accounts/123456/containers/987654/workspaces/1/variables/42"}` |

The worker also registers get Flows for containers, workspaces, tags, triggers, folders, templates, environments, and versions, plus list Flows for triggers, folders, templates, and environments. Each get uses `path`. Each list uses `parentPath` and accepts an optional opaque `pageToken` from a previous page.

Build and link the local TypeScript package before generating an FDG.

```sh
npm ci
npm run build
mkdir -p node_modules/@superdurable
ln -sfn ../.. node_modules/@superdurable/connector-google-tag-manager
```

```sh
dexcli visualize examples/accounts/resources.ts --flow TagManagerListWorkspacesTypeScript --schema-version 2.0 --lint app --json --out /tmp/tagmanager-workspaces --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running local Dex service and run `npm run test:integration` to test all resource inspection Flows and an account-list retry with synthetic credentials. Live Google authorization remains unverified.
