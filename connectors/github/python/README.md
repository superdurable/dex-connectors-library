# GitHub Python connector

Version `v0.3.0` provides all seven Queries and four Mutations. Read the authenticated
profile, public repositories, merged pull requests, pull request files, releases,
commits or issues. Use `createIssue` and `createIssueComment` to file and
comment on issues. Use `setIssueState` to close or reopen an issue and
`replaceIssueLabels` to replace or clear all its labels.

The generated project connection resolves credentials at call time with the
manifest's OAuth refresh driver. Profile, repository, change and release reads
require exactly `read:user` and `user:email`. The issue page Query checks the
grant against the selected authorization method. A repository connection
requires exactly `repo`. All four issue writes require the repository method and
select `insufficientScope` before sending a write on a public connection.

The issue page Query selects `defect` when credential resolution fails, as in
Go. The other operations retry a transient credential failure. A missing,
revoked or unusable credential selects `defect`.

The two creation Steps use single-dispatch checkpoints from `dex-connectors-sdk`
`0.14.0`. They search for the authenticated account's Call ID marker before
resending after an unknown outcome. Each Step accepts `max_sends_override`
from 1 to 10 and defaults to 3. A prior possible send and an unavailable
authorization can select `uncertain`, allowing the caller to reconcile.
A confirmed resource ID supports direct recovery after a lost Step result.

The manifest declares two authorization methods, so the generated `Credentials`
dataclass begins with `auth_method_id`, which defaults to `github-oauth`, and
its other fields are optional. Construct it with keyword arguments, such as
`Credentials(oauth_client_id=..., oauth_client_secret=..., access_token=...,
refresh_token=...)`. A credential stored without a method decodes as
`github-oauth`.

Injected connections keep the original six positional Queries and reference argument.
Pass additional issue operations to `new_connection_with_operations` by keyword.
A client or project connection binds every supported operation.

## Runnable examples

- The [profile Flow](examples/profile/README.md) stores the connected account's verified profile.
- The [repository issue page Flow](examples/repository_issues/README.md) preserves pagination and bounds each Markdown body.
- The [issue filing Flow](examples/issue_filing/README.md) opens an issue and adds a comment to its confirmed number.
- The [issue update Flows](examples/issue_updates/README.md) set an issue's state and replace its labels.

Run `uv sync --locked` and `uv run pytest -q tests` from this directory.
With `DEX_FLOW_SERVICE_ADDRESS` set to a running Dex service, run
`uv run pytest -q examples` to exercise the Workers with fixture responses.
Provider replay checks the published Python operation contracts against the
[Go recordings](../../../conformance/connectors/github/).
