# File a GitHub issue and acknowledge it

`GitHubIssueFilingPython` creates a repository issue and then comments on the
confirmed issue number. Its result contains the issue number, comment ID,
comment URL and creation time.

Set up the `github-issue-filing` connection in Dex Web using the OAuth App
and callback URL in the [GitHub connector guide](../../../README.md).
Select `github-oauth-repository` and authorize the `repo` scope with an
account that can create issues and comments in your test repository.

From the Python package directory, run `uv sync --locked`, set
`DEX_FLOW_SERVICE_ADDRESS` to the gRPC address of a running Dex service, and
run `uv run python -m examples.issue_filing.main`. In Dex Web, start the Flow
with your repository and an issue to file. This example creates a real issue
and comment when connected to GitHub.

```json
{"owner":"octocat","repository":"hello-world","title":"Triage an import error","body":"The CSV import failed on the last row."}
```

Each Step appends its own hidden Markdown marker. After an ambiguous POST, the
Worker checks GitHub for a matching marker from the authenticated account.
Issue recovery scans up to five pages of recently created issues. Comment
recovery checks the first page and then the newest pages, up to five pages
total. A stored issue number or comment ID allows a direct lookup. Both Steps
default to three possibly effective sends. Passing `issue_send_limit=1` to
the example Flow disables issue resends and still allows read-back.

Run the graph check and the two real Dex recovery tests from the Python package
directory. The tests provide synthetic GitHub responses.

```sh
dexcli visualize examples/issue_filing/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/github-issue-filing --open=false
uv run pytest -q examples/issue_filing/integration_test.py
```
