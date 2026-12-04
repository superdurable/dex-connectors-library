# GitHub Connector

Moved from `github.com/superdurable/dex-connectors-library/connectors/github`.

The GitHub connector is an independent Go module for signup profile evidence,
public repository change research, repository issues, and GitHub Projects. It
exposes generated
Dex Query Step factories for:

- `GetAuthenticatedProfile`: authenticated account plus primary verified email;
- `ListPublicRepositories`: recent-first, deduplicated, bounded public
  repositories owned by one login;
- `ListMergedPullRequests`: one page of pull requests merged into a repository
  within a time window;
- `ListPullRequestFiles`: one page of files changed by a pull request;
- `ListReleases`: one page of release IDs, tags, publication dates, bounded notes,
  draft/prerelease flags and a next-page number;
- `ListCommits`: one page of commits within a time window, optionally from one
  ref and path;
- `ListIssues`: one page of a repository's issues, newest created first,
  filtered by state, labels, creator, and last update.

It also exposes four issue Mutation Step factories: `CreateIssue`, which
creates one issue in a public or private repository without filing a duplicate
when a Step retries; `SetIssueState`, which closes or reopens one existing
issue; `ReplaceIssueLabels`, which replaces an issue's labels; and
`CreateIssueComment`, which comments on an issue without posting a duplicate
when a Step retries. See [Repository issues](#repository-issues).

Three GitHub Projects factories work with the projects of a user or an
organization: `AddProjectItem` adds an issue or pull request to a project,
`SetProjectItemField` sets or clears one field of a project item by field name,
and `ListProjectItems` reads one page of a project's items with their field
values. See [GitHub Projects](#github-projects).

## Authorization methods

A connection selects one of three OAuth methods in Dex Web **Connections**:

| Method | Requested scopes | Operations |
| --- | --- | --- |
| `github-oauth`, the default and recommended | `read:user user:email offline_access` | every Query; `listIssues` reads public repositories only |
| `github-oauth-repository` | `repo offline_access` | `createIssue`, `setIssueState`, `replaceIssueLabels`, `createIssueComment`, and `listIssues` in public and private repositories |
| `github-oauth-projects` | `project repo offline_access` | `addProjectItem`, `setProjectItemField`, `listProjectItems`, and the same issue operations as `github-oauth-repository` |

Each operation compares GitHub's `X-OAuth-Scopes` response header with the
exact scopes of the connection's method and selects `insufficientScope` for any
other grant. The profile, public repository, change, and release queries keep
their public-only guarantee, so they select `insufficientScope` on a
`github-oauth-repository` or `github-oauth-projects` connection; an application
that also needs them uses a second connection with the default method. The
issue writes, `createIssue`, `setIssueState`, `replaceIssueLabels`, and
`createIssueComment`, select `insufficientScope` on a `github-oauth` connection
without calling GitHub, and the GitHub Projects operations select it on every
connection that does not use `github-oauth-projects`.
Credentials saved before this release have no method and use `github-oauth`,
so existing connections keep working without reauthorization.

GitHub OAuth Apps have no issue-only scope: `repo` reads and writes code,
issues, and pull requests in every public and private repository the
authorizing account can reach. Authorize the repository method with an account
whose access is limited to the repositories the Flows file issues in. When an
organization restricts OAuth App access, an organization owner approves the app
before its private repositories are reachable; until then GitHub refuses
requests for them.

Every method requests `offline_access`.
`offline_access` opts GitHub.com into an eight-hour access token and a rotating
six-month refresh token without expanding repository access. Credentials stay in
project storage and are read before every call. Within five minutes of the
recorded expiry, the connector refreshes them and project storage atomically
persists both rotated tokens. A `bad_refresh_token` response marks the
connection as requiring reauthorization. GitHub Enterprise Server may
ignore `offline_access` and issue a non-expiring access token without refresh
material; the connector keeps using that token while no expiry is present.

The default method never requests `repo`, `public_repo`, organization, or
write scopes. Without `repo`, GitHub serves only public repository data, and
the queries select `insufficientScope` for a broader token, so they cannot
return private repository data. Repository listing never returns private
repositories, source, README, events, or issues. The change queries return
bounded pull request metadata and bodies, changed-file patches, and commit
messages, never raw GitHub responses, commit email addresses, or provider error
bodies.

GitHub documents [`read:user` and `user:email` as the profile and email OAuth
scopes](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps).
A rate-limited Query retries after the delay that GitHub's [rate-limit
guidance](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)
gives: `Retry-After` seconds when present, the `X-RateLimit-Reset` time when
`X-RateLimit-Remaining` is `0`, and otherwise one minute. Dex waits for that
delay only while it fits in the Step's remaining retry budget.

The default repository limit is 100 and the hard cap is 500. Provider pages use
at most 100 items. Results report truncation and retain only bounded profile and
repository metadata.

## Repository change queries

`listReleases` calls GitHub's [List releases API](https://docs.github.com/en/rest/releases/releases#list-releases).
It accepts `Owner`, `Repository`, `PageSize` (default 30, maximum 100), `Page`
(default 1), and `MaxBodyCharacters` (default 4000, maximum 16384). The result
contains `Releases` and `NextPage`; zero means no next page. Notes truncated by
the character bound are marked `BodyTruncated`. Overall response bytes remain
bounded by the connection's existing `maxResponseBytes`.

There is no provider-side publication-date filter. Use `PublishedAt`, not
`CreatedAt`, for publication windows, and explicitly select drafts/prereleases
as required by the application. Provider order is not guaranteed to be
publication order: an old item is not evidence that later pages can be omitted.
An application that imposes a page budget must report incomplete coverage.
Regular Git tags with no GitHub release are not included. Authentication,
scope checks, query retries and optional failure branches match the existing
repository queries; credentials never enter the returned result.

The [release page example](go/examples/repository-releases/README.md)
uses the generated `NewListReleasesStep` factory and retains a typed result.

Each change query makes one GitHub request for one page. Its happy-path branch
is `listed`. `NextPage` comes from GitHub's `Link` header `rel="next"` and is
zero when no page follows. An application reads another page with another Step
execution. Pages are one-based. `PageSize` accepts 1 through 100.

| Operation | GitHub REST API | Default page size |
| --- | --- | --- |
| `listMergedPullRequests` | [`GET /search/issues`](https://docs.github.com/en/rest/search/search#search-issues-and-pull-requests) with `repo:OWNER/REPO is:pr is:merged merged:AFTER..BEFORE` | 30 |
| `listPullRequestFiles` | [`GET /repos/{owner}/{repo}/pulls/{pull_number}/files`](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests-files) | 50 |
| `listCommits` | [`GET /repos/{owner}/{repo}/commits`](https://docs.github.com/en/rest/commits/commits#list-commits) with `since`, `until`, and optional `path` and `sha` | 30 |

`listMergedPullRequests` uses search because the pull request list endpoint
cannot filter by merge time. The window is inclusive at both ends, uses UTC,
and has second precision, as GitHub search ranges define it. Search cannot sort
by merge time, so results are ordered by pull request creation time, newest
first. Creation time never changes, which keeps page boundaries stable while
later comments update a pull request. `TotalCount` and `IncompleteResults`
come from GitHub. GitHub search serves only the first 1000 matches, so a page
that starts after them selects `defect` before GitHub is called. Narrow the
window when `TotalCount` exceeds 1000. Search results do not include the base
branch. GitHub answers a search of a missing or inaccessible repository with
`422`, which selects `providerRejected`.

`listCommits` passes `Since` and `Until` to GitHub as `since` and `until`, and
`Ref` as `sha`; an empty `Ref` reads the default branch. GitHub answers `409`
for an empty repository. That repository has no commits in any window, so the
operation selects `listed` with no commits and records `repositoryEmpty` in the
receipt metadata. A missing ref or repository selects `notFound`.

Primary and secondary rate limits retry. A rate limit is any `429`, or a `403`
with `Retry-After`, with `X-RateLimit-Remaining: 0`, or with an error message
that says a rate limit was exceeded. GitHub can send a secondary rate limit
without either header, so the connector reads the bounded error body's
`message` field for this check only and never returns it. The retry waits for
`Retry-After` seconds, for `X-RateLimit-Reset` when `X-RateLimit-Remaining` is
`0`, and otherwise for one minute, as GitHub's rate-limit guidance says.

The change queries allow unlimited Execute attempts within 65 minutes, so Dex can
wait out GitHub's hourly primary rate-limit window. The Step fails when a delay
does not fit in the remaining budget, and then the Flow fails unless
`StepOptionsOverride` sets `dex.ProceedToOnExecuteFailure`.
When a delay is longer than the Step's async local execution can wait, Dex
sends the first retry at once as it moves the Step to regular execution; later
retries wait for GitHub's delay. To fail sooner, give `StepOptionsOverride` a
complete `ExecuteRetry` policy with a shorter `TotalDuration`.

A `5xx` response or a transport failure retries with the policy's backoff.
`401` selects `authorizationRevoked`, any other `403` selects
`insufficientScope`, and `404` selects `notFound`. The connector does not
follow redirects, so a renamed or transferred repository selects
`providerRejected`; use its current owner and name. Malformed JSON, an item
without required fields, or a next link that does not advance selects
`invalidResponse`. A response over `maxResponseBytes` selects
`invalidResponse` with a response-size failure; request a smaller page.

These configuration fields bound text in Results. Each counts Unicode
characters, keeps the beginning, and sets the matching truncation flag:

| Field | Default | Bounds |
| --- | --- | --- |
| `maxPullRequestBodyCharacters` | 4000 | `MergedPullRequest.Body`, `BodyTruncated` |
| `maxPatchCharacters` | 4000 | `PullRequestFile.Patch`, `PatchTruncated` |
| `maxCommitMessageCharacters` | 4000 | `CommitSummary.Message`, `MessageTruncated` |

GitHub omits the patch for a binary or very large file, which leaves `Patch`
empty with `PatchTruncated` false.

The [repository changes example](go/examples/repository-changes/README.md) runs
all three queries in one Flow from Dex Web **Start Flow**.

## Repository issues

`listIssues` calls GitHub's [List repository issues
API](https://docs.github.com/en/rest/issues/issues#list-repository-issues)
for one page, newest created first. It accepts `Owner`, `Repository`, `State`
(`open` when empty, `closed`, or `all`), `Labels` (an issue must carry every
listed label; a name cannot contain a comma), `Creator` (a login),
`UpdatedSince`, `PageSize` (default 30, maximum 100), `Page` (default 1), and
`MaxBodyCharacters` (default 4000, maximum 16384). The result contains `Issues`
and `NextPage`, which follows the change queries' pagination rules. GitHub
lists pull requests with issues; `listIssues` leaves them out, so a page can
hold fewer than `PageSize` issues while `NextPage` is nonzero. Each `Issue`
carries `Number`, `NodeID`, `Title`, a bounded `Body` with `BodyTruncated`,
`State`, `StateReason`, `URL`, `AuthorLogin`, `Labels`, `Assignees`,
`Comments`, `CreatedAt`, `UpdatedAt`, and `ClosedAt`. The issue list reads
without the delay of GitHub's search index, so an issue created a moment ago is
listed. To check whether an issue is already tracked, narrow the list with
labels and match titles in the application, as the example does.

`createIssue` calls GitHub's [Create an issue
API](https://docs.github.com/en/rest/issues/issues#create-an-issue) on a
`github-oauth-repository` connection. It accepts `Owner`, `Repository`,
`Title` (1 to 256 characters on one line), a Markdown `Body`, up to 100
`Labels` of 1 to 50 characters, and up to 10 `Assignees` logins. GitHub applies
labels and assignees only for an account with push access and drops them
silently otherwise. The `created` result, `CreatedIssue`, carries `Number`,
`ID`, `NodeID`, `URL`, `State`, `CreatedAt`, and the `Labels` and `Assignees`
GitHub applied; every other branch echoes `Owner`, `Repository`, and `Title`.

```go
		dex.DefineStep(github.NewCreateIssueStep(github.CreateIssueStepConfig[Input]{
			StepType: createIssueStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "issue-creation", GroupLabel: "Issue creation", Explanation: "Create the issue once, reading back a retried send instead of filing a duplicate."},
			Connection:  flow.connection,
			MapToOperationInput: func(input Input) github.CreateIssueInput {
				return github.CreateIssueInput{
					Owner: input.Owner, Repository: input.Repository, Title: input.Title, Body: input.Body, Labels: input.Labels,
				}
			},
			Created: sdkgo.GoTo(completeIssueFiling{}),
		})),
```

GitHub accepts no idempotency key for issues, so the connector appends a hidden
HTML comment to the body: `<!-- dex-connector-call: ` followed by the SHA-256 of
the Call ID and ` -->`. GitHub does not render it, but it stays in the issue's
Markdown source. Every attempt of one Step execution has the same Call ID, so
every send carries the same marker. The operation uses the shared
single-dispatch fence with synchronous durability, `repeatOnUnknown: limited`,
and `maxSends: 3`:

- A `201` records the issue number in the Step heartbeat. When the Step result
  is lost, for example because the Worker stops, the next attempt reads that
  issue and selects `created` without sending again.
- A `429`, a secondary rate limit, a `503`, a `401` after a successful token
  refresh, and a request that provably never left the process mean GitHub did
  not process the send. The Step retries after GitHub's delay and sends again
  without counting the send.
- Any other `5xx`, a timeout, or a connection lost after the request was sent
  leaves the outcome unknown. The connector reads back first: it reads the
  authenticated login, then lists the newest issues that login created in the
  repository, up to 150 in five pages, and looks for the marker. A found issue
  selects `created`, with the receipt metadata `foundByReadBack` set to `true`.
- When read-back finds nothing, the Step retries. The next attempt reads back
  again before it sends, and it sends only while the possible sends of the Call
  ID stay below `maxSends`. At the cap, an unconfirmed issue selects
  `uncertain`. A read-back that fails transiently retries without sending; a
  read-back that GitHub refuses, such as for a repository the connection can no
  longer read, selects `uncertain`.
- A `2xx` with an unusable body is read back and never sent again.
- After an earlier possible send, an attempt reads back first even when a
  later `429` or `503` recorded `canResend`, because the first send may still
  have created the issue.
- A transient credential failure returns Retry without sending; a revoked,
  missing, or unselected connection selects `defect` before any send and
  `uncertain` after an earlier possible send. `createIssueComment` does the
  same.

Set `CreateIssueStepConfig.MaxSends` to change one Step's cap; `1` never sends
again after a possible send. An unwired `uncertain` branch fails the Flow and
keeps the outcome visible; wire it only to a Step that reconciles, for example
with `listIssues` and `Creator`. Read-back finds only an issue that the
connection's account created and that still holds the marker, and it covers the
newest 150 such issues in the repository, so removing the marker or creating
more issues than that during one Step's retries can lead to a second send within
the cap.

A `401` without a refreshed token selects `authorizationRevoked`. Any other
`403`, such as for an archived repository, missing issue access, or an
organization's OAuth App restriction, selects `insufficientScope`, and `404`
selects `notFound`. `400`, `411`, `413`, `414`, `415`, and `422`, such as for
invalid input like an unknown assignee, select `providerRejected`. Each of
these definite refusals of the first send records `canResend`; after an earlier
possible send it selects `uncertain`, because the refusal cannot prove no issue
exists. Any other status, such as `410` for a repository with issues disabled,
`408`, `409`, or a redirect, leaves the outcome unknown and is read back and
resent below the cap. So does a refusal status whose body is oversized or
breaks mid-read, because the status alone cannot prove the refusal. A `2xx`
whose body breaks or stalls is accepted and is read back, never resent. A dispatch checkpoint that cannot be read returns Retry
without sending. Failures name the status, never the provider body. Both
issue operations allow unlimited Execute attempts within 65 minutes, like the
change queries.

`setIssueState` calls GitHub's [Update an issue
API](https://docs.github.com/en/rest/issues/issues#update-an-issue) with one
`PATCH` that sets only `state` and `state_reason`, on a
`github-oauth-repository` connection. It accepts `Owner`, `Repository`, a
positive `IssueNumber`, `State` (`open` or `closed`), and an optional
`StateReason`: `completed` or `not_planned` with `closed`, or `reopened` with
`open`. Any other combination selects `defect` before GitHub is called. An
empty reason lets GitHub choose `completed` for a close and `reopened` for a
reopen; setting the state an issue already has with another reason changes
only the reason. The `updated` result, `UpdatedIssueState`, carries `Number`,
`URL`, `State`, `StateReason`, and `UpdatedAt`; every other branch echoes only
the requested `Number`.

```go
		dex.DefineStep(github.NewSetIssueStateStep(github.SetIssueStateStepConfig[CloseIssueRequest]{
			StepType: closeIssueStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "issue-closing", GroupLabel: "Issue closing", Explanation: "Close the created issue with the requested reason; a repeat sets the same state again."},
			Connection:  flow.connection,
			MapToOperationInput: func(request CloseIssueRequest) github.SetIssueStateInput {
				return github.SetIssueStateInput{
					Owner: request.Owner, Repository: request.Repository, IssueNumber: request.IssueNumber,
					State: github.IssueStateClosed, StateReason: request.StateReason,
				}
			},
			Updated: sdkgo.GoTo(recordClosedIssue{}),
		})),
```

Setting an absolute state is safe to repeat, so the operation declares
`repeatOnUnknown: safe` with asynchronous durability and needs no dispatch
fence. A `429`, a secondary rate limit, a `5xx`, a timeout, and a transport
failure retry the Step, which sends the same update again. A `401` refreshes
the token once and sends again; without a new token it selects
`authorizationRevoked`. Any other `403` selects `insufficientScope`, `404`
selects `notFound`, and `400`, `422`, and the other definite refusals select
`providerRejected`; `410` for a deleted issue and any other status that does
not prove a refusal retry the Step. A `2xx` whose issue is not the requested number in
the requested state, such as a transferred issue whose redirect was read
instead of updated, an oversized answer, and a transient credential failure
also retry the Step, because sending the same state again is safe; the
declared `invalidResponse` branch is no longer selected.

`replaceIssueLabels` calls GitHub's [Set labels for an issue
API](https://docs.github.com/en/rest/issues/labels#set-labels-for-an-issue)
with one `PUT` of the complete label set, on a `github-oauth-repository`
connection. It accepts `Owner`, `Repository`, a positive `IssueNumber`, and up
to 100 `Labels` of 1 to 50 characters; an empty list removes every label, and
GitHub creates a named label the repository lacks. The `replaced` result,
`ReplacedIssueLabels`, carries `Number`, the `Labels` GitHub reports, and the
issue's web `URL`, derived from the configured base URL for GitHub.com or a
GitHub Enterprise Server `/api/v3` URL and empty for any other base URL. Every
other branch echoes only `Number`. Replacing the full set is safe to repeat, so
the operation declares `repeatOnUnknown: safe` and classifies answers like
`setIssueState`; a `2xx` without a label list retries the Step.

`createIssueComment` calls GitHub's [Create an issue comment
API](https://docs.github.com/en/rest/issues/comments#create-an-issue-comment)
on a `github-oauth-repository` connection. It accepts `Owner`, `Repository`, a
positive `IssueNumber`, and a nonblank Markdown `Body`. The `created` result,
`CreatedIssueComment`, carries `CommentID`, `URL`, and `CreatedAt`; every
branch echoes `IssueNumber`.

```go
		dex.DefineStep(github.NewCreateIssueCommentStep(github.CreateIssueCommentStepConfig[github.CreateIssueCommentInput]{
			StepType: commentOnIssueStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "issue-follow-up", GroupLabel: "Issue follow-up", Explanation: "Comment on the created issue once, reading back a retried send instead of posting a duplicate."},
			Connection:  flow.connection,
			MapToOperationInput: func(input github.CreateIssueCommentInput) github.CreateIssueCommentInput {
				return input
			},
			Created: sdkgo.GoTo(recordIssueComment{}),
		})),
```

A comment has no idempotency key either, so the operation follows
`createIssue`: the body carries the same hidden Call ID marker, and the shared
single-dispatch fence runs with synchronous durability,
`repeatOnUnknown: limited`, and `maxSends: 3`. A `201` records the comment ID,
which the next attempt reads after a lost Step result. A `429`, a secondary rate
limit, a `503`, a `401` after a token refresh, and a request that provably never
left retry without counting a send. Any other unknown outcome reads back first:
GitHub lists an issue's comments oldest first, so the connector reads the first
page of 100 and then the newest pages from the `last` link, five pages in all,
and matches a comment by the connection's account that holds the marker. A miss
retries and sends again only below the cap; at the cap the Step selects
`uncertain`. Set `CreateIssueCommentStepConfig.MaxSends` to change one Step's
cap. A `403`, such as for a locked issue, selects `insufficientScope`, `404`
selects `notFound`, and `422` and the other definite refusals select
`providerRejected`, after recording `canResend` for a first send; after an
earlier possible send they select `uncertain`. A `410`, any other status that
does not prove a refusal, and a refusal whose body is oversized or breaks
mid-read are read back and resent below the cap.

The [issue filing example](go/examples/issue-filing/README.md) checks up to
three pages of open issues with the requested labels for a matching title, then
creates the issue, and, when the input asks, comments on it, replaces its
labels, and closes it.

The issue operations ran on a real Dex stack against a local stand-in for
GitHub, not against GitHub. Unverified live behavior: authorization with the
`github-oauth-repository` method, including the refresh response's reported
`repo` scope and an organization's OAuth App approval; the `X-OAuth-Scopes`
value GitHub sends for a `repo` grant; whether GitHub can store an issue before
answering `5xx`; how soon a new issue appears in the issue list; and the
`403`, `410`, and `422` answers for archived repositories, disabled issues, and
invalid assignees; the `setIssueState`, `replaceIssueLabels`, and
`createIssueComment` answers for a deleted, transferred, or locked issue; and
how GitHub pages a long comment thread.

## GitHub Projects

The three GitHub Projects operations call GitHub's [GraphQL
API](https://docs.github.com/en/graphql/reference/objects#projectv2) at
`/graphql` below the configured base URL, or at `/api/graphql` for a GitHub
Enterprise Server `/api/v3` base URL, on a `github-oauth-projects` connection;
every other method selects `insufficientScope` before any request. Each one
names a project by `Owner`, the login of the user or organization that owns it,
and `ProjectNumber`, the number at the end of the project's URL, such as
`https://github.com/orgs/octo-org/projects/7`. GitHub reports the grant in
`X-OAuth-Scopes`; a grant other than exactly `project` and `repo` selects
`insufficientScope` before anything is written.

`addProjectItem` adds an issue or pull request to the project. It accepts
exactly one of `ContentURL`, the issue's or pull request's web URL, and
`ContentNodeID`, its GraphQL node ID such as `CreatedIssue.NodeID`. One query
reads the project's ID and the content's node ID; one
[`addProjectV2ItemById`](https://docs.github.com/en/graphql/reference/mutations#addprojectv2itembyid)
mutation adds it. The `added` result, `AddedProjectItem`, carries `ProjectID`,
`ItemID`, and `ContentNodeID`. GitHub returns the existing item when the content
is already on the project, so the operation declares `repeatOnUnknown: safe`:
an unknown outcome reads and sends again and gets the same item.

```go
		dex.DefineStep(github.NewAddProjectItemStep(github.AddProjectItemStepConfig[Input]{
			StepType: addProjectItemStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "item-addition", GroupLabel: "Item addition", Explanation: "Add the issue or pull request to the project; a repeat returns the existing item."},
			Connection:  flow.connection,
			MapToOperationInput: func(input Input) github.AddProjectItemInput {
				return github.AddProjectItemInput{Owner: input.Owner, ProjectNumber: input.ProjectNumber, ContentURL: input.ContentURL}
			},
			Added: sdkgo.GoTo(recordAddedItem{}),
		})),
```

`setProjectItemField` sets or clears one field of a project item. It accepts
`Owner`, `ProjectNumber`, `ItemID`, `FieldName`, and exactly one of `Text` (at
most 1024 characters; empty removes the value), `Number` (finite), `Date`
(`YYYY-MM-DD`), `SingleSelectOptionName`, and `Clear`. One query reads the
project's fields and the item's project; the field and any option are matched
by exact name after surrounding whitespace is trimmed. Then one
[`updateProjectV2ItemFieldValue`](https://docs.github.com/en/graphql/reference/mutations#updateprojectv2itemfieldvalue)
or [`clearProjectV2ItemFieldValue`](https://docs.github.com/en/graphql/reference/mutations#clearprojectv2itemfieldvalue)
mutation writes the value. Before any write, a name the project lacks selects
`fieldNotFound`, an option the single select field lacks selects
`optionNotFound`, and a value the field's type does not take, such as text for
a number field or any value for an iteration, Title, labels, or assignees
field, selects `fieldTypeMismatch`; `Clear` takes a text, number, date, single
select, or iteration field. An item that belongs to another project selects
`notFound`. The `updated` result, `UpdatedProjectItemField`, carries
`ProjectID`, `ItemID`, `FieldID`, `FieldName`, `FieldKind`, the
`SingleSelectOptionID` it set, and `Cleared`; every other branch echoes only
`ItemID` and `FieldName`. Setting an absolute value is safe to repeat, so the
operation declares `repeatOnUnknown: safe`.

```go
		dex.DefineStep(github.NewSetProjectItemFieldStep(github.SetProjectItemFieldStepConfig[github.SetProjectItemFieldInput]{
			StepType: setItemFieldStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "field-updates", GroupLabel: "Field updates", Explanation: "Set one field of the added item by field name; a repeat sends the same value again."},
			Connection:  flow.connection,
			MapToOperationInput: func(input github.SetProjectItemFieldInput) github.SetProjectItemFieldInput {
				return input
			},
			Updated: sdkgo.GoTo(recordFieldUpdate{}),
		})),
```

`listProjectItems` reads one page of the project's items in project order,
archived items included. It accepts `Owner`, `ProjectNumber`, `PageSize`
(default 30, maximum 100), and `Cursor`, the `NextCursor` of the previous page.
The `listed` result, `ProjectItemPage`, carries `ProjectID`, `Items`, and
`NextCursor`, empty on the last page. Each `ProjectItem` carries `ItemID`,
`ContentType` (`issue`, `pullRequest`, `draftIssue`, or `redacted` for content
the connection cannot read), `IsArchived`, `UpdatedAt`, the content's
`ContentNodeID`, `Number`, `URL`, `Title`, `State` (`open`, `closed`, or
`merged`), and `Repository` (`owner/name`), and `FieldValues`: one
`ProjectItemFieldValue` per field with a value, carrying `FieldID`,
`FieldName`, `Kind` (`text`, `number`, `date`, `singleSelect`, or `iteration`)
and the value fields of that kind. The Title field reads as text; labels,
assignees, milestone, and other kinds are left out. An item with more than 50
values sets `FieldValuesTruncated`. Reading every page and comparing the
values with the ones an application set shows fields that were edited by hand.

```go
		dex.DefineStep(github.NewListProjectItemsStep(github.ListProjectItemsStepConfig[ProjectItemPageRequest]{
			StepType: listProjectItemsStepType, ConnectionName: ConnectionName,
			Annotations: sdkgo.StepAnnotations{GroupID: "item-read-back", GroupLabel: "Item read-back", Explanation: "List one page of project items to read the added item's field values."},
			Connection:  flow.connection,
			MapToOperationInput: func(request ProjectItemPageRequest) github.ListProjectItemsInput {
				return github.ListProjectItemsInput{
					Owner: request.Owner, ProjectNumber: request.ProjectNumber, PageSize: ProjectItemPageSize, Cursor: request.Cursor,
				}
			},
			Listed: sdkgo.GoTo(recordProjectItems{}),
		})),
```

GitHub answers most GraphQL refusals with HTTP `200` and an `errors` list; the
connector classifies them by their `type` and never returns the message. A
missing owner, project, issue, or item, or a `NOT_FOUND` error, selects
`notFound`; `INSUFFICIENT_SCOPES` and `FORBIDDEN` select `insufficientScope`;
`VALIDATION`, `UNPROCESSABLE`, and a query validation error select
`providerRejected`. `RATE_LIMITED` retries after `X-RateLimit-Reset`, and an
error without a documented type, such as an internal timeout, retries. HTTP
statuses follow the issue writes: a `401` without a refreshed token selects
`authorizationRevoked`, `403` `insufficientScope`, `404` `notFound`, the other
definite refusals `providerRejected`, and rate limits, `5xx`, other statuses,
and transport failures retry. A Mutation answer without the expected item, an
unparseable answer, and an oversized one retry the Step, because both
Mutations are safe to send again; `listProjectItems` selects
`invalidResponse` for them, including a next cursor that does not advance.
Every operation allows unlimited Execute attempts within 65 minutes, like the
change queries.

The [project items example](go/examples/project-items/README.md) adds an issue
to a project, sets the requested fields by name, and reads the item back with
every field value.

The GitHub Projects operations ran against a user-owned project on GitHub.com
through the connector client with a test token whose broader grant was narrowed
to `project, repo` for the exact-scope check, covering addition by URL and by
node ID, a repeated addition that returned the same item, a missing project,
text, number, date, and single select updates, a clear, an unknown option, an
unknown field, a mismatched kind, and two pages of items. Unverified live
behavior: authorization with the `github-oauth-projects` method, including the
refresh response's reported scopes; organization-owned projects and an
organization's OAuth App approval; GitHub's `INSUFFICIENT_SCOPES` and
`RATE_LIMITED` answers; and how GitHub pages a project with many items.

## Test with githubmock

`githubmock` is the generated mock package for application tests.
`githubmock.New(t, connectionName)` returns a scripted connection that the
operation Step factories accept, so a Flow runs on a real Worker without
GitHub or a token. Every query answers unscripted calls with its manifest
default. The four paginated listings, `listMergedPullRequests`,
`listPullRequestFiles`, `listReleases`, and `listCommits`, serve three pages
that follow `page` and `nextPage`, with an item repeated across a page
boundary and, where GitHub documents no order, items out of order and items
an application usually filters out, such as drafts, prereleases, and forks.
A test that reads only the first page, or stops one page early, sees a
`nextPage`. The repository-changes example's
[mock test](go/examples/repository-changes/flow/workflow_mock_integration_test.go)
scripts one Flow's search with a scaffolded failure mock:

```go
	mock.ListMergedPullRequests().ForFlow(rejectedFlowID).Respond(githubmock.ListMergedPullRequestsProviderRejectedFailure())
```

Each operation has a mock for every branch, such as
`GetAuthenticatedProfileInsufficientScopeFailure` and
`ListCommitsEmptyRepository`, and a `rateLimited` retry; `<Operation><Branch>`
and `<Operation>Retry` build any other outcome. `listIssues` serves three pages
of open and closed issues, and the issue-filing example's
[mock test](go/examples/issue-filing/flow/workflow_mock_integration_test.go)
scripts an unknown create outcome:

```go
	mock.CreateIssue().ForFlow(uncertainFlowID).Respond(githubmock.CreateIssueCreateOutcomeUnknown())
```

`listProjectItems` serves three pages in project order with an issue, a merged
pull request, a draft, an archived item, and an item repeated across a page
boundary, and the project-items example's
[mock test](go/examples/project-items/flow/workflow_mock_integration_test.go)
scripts an unknown field:

```go
	mock.SetProjectItemField().ForFlow(unknownFieldFlowID).Respond(githubmock.SetProjectItemFieldFieldNotFoundFailure())
```
 Scripting is described in
[`sdkgo/connectormock`](../../sdkgo/README.md#connector-mocks).

## Install and verify

Install the published module:

```bash
go get github.com/superdurable/dex-connectors-library/connectors/github/go@v0.26.0
```

Verify it independently:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

An opt-in live check uses a dedicated test account token and never prints it:

```bash
GITHUB_CONNECTOR_TEST_TOKEN=... GOWORK=off go test -tags=live -run TestLive ./...
```

The dedicated token must grant exactly the documented signup scopes. The live
test reads at most five public repositories, and at most five merged pull
requests, changed files, and commits from the last 30 days of
`superdurable/dex`. It never logs the token. The live test does not cover
`listIssues`, `createIssue`, `setIssueState`, `replaceIssueLabels`,
`createIssueComment`, the GitHub Projects operations, or the
`github-oauth-repository` and `github-oauth-projects` methods.

Applications own the OAuth start/callback, state, PKCE verifier, token exchange,
one-use token deletion, Result Attributes, and branch behavior. Provider calls
occur only inside Dex Step `Execute` through the generated factories.

The generated factories preserve actionable authorization and not-found
branches. Other conclusive GitHub API refusals use `providerRejected`, while
malformed or oversized responses use `invalidResponse`. Invalid local input or
connection configuration uses the standard `defect` branch.

During startup, load the project configuration that Dex Web or Superverse
Studio writes and open the connection by name, as
[`examples/repository-changes/main.go`](go/examples/repository-changes/main.go)
does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := github.NewProjectConnection(project, repositorychanges.ConnectionName)
if err != nil {
	return err
}
```

`LoadFromEnvironment` reads the `DEX_PROJECT_*` environment described in
[project configuration](../../sdkgo/projectconfig/README.md). Use the same
static connection name as `ConnectionName` in each generated GitHub Step
config. The latest credential state is read before every provider call, so
refresh and reauthorization do not require restarting the application.

## TypeScript package

The TypeScript package `@superdurable/connector-github` implements every Go operation at package version `v0.3.0`, including `listIssues`, every issue write, and the GitHub Projects operations with all three authorization methods, on `@superdurable/connectors-sdk` `0.11.0`. `newCreateIssueStep` uses the same hidden Call ID marker, single-dispatch fence, `limited` tier with at most 3 sends, saved issue number, and read-back over the newest 150 issues the account created as Go, and accepts a per-Step `maxSends`. `newSetIssueStateStep` and `newReplaceIssueLabelsStep` send the same absolute `PATCH` and `PUT` as Go and repeat them after an unknown outcome, and `newCreateIssueCommentStep` uses the same marker, fence, saved comment ID, and comment-page read-back as Go. Its generated operation-specific Step factories preserve Go branch identities, and its generated OAuth declaration drives token refresh and credential decoding. The runnable [repository releases Flow](typescript/examples/repository-releases/README.md) uses the static `github-repository-releases` connection and verifies a successful page and an unwired scope rejection through a real Dex Worker. The [issue filing Flow](typescript/examples/issue-filing/README.md) checks open issues for a matching title, creates the issue, and comments on, relabels, and closes it when the input asks; its real-Dex tests cover a retried create that reads back instead of filing a duplicate a retried close that sends the same state again, and a retried comment that reads back instead of posting a duplicate. `newAddProjectItemStep`, `newSetProjectItemFieldStep`, and `newListProjectItemsStep` send the same GraphQL documents as Go and classify answers the same way; the [project items Flow](typescript/examples/project-items/README.md) adds an issue, sets fields by name, and reads the item back, and its real-Dex tests cover a repeated addition, a field update retried after a `502`, an unknown field, and a connection with another method. The Go-recorded [provider conformance scenarios](../../conformance/connectors/github/scenarios.json) cover every operation branch, rate limits, availability retries, transport failures, read-back, and uncertainty. Live GitHub authorization and provider calls remain unverified.

## Python package

The [Python package](python/README.md) at `v0.3.0` implements all seven
GitHub Queries and all four issue Mutations; the issue operations also run on
`github-oauth-projects` connections. The GitHub Projects operations are Go and
TypeScript only in this release. The [issue filing Flow](python/examples/issue_filing/README.md)
creates an issue and posts a comment. Its Steps recover earlier writes by saved ID or by a
hidden marker on an issue or comment from the authenticated account. The
[issue page example](python/examples/repository_issues/README.md) runs with
either OAuth method. The [issue update examples](python/examples/issue_updates/README.md)
require repository authorization and resend the same absolute update after an
unknown outcome. The [profile example](python/examples/profile/README.md)
uses the public read-only connection.

## Rust package

The [Rust package](rust/README.md) implements all seven GitHub Queries and all
four issue Mutations; the GitHub Projects operations are Go and TypeScript only.
Each Query has a runnable Flow that verifies retry behavior through a real Dex
Worker and recorded GitHub responses. The issue Flow supports the public and
repository OAuth methods.

The Rust `setIssueState` and `replaceIssueLabels` Mutations send one absolute
update and retry with the same request when GitHub's response leaves the
outcome unknown. Both require the `github-oauth-repository` or
`github-oauth-projects` method.

The Rust `createIssue` and `createIssueComment` Mutations use a Dex dispatch
checkpoint and a stable Call ID marker in the Markdown body. When a send may
have reached GitHub, they look up the saved number or ID, or look for the
marker's author and body before resending. The runnable creation Flows verify
recovery through a real Dex Worker with recorded GitHub responses.

## Java package

The [Java package](java/README.md) implements all seven GitHub Queries and all
four issue Mutations; the GitHub Projects operations are Go and TypeScript only.
The issue listing Flow supports the public and repository OAuth methods. The
runnable Flows test retry behavior through a real Dex Worker using recorded
GitHub responses.

The Java `setIssueState` and `replaceIssueLabels` Mutations send absolute
updates and retry with the same request when the response leaves the outcome
unknown. Both use the repository or projects OAuth method.

The Java `createIssue` and `createIssueComment` Mutations read back a possible
earlier send by saved resource identity or by the stable Call ID marker in the
Markdown body. Their Flows verify recovery without another POST after a lost
provider answer and a failed initial lookup.
