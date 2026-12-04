# Update GitHub issue state and labels

The Worker registers two independent Flows. Set up the
`github-issue-updates` connection in Dex Web using the GitHub OAuth App and
callback URL in the [connector guide](../../../README.md). Select the
`github-oauth-repository` method and authorize its `repo` scope with an
account that can update the target issue. The public read-only method selects
`insufficientScope` before sending an update.

From the Python package directory, run `uv sync --locked`, set
`DEX_FLOW_SERVICE_ADDRESS` to a running Dex service, and run
`uv run python -m examples.issue_updates.main`. Use a disposable issue for
live verification. Both examples change the selected issue.

| Flow | Example start input |
| --- | --- |
| `GitHubSetIssueStatePython` | `{"owner":"octocat","repository":"hello-world","issueNumber":42,"state":"closed","stateReason":"completed"}` |
| `GitHubReplaceIssueLabelsPython` | `{"owner":"octocat","repository":"hello-world","issueNumber":42,"labels":["triaged"]}` |

The state Flow returns the confirmed state, reason and update time. The label
Flow replaces the full set. Passing an empty list removes all labels. Both
operations can resend the same absolute update after an interrupted request or
an unusable success response.

From the package directory, verify the graphs and run the example test. The
test sends fixture requests through a real Dex Worker.

```sh
for operation in set_issue_state replace_issue_labels; do
  dexcli visualize "examples/issue_updates/$operation.py" --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --out "/tmp/github-$operation" --open=false
done
uv run pytest -q examples/issue_updates/integration_test.py
```
