# Jira Cloud for Java

| Operation | Step factory | Result |
| --- | --- | --- |
| `getIssue` | `JiraSteps.newGetIssueStep` | An issue by key or numeric ID, its plain-text description, and any requested extra fields |
| `searchIssues` | `JiraSteps.newSearchIssuesStep` | One page of issues with the exact JQL and an optional next-page token |
| `createIssue` | `JiraSteps.newCreateIssueStep` | The new Jira issue key and numeric ID |
| `addComment` | `JiraSteps.newAddCommentStep` | The new comment ID, author when available, and creation time |
| `transitionIssue` | `JiraSteps.newTransitionIssueStep` | The issue's previous and resulting statuses and the selected workflow transition |

`JiraClient` uses Atlassian OAuth credentials from the Dex connection.
A blank `cloudId` selects the only Jira site in the grant. Select the site in
Dex Web when the grant covers several sites. The optional response limit
is measured in bytes.

Use `IssueSearchFilter` to construct bounded, escaped clauses, or give Jira
application-owned JQL and quote interpolated values with
`IssueSearchFilter.quoteJqlString`. Use unchanged search criteria with a
next-page token. Jira search can lag behind a recent issue update.

For creation, use one project key or ID and one issue type name or ID.
Descriptions and comments accept plain text up to 32767 characters. Blank
lines separate paragraphs. Creation and comment Mutations check the Jira Call ID property
before resending an unknown write. Handle `uncertain` without starting a new
write because Jira may already have applied the original request.

Select a workflow transition by ID, name, or destination status. Every
selector you supply must match the same transition. The Step checkpoints the
transition and both status IDs before writing. A retry succeeds when Jira
already shows the destination, or repeats the recorded transition if it is
still available from the recorded source. Moving to another status selects
`transitionUnavailable`. Supply a resolution only when Jira's transition
screen accepts one.

## Run the examples

In Dex Web **Connections**, add Jira as `jira` and follow the
[Atlassian authorization guide](../README.md#atlassian-setup).

Run a Dex Server, set `DEX_CONNECTOR_CONFIG_FILE` to the saved Connections
file, and point `DEX_FLOW_SERVICE_ADDRESS` to the server if needed. From
this directory run the Worker with JDK 17 or later.

```bash
./gradlew --include-build ../../../../sdkjava jiraWorker
```

Start a Flow with one of these inputs.

- `JavaJiraGetIssue` takes `{"issueIdOrKey":"OPS-43"}`.
- `JavaJiraSearchIssues` takes `{"jql":"project = OPS ORDER BY created DESC","pageSize":25}`.
- `JavaJiraCreateIssue` takes `{"projectKey":"OPS","issueTypeName":"Task","summary":"Fire panel wiring"}`. The authorized user needs permission to create issues in the project.
- `JavaJiraAddComment` takes `{"issueIdOrKey":"OPS-43","body":"Triage started."}`. The authorized user needs permission to add comments.
- `JavaJiraTransitionIssue` takes `{"issueIdOrKey":"OPS-43","destinationStatusName":"In Progress"}`. The authorized user needs permission to transition the issue.

Generate the Flow Definition Graph 2.0 for each example.

```bash
dexcli visualize examples/io/superdurable/dexconnectors/jira/GetIssueFlow.java --language java --flow JavaJiraGetIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/jira/SearchIssuesFlow.java --language java --flow JavaJiraSearchIssues --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/jira/CreateIssueFlow.java --language java --flow JavaJiraCreateIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/jira/AddCommentFlow.java --language java --flow JavaJiraAddComment --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/jira/TransitionIssueFlow.java --language java --flow JavaJiraTransitionIssue --schema-version 2.0 --open=false --json --out -
```

## Start a Flow from issue changes

`issueChanged` polls Jira for issue versions, so several edits between
polls can arrive as one event. The first poll establishes a baseline.
The project cursor and durable inbox survive Worker restarts. Changing
the watched project or site starts a new baseline. A site, issue ID, and
updated timestamp determine a stable event ID.

Generate the example's Flow Definition Graph and load its Trigger binding.
Use the Jira Connector release that supplies the project picker to Dex Web,
such as `v0.25.1` below. The example adds the binding metadata from the static
Java declaration.

```bash
dexcli visualize examples/io/superdurable/dexconnectors/jira/IssueChangedFlow.java --language java --flow JavaJiraIssueChange --schema-version 2.0 --open=false --json --out /tmp/java-jira-issue-changed
./gradlew --include-build ../../../../sdkjava jiraIssueChangedWorker --args='--add-trigger-binding /tmp/java-jira-issue-changed.json v0.25.1 /tmp/java-jira-issue-changed-configured.json'
dexcli flow-definition upload /tmp/java-jira-issue-changed-configured.json --server "${DEX_FLOW_SERVICE_ADDRESS:-127.0.0.1:8801}"
```

In Dex Web **Connections**, select **watched-issue-changes** on the `jira`
connection. Choose a project after authorization, or leave it blank to
watch every browsable project. Then run the Trigger Worker. Restart it
when you change the selected project. The connection's `pollInterval`
accepts durations such as `15s`, with a minimum of five seconds. A Jira rate
limit can delay all bindings on the same connection.

```bash
./gradlew --include-build ../../../../sdkjava jiraIssueChangedWorker
```

## Verification

The Go conformance fixtures cover request content, outputs, failure branches,
retries, and write checkpoints. The integration test runs the examples against
a Dex Server and a local Jira HTTP fixture. It verifies that the Worker
recovers an accepted issue from its recorded numeric ID and finds a previously
sent comment after an HTTP 500 without repeating either write. It also
reproduces an ambiguous transition response followed by an issue read from
the destination or a third status. Trigger tests replay Go cursor and event
recordings. A real Dex Worker test restarts from a saved cursor, waits
after a Jira 429, recovers from an expired page token, and checks that its
durable delivery inbox is empty after the Flows finish.

```bash
./gradlew --include-build ../../../../sdkjava test
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../../sdkjava dexDevTest
```
