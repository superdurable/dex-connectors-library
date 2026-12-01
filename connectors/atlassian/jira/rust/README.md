# Jira Cloud for Rust

| Operation | Step factory | Result |
| --- | --- | --- |
| `getIssue` | `new_get_issue_step` | An issue by key or numeric ID, its plain-text description, and requested extra fields |
| `searchIssues` | `new_search_issues_step` | One page of issues, the exact JQL, and the next-page token when present |

Build bounded searches with `IssueSearchFilter`, or provide application-owned
JQL and use `quote_jql_string` for values. Use the same query and page
settings with the returned token. Newly written issues can take time to
appear in search.

## Run the examples

In Dex Web **Connections**, add Jira with the name `jira` and complete
the [Atlassian authorization steps](../README.md#atlassian-setup).
Choose the Jira site when the grant covers multiple sites. A blank
`cloudId` uses the sole site the grant covers. The optional response limit
is in bytes.

Use the installed project's configuration to run the Worker against a
running Dex Server. When using local Dex Web, set
`DEX_CONNECTOR_CONFIG_FILE` to the file shown in Connections. The Worker
reads the OAuth credential from the connection at call time.

```bash
cargo run --example get_issue
cargo run --example search_issues
```

Start `RustJiraGetIssue` with `{"issueIdOrKey":"OPS-43"}`, or start
`RustJiraSearchIssues` with `{"jql":"project = OPS ORDER BY created DESC","pageSize":25}`.
The runnable [issue lookup](examples/get_issue.rs) and
[search](examples/search_issues.rs) use the same connection.

Generate the Flow Definition Graph 2.0 from either example source.

```bash
dexcli visualize examples/get_issue.rs --language rust --flow RustJiraGetIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/search_issues.rs --language rust --flow RustJiraSearchIssues --schema-version 2.0 --open=false --json --out -
```

## Verification

The conformance test replays Go's recorded provider requests, branches,
outputs, and retries for both operations. The example tests run a real Dex
Worker against a local HTTP fixture seeded with the Go responses. They check
site selection and successful results after a provider 503.

```bash
cargo test --locked --test conformance
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example get_issue --example search_issues -- --include-ignored
```
