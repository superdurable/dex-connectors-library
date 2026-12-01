# Jira Cloud for Java

| Operation | Step factory | Result |
| --- | --- | --- |
| `getIssue` | `JiraSteps.newGetIssueStep` | An issue by key or numeric ID, its plain-text description, and any requested extra fields |
| `searchIssues` | `JiraSteps.newSearchIssuesStep` | One page of issues with the exact JQL and an optional next-page token |

`JiraClient` uses Atlassian OAuth credentials from the Dex connection.
A blank `cloudId` selects the only Jira site in the grant. Select the site in
Dex Web when the grant covers several sites. The optional response limit
is measured in bytes.

Use `IssueSearchFilter` to construct bounded, escaped clauses, or give Jira
application-owned JQL and quote interpolated values with
`IssueSearchFilter.quoteJqlString`. Use unchanged search criteria with a
next-page token. Jira search can lag behind a recent issue update.

## Run the examples

In Dex Web **Connections**, add Jira as `jira` and follow the
[Atlassian authorization guide](../README.md#atlassian-setup).

Run a Dex Server, set `DEX_CONNECTOR_CONFIG_FILE` to the saved Connections
file, and point `DEX_FLOW_SERVICE_ADDRESS` to the server if needed. From
this directory run the Worker with JDK 17 or later.

```bash
./gradlew --include-build ../../../../sdkjava jiraWorker
```

Start `JavaJiraGetIssue` with `{"issueIdOrKey":"OPS-43"}` or
`JavaJiraSearchIssues` with `{"jql":"project = OPS ORDER BY created DESC","pageSize":25}`.

Both examples have Flow Definition Graph 2.0 sources.

```bash
dexcli visualize examples/io/superdurable/dexconnectors/jira/GetIssueFlow.java --language java --flow JavaJiraGetIssue --schema-version 2.0 --open=false --json --out -
dexcli visualize examples/io/superdurable/dexconnectors/jira/SearchIssuesFlow.java --language java --flow JavaJiraSearchIssues --schema-version 2.0 --open=false --json --out -
```

## Verification

The Go conformance fixtures cover request content, outputs, failure branches,
and retries. The integration test uses the examples against a running Dex
Server and a local Jira HTTP fixture.

```bash
./gradlew --include-build ../../../../sdkjava test
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 ./gradlew --include-build ../../../../sdkjava dexDevTest
```
