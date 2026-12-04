# Read a GitHub issue page

Start a local Dex service with `dexcli dev -open=false`. In Dex Web Connections,
configure `github-repository-issues` with the GitHub OAuth App and callback URL
described in the [connector guide](../../../README.md). Select public read-only
authorization for public issues or repository authorization for private issues
that the account can access.

From the Python package directory, run `uv sync --locked`, set
`DEX_FLOW_SERVICE_ADDRESS` to the service's gRPC address, then run
`uv run python -m examples.repository_issues.main`. Start
`GitHubRepositoryIssuesPython` with this input.

```json
{"owner":"octocat","repository":"hello-world","state":"all","pageSize":30,"maxBodyCharacters":4000}
```

The result contains bounded issue bodies and a one-based `nextPage`. A page
containing only pull requests can have no issues and still have a next page.
Zero marks the end of pagination.

Generate the FDG and run the example's real Worker integration test from the package directory.

```sh
dexcli visualize examples/repository_issues/flow.py --language python --python .venv/bin/python --schema-version 2.0 --lint app --json --out /tmp/github-issue-page --open=false
uv run pytest -q examples/repository_issues/integration_test.py
```
