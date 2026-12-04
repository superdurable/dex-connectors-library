# Google Tag Manager Python examples

The account Flow lists accessible accounts and persists their paths and names. The resource inspection Flows read one item or one page using the same static `google-tag-manager` connection. Configure Google OAuth in Dex Web using the [connector guide](../../../README.md).

Run `uv run python -m examples.accounts.worker` from this package with the project's `DEX_PROJECT_*` environment and a running `dexcli dev`. Start one of these Flow types in Dex Web with a unique Flow ID. Replace the sample paths with paths from the connected account.

| Flow type | Input |
| --- | --- |
| `GoogleTagManagerAccountsPython` | `{}` |
| `TagManagerGetAccountPython` | `{"path":"accounts/123456"}` |
| `TagManagerListWorkspacesPython` | `{"parentPath":"accounts/123456/containers/987654"}` |
| `TagManagerListVariablesPython` | `{"parentPath":"accounts/123456/containers/987654/workspaces/1"}` |
| `TagManagerGetVariablePython` | `{"path":"accounts/123456/containers/987654/workspaces/1/variables/42"}` |

The worker also registers get Flows for containers, workspaces, tags, triggers, folders, templates, environments, and versions, plus list Flows for triggers, folders, templates, and environments. Each get uses `path`. Each list uses `parentPath` and accepts an optional opaque `pageToken` from a previous page.

Install the Python dependencies with `uv sync --group dev` before generating an FDG.

```sh
dexcli visualize examples/accounts/resources.py --python .venv/bin/python --flow TagManagerListWorkspacesPython --schema-version 2.0 --lint app --json --out /tmp/tagmanager-workspaces --open=false
```

Set `DEX_FLOW_SERVICE_ADDRESS` to a running local Dex service and run `uv run pytest examples/accounts/integration_test.py` to test all resource inspection Flows and an account-list retry with synthetic credentials. Live Google authorization remains unverified.
