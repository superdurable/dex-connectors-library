# Jira Cloud for Rust

| Operation | Step factory | Result |
| --- | --- | --- |
| `getIssue` | `new_get_issue_step` | An issue by key or numeric ID, its plain-text description, and requested extra fields |
| `searchIssues` | `new_search_issues_step` | One page of issues, the exact JQL, and the next-page token when present |
| `createIssue` | `new_create_issue_step` | The stored issue key and numeric ID |
| `transitionIssue` | `new_transition_issue_step` | The prior and current statuses and the selected transition |
| `addComment` | `new_add_comment_step` | The stored comment ID, author account ID when available, and creation time |

Build bounded searches with `IssueSearchFilter`, or provide application-owned
JQL and use `quote_jql_string` for values. Use the same query and page
settings with the returned token. Newly written issues can take time to
appear in search.

For issue creation, select one project key or ID and one issue type name
or ID. Jira uses its configured assignee when `assigneeAccountId` is blank.
Issue descriptions and comment bodies use plain text up to 32767 characters.
Blank lines start paragraphs.

Issue and comment creation check the Call ID property before resending a write with
an unknown outcome. Handle `uncertain` without starting another write
because the original issue or comment may already exist.

Select an issue transition with `transitionId`, `transitionName`, or
`destinationStatusName`. All supplied selectors must identify the same choice.
Provide `resolutionName` when Jira's transition screen requires it. The
synchronous Step saves the transition ID, source status, and destination
before sending. If Jira's outcome is unknown, the next attempt rereads
the issue. It sends the recorded transition only while the issue is still
in its source status and Jira still offers that transition.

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
cargo run --example create_issue
cargo run --example transition_issue
cargo run --example add_comment
```

Start a Flow with one of these inputs.

- `RustJiraGetIssue` takes `{"issueIdOrKey":"OPS-43"}`.
- `RustJiraSearchIssues` takes `{"jql":"project = OPS ORDER BY created DESC","pageSize":25}`.
- `RustJiraCreateIssue` takes `{"projectKey":"OPS","issueTypeName":"Task","summary":"Fire panel wiring","description":"Check wiring"}`. The authorized user needs permission to create issues in the project.
- `RustJiraTransitionIssue` takes `{"issueIdOrKey":"OPS-43","destinationStatusName":"In Progress"}`. Use an available status and a user with permission to transition the issue.
- `RustJiraAddComment` takes `{"issueIdOrKey":"OPS-43","body":"Triage started."}`. The authorized user needs permission to add comments on the issue.

Generate the Flow Definition Graph 2.0 from each example source.

```bash
dexcli visualize examples/get_issue.rs --language rust --flow RustJiraGetIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/search_issues.rs --language rust --flow RustJiraSearchIssues --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/create_issue.rs --language rust --flow RustJiraCreateIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/transition_issue.rs --language rust --flow RustJiraTransitionIssue --schema-version 2.0 --lint app --open=false --json --out -
dexcli visualize examples/add_comment.rs --language rust --flow RustJiraAddComment --schema-version 2.0 --open=false --json --out -
```

## Start a Flow from issue changes

`issueChanged` polls the latest Jira issue versions. The first poll creates
a baseline. Later polls can combine several edits into one version. The
project cursor and inbox survive Worker restarts. A project or site change
records a new baseline. Each site, issue ID, and update time has a stable
event ID, and the example uses that ID to identify the Flow.

Generate the example's Flow Definition Graph and load its trigger binding.
Use the Jira Connector release that supplies the project picker to Dex Web,
such as `v0.25.1` in the example. The Rust source analyzer produces the
Flow graph, and the example adds the binding metadata from its static Rust
declaration.

```bash
dexcli visualize examples/issue_changed.rs --language rust --flow RustJiraIssueChange --schema-version 2.0 --open=false --json --out /tmp/jira-issue-changed
cargo run --example issue_changed -- --add-trigger-binding v0.25.1 < /tmp/jira-issue-changed.json > /tmp/jira-issue-changed-configured.json
dexcli flow-definition upload /tmp/jira-issue-changed-configured.json --server "${DEX_FLOW_SERVICE_ADDRESS:-127.0.0.1:8801}"
```

In Dex Web **Connections**, open `jira` and select `watched-issue-changes`.
Choose a project after authorizing the connection, or leave the picker blank
to watch every browsable project. Run `cargo run --example issue_changed`
with the project configuration. Restart the Worker after a binding change.
`pollInterval` accepts a duration such as `15s`, with a minimum of five
seconds. The provider's quota can pause active bindings on the connection.

## Verification

The conformance test replays Go's recorded provider requests, branches,
outputs, retries, and write checkpoints. The example tests run a real Dex
Worker against a local HTTP fixture seeded with the Go responses. They check
site selection, query recovery after a provider 503, and confirmation of
earlier issue and comment writes across Dex attempts. The transition example
replays an unconfirmed POST and verifies resumption in the recorded source
and destination statuses. The Trigger tests replay
the Go cursor and event recordings. The runnable Trigger test starts a real
Worker, restarts it from a saved position, observes Jira rate-limit backoff,
and starts Flows for the new and updated issues after an expired page token.

```bash
cargo test --locked --lib --test conformance
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --locked --example get_issue --example search_issues --example create_issue --example transition_issue --example add_comment --example issue_changed -- --include-ignored
```
