# Asana Connector

TypeScript: install `@superdurable/connector-asana@0.2.2`. Its [package README](typescript/README.md) and [runnable approved-request example](typescript/examples/approved-request-task/README.md) cover all five operations, and its [task-changed example](typescript/examples/task-changed/README.md) covers the `taskChanged` Trigger. Go and TypeScript share recorded provider conformance scenarios; the TypeScript example was exercised with a real Dex Worker and a local Asana stand-in. Live Asana behavior remains unverified for the TypeScript port.

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/asana/go@v0.24.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/asana`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Asana; no live Asana account was used. See
> [verification status](../../docs/verification-status.md) for what is and
> is not verified.

This module lists, reads, creates, and updates Asana tasks and comments on them
through the Asana REST API, `https://app.asana.com/api/1.0`:

| Operation | Kind | Asana endpoint | Durability | Happy branch | Other branches | Languages |
| --- | --- | --- | --- | --- | --- | --- |
| `listTasks` | Query | `GET /tasks?project=` or `?section=` | async | `listed` | `notFound`, `providerRejected`, `invalidResponse`, `defect` | Go, Python, TypeScript, Java, Rust |
| `getTask` | Query | `GET /tasks/{task_gid}` | async | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` | Go, Python, TypeScript, Java, Rust |
| `createTask` | Mutation | `POST /tasks`, recovery `GET /tasks/{task_gid}` | sync | `created` | `providerRejected`, `uncertain`, `defect` | Go, Python, TypeScript, Java, Rust |
| `updateTask` | Mutation | `POST /sections/{section_gid}/addTask`, then `PUT /tasks/{task_gid}` | async | `updated` | `notFound`, `providerRejected`, `invalidResponse`, `defect` | Go, Python, TypeScript, Java, Rust |
| `addComment` | Mutation | `POST /tasks/{task_gid}/stories`, recovery `GET /stories/{story_gid}` | sync | `added` | `notFound`, `providerRejected`, `uncertain`, `defect` | Go, Python, TypeScript, Java, Rust |

Asana's only task status is `completed`; section membership carries the
workflow state, so moving a task between sections is its status change.
`updateTask` therefore treats a section move as a first-class change, and every
`Task` carries its project and section memberships.

IDs are Asana gids, decimal strings such as `1204567890123456`, the long numbers
in an Asana web address. Results, receipts, failures, and logs never contain the
token or Asana's error message text: a rejection names only the HTTP status,
such as `Asana rejected the task with HTTP 400`, because Asana's messages are
free text that can repeat task content. Related users carry a gid and a display
name, never an email address.

It also exposes one Trigger:

| Trigger | Source | Languages |
| --- | --- | --- |
| `taskChanged` | `GET /events?resource=<project gid>&sync=` | Go, Python, TypeScript, Java, Rust |

- `taskChanged` delivers each task, subtasks included, added to, changed in,
  removed from, deleted from, or restored to one project, read through the
  Asana Events API. See [taskChanged Trigger](#taskchanged-trigger). The
  Python and TypeScript packages implement it from 0.2.0. The [Java](java/README.md#watch-task-changes) and [Rust](rust/README.md#watch-task-changes) examples run it with a durable project cursor and inbox.

## Authentication

A connection holds one Asana personal access token, sent as
`Authorization: Bearer <token>`:

1. Sign in to Asana as the user the Flows should act as. Tasks, assignments,
   and comments are created as that user in every workspace the user belongs
   to; a dedicated Asana user narrows what a leaked token can reach.
2. Open the developer console at <https://app.asana.com/0/my-apps>, find
   **Personal access tokens**, choose **Create new token**, name it, and accept
   the API terms.
3. Paste the token, shown once, into the connection's secret field. Asana
   documents the format as opaque, so the connector checks only that it is a
   safe header value. The token does not expire; delete it in the same console
   to revoke it, then paste a replacement.

The credential is reread before every call, so a replacement token takes effect
without a restart. A 401 is never resent, because a personal access token
cannot be refreshed.

### Asana OAuth is not in this release

Asana OAuth was verified against Asana's documentation and live OAuth metadata,
then deferred, because neither half of a two-method connection completes in
Dex Web `cli-v1.1.0`:

- Asana's token response (`POST https://app.asana.com/-/oauth_token`,
  form-encoded, `client_secret_post` or `client_secret_basic`, `token_type`
  `bearer`, `expires_in` 3600) carries no `scope` string. Dex Web checks granted
  scopes only in that string and rejects the callback with
  `CONNECTOR_OAUTH_SCOPE_INSUFFICIENT`, and a manifest cannot declare zero
  scopes. Asana reports scopes only through its token introspection endpoint.
- Asana requires an `https` redirect URL for web apps, so a local
  `http://127.0.0.1` Redirect URI is likely refused.
- Dex Web `cli-v1.1.0`'s Connections form adds `credentials.auth_method` when it
  saves an API-key method of a multi-method manifest, and the server rejects
  that field, so the personal access token could not be saved either.
  superdurable/dex#570 fixes this after `cli-v1.1.0`.

Once Dex Web can verify scopes without a `scope` string, OAuth can be added as a
second method with `sdkgo/oauthtoken`: refresh-token grant, form body,
`ClientSecretPost`, the prior refresh token kept when Asana omits one, and
`invalid_grant` treated as reauthorization.

## Project configuration

Name the factory connection and open the same name from the project
configuration at application startup, as
[`examples/approved-request-task/main.go`](go/examples/approved-request-task/main.go)
does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := asana.NewProjectConnection(project, approvedrequesttask.ConnectionName)
```

Dex Web or Superverse Studio writes that configuration, and the application
reads it through the `DEX_PROJECT_*` environment described in
[project configuration loading](../../sdkgo/projectconfig/README.md#application-loading).
The stored credential holds exactly `access_token`; the connector resolves it
for every call. `endpoint` and `maxResponseBytes` are startup configuration.

## Operations

Every operation bounds its requests by 25 seconds in total and each request by
20 seconds, below the 30-second Execute timeout. The Step context's deadline
also cuts every request off at least one second before the attempt deadline;
a write is not dispatched when that margin has passed. Redirects are never followed.
A response that contains the token is never returned. 408, 429 (after
`Retry-After`, in seconds), 5xx, and transport failures retry reads and
`updateTask`; 404 selects `notFound` where the operation declares it; 400, 402
(a feature above the workspace's plan), 403, and other 4xx select
`providerRejected`. Asana documents no request ID header, so receipts carry the
Call ID and object gid only.

### listTasks

Set exactly one of `ProjectID` and `SectionID`. `IsIncompleteOnly` sends
`completed_since=now`; `CompletedSince` lists incomplete tasks plus tasks
completed since that time; `ModifiedSince` lists only tasks Asana counts as
changed since then, such as assigned, renamed, completed, commented, or added
to a project. `PageSize` is 1 to 100, and zero requests 50. Continue with the
returned `NextOffset`; Asana expires offsets after some time and does not
document the status it then returns, so an expired one selects
`providerRejected` for a 4xx and retries for a 5xx. A listed task carries its memberships but no
notes or custom field values; read them with `getTask`.

Asana's workspace task search (`GET /workspaces/{gid}/tasks/search`) is not
offered: Asana answers it with 402 for non-premium workspaces, indexes changes
10 to 60 seconds late, and has no stable paging. Project and section listing has
none of those limits.

### getTask

`GetTaskInput.TaskID` is a gid. The `Task` adds the workspace, plain-text notes
of at most 65536 characters (`IsNotesTruncated`), and up to 50 custom field
values: Asana's `DisplayValue` for every type, plus the typed value of text,
number, enum, and multi-enum fields.

### createTask

`CreateTaskInput` names exactly one of `ProjectID` and `WorkspaceID`. With a
`SectionID` the task is created in that section of the project through
Asana's create-only `memberships`; otherwise in the project's default section.
`AssigneeID` is `me`, a user gid, or a workspace member's email address.
`DueOn` is `YYYY-MM-DD`. `CustomFields` sets up to 20 values by custom field
gid: `Text`, `Number`, `EnumOptionID` (the option's gid, not its name), or
`MultiEnumOptionIDs`; date and people fields are not supported.

Asana documents no provider-enforced idempotency key for these POSTs, so
`createTask` and `addComment` are `limited` Mutations with the default send cap
of 3 possibly effective POSTs per Call ID. The connector retries 429 and 503,
retries transport failures with positive evidence that the request never
obtained a connection, and resends an unknown outcome while another POST stays
within the cap:

| Outcome | Result |
| --- | --- |
| 201 with a task gid | `created`, and the gid is checkpointed for read-back |
| 400, 401, 403, 404, 411, 413, 414, 415, or 422 on the first POST | Checkpoint `canResend`, then `providerRejected` |
| One of those refusals after an earlier possible POST | `uncertain` |
| 429 or 503 | Retry, after `Retry-After` when supplied |
| DNS, connect, or TLS failure before any connection opened | Retry |
| Timeout, dropped connection, 3xx, 402, 408, 409, another 4xx, another 5xx, or an error status whose body is unreadable or oversized, after dispatch | Retry and resend below the send cap; `uncertain` at the cap |
| 2xx whose body still names a valid gid but is otherwise unusable, such as a mistyped field | Checkpoint the gid and retry; the next attempt reads it back and never resends |
| 2xx whose body is oversized, unreadable, cut off by the write window, has no valid gid, or reflects the token | `uncertain`; Asana accepted the POST, so it is never sent again |

Credentials that cannot be read for a moment, such as during a store or broker
outage, retry. Missing, invalid, or deauthorized credentials select `defect`
before any POST. After an earlier possible or accepted POST, the attempt never
records that nothing was sent: a temporary failure retries, so the next attempt
still counts the earlier POST, and a missing, invalid, or deauthorized
credential selects `uncertain`.

On `providerRejected` and `uncertain`, the Value echoes the requested name,
project, section, and workspace without a task gid. Asana's `external.gid`
lookup was not used as a duplicate guard: it needs OAuth, and Asana does not
document that it is unique. When a valid task gid was returned and checkpointed
before a lost Step result, the next attempt reads [that task by gid](https://developers.asana.com/reference/gettask)
and reports `created` only when its gid matches. Without a saved gid, listing
tasks by name or notes cannot reliably distinguish this call from another create.

### updateTask

Every change is an absolute value: `IsCompleted` true or false, `AssigneeID`
(a pointer to `""` unassigns), `DueOn` (a pointer to `""` clears),
`CustomFields`, and `SectionID`. The operation moves the task to `SectionID`
first, which removes it from the project's other sections and places it at the
top of the section, then sends the field changes with `PUT /tasks/{task_gid}`,
whose response is the `Task` read back. A move without field changes reads the
task back with `GET`. `IsMovedToSection` reports a confirmed move, also when a
later field change was rejected. Asana does not document what `addTask` does
for a section of a project the task is not in.

Because a repeated move or `PUT` leaves the same task, every ambiguous outcome,
including a timeout after dispatch, a 5xx, a 3xx, a 409 or another status outside
400, 401, 403, 404, 411, 413, 414, 415, and 422, or an oversized, unreadable,
or invalid response, retries instead of selecting `uncertain`, so the declared
`invalidResponse` branch is no longer selected. A retry can move the task back to the top of the
section if someone reordered it in between.

### addComment

`AddCommentInput.Text` is plain text of at most 65536 characters, sent as
`text`, never `html_text`, so it is never read as markup. The comment is
authored by the token's user. The branch table matches `createTask`, except that
a 404 selects `notFound`. With a checkpointed story gid, a later attempt
[reads the story by gid](https://developers.asana.com/reference/getstory)
and reports `added` only when its gid matches. Without a saved gid, reading
stories by text cannot reliably distinguish this call from another identical
comment or an edited comment.

## Avoiding duplicate tasks and comments

`createTask` and `addComment` use sync Execute durability although a request is
usually fast. A real Dex run against a fake Asana with a delayed create or
comment recorded one request;
`TestSlowCreateIsSentOnceUnderSyncDurabilityWithRealDex` and
`TestSlowCommentIsSentOnceUnderSyncDurabilityWithRealDex` guard this. Do not
override these Steps to async.

`updateTask` keeps the async default. After Worker loss during an applied
`PUT`, the replacement Worker sends the same absolute update. The task ends
assigned, scheduled, and in the section exactly as with one request;
`TestSlowUpdateBackupAttemptLeavesTheSameTaskWithRealDex` guards this.

The connector records the shared single-dispatch claim, with a send count,
before either POST and keeps it alive during the request. A 429, 503, or
provably unsent transport result records that nothing was sent. A valid task or
story gid is checkpointed, and a later attempt reads it back by gid and never
posts again. A near-deadline attempt also records that no POST was sent before
asking Dex to retry. A lost, missing, or stale checkpoint counts each earlier
attempt as a possible POST, so another POST follows only below the send cap;
an unreadable or foreign checkpoint returns Retry without sending. Asana has no
lookup by Call ID, so a resend can duplicate a task or comment; at most the cap
of them exist. Set the Step's `MaxSends` to 1 to forbid any resend. Under an
async override, the local-phase heartbeat is not visible to a later attempt, so
attempts may count as possible POSTs and reach `uncertain` sooner.
An application handles `uncertain` without creating again automatically; the
[`approved-request-task`](go/examples/approved-request-task) example parks the
create for an operator, who confirms the task found in the project or approves
a new create.

Asana's [task](https://developers.asana.com/reference/gettask) and
[story](https://developers.asana.com/reference/getstory) read endpoints support
gid-based confirmation. The provider documentation does not guarantee that a
503 means no write occurred; retrying it follows the connector failure policy.
Live 503 and recovery read-back behavior remain unverified.

## Mocks

The generated `asanamock` package has one happy-path default for each operation,
`providerRejected` cases for all five, and `notFound` cases for listTasks,
getTask, updateTask, and addComment. Its defaults describe one
Facilities approval: an unrelated open task is listed, a new request task is
created, assigned, and commented on. The real-Dex example test starts with:

```go
mock := asanamock.New(t, ConnectionName)
flow := NewFlow(mock.Connection(), ProjectSelection{ProjectID: "1201000000000001", SectionID: "1201000000000101"})
registry, err := dex.NewRegistry([]dex.Flow{flow})
require.NoError(t, err)
```

The complete runnable test is
[`workflow_mock_integration_test.go`](go/examples/approved-request-task/flow/workflow_mock_integration_test.go).

## Studio pickers

Both units read through declared read-only Studio commands on the fixed host
`https://app.asana.com`, with the token as a bearer credential that the bundle
never receives:

| Unit | Outputs | Commands |
| --- | --- | --- |
| `workspacePicker` | `workspaceId`, `workspaceName` | `listWorkspaces`: `GET /workspaces` |
| `projectPicker` | `workspaceId`, `projectId`, `projectName`, `sectionId`, `sectionName`; a Trigger binding hides the section and saves the first three | `listWorkspaces`, then `listProjects`: `GET /projects?workspace=&archived=false`, then `listSections`: `GET /projects/{projectId}/sections` |

Each command asks for 100 entries and only `name`, and the bundle follows
Asana's `next_page.offset` through at most 20 pages. Asana answers all three
with a JSON object, as Dex Web requires. When a list cannot load, each unit
offers manual entry of the gid. Use `workspacePicker` on a `createTask` Step
that creates tasks in a workspace without a project.

## taskChanged Trigger

`taskChanged` polls one project's
[event stream](https://developers.asana.com/reference/getevents),
`GET /events?resource=<project gid>&sync=<token>`, and delivers one
`asana.TaskChangedEvent` per task event. It is built on the Connector SDK's
durable poll Trigger kit
([`sdkgo/pollingtrigger`](../../sdkgo/README.md#polling-triggers), sdkgo v0.38.0).
It uses the same personal access token as the operations; no new permission is
needed, and the token's user must be able to see the project.

- **Baseline.** The first poll of a binding sends no sync token. Asana answers
  `412 Precondition Failed` with a fresh token, which becomes the cursor, so
  existing tasks are never delivered.
- **Events.** Each later poll sends the stored token. Asana returns at most 100
  events, a new `sync` token, and `has_more`; the binding follows `has_more`
  through at most 10 pages per poll and continues on the next. Asana bubbles
  task and subtask events up to the project. Story (comment), section, and
  project events are dropped.
- **Payload.** An event names the task (gid and name), the `action` (`added`,
  `changed`, `removed`, `deleted`, or `undeleted`), for `changed` the
  `ChangedField` (such as `completed`, `assignee`, `due_on`, or `name`) and
  `ChangeAction`, for `added` and `removed` the `Parent` project, section, or
  task, the user who made the change, and `OccurredAt`. A move between
  sections arrives as `removed` from one section and `added` to another. Asana
  events carry no task state, so read the task with `getTask` when a Flow needs
  it. The changed value itself is not delivered, because a `notes` or
  custom-field value is free text.
- **Expired token.** Asana keeps events for 24 hours, and a token can expire
  sooner under load. A `412` for a stored token records a new baseline from the
  fresh token in the response and logs a WARN `poll cursor invalid; reseeding`
  record. Events between the last poll and the new baseline are not delivered.
- **Rate limits.** Asana allows 150 requests a minute on free domains and 1,500
  on paid ones, per user, plus a cost-based quota. A 429 pauses every binding of
  the connection for `Retry-After` seconds, or backs off exponentially without
  it. Other failures, such as a 403 or 404 for a project the user cannot see,
  back off per binding. None of them moves the cursor.
- **Delivery.** Asana designs its own stream for at most once delivery: it
  can drop a small number of events. From the stream onward delivery is at least
  once. Asana events have no ID, so the Trigger event ID hashes the requested
  sync token, the project, task gid, action, `created_at`, user, parent, and
  changed field and value gids, plus an ordinal among identical events of that
  page, so identical events on two pages stay distinct. Asana returns the
  same events for a re-requested token, so a refetch yields the same IDs and a
  Flow target keyed by them starts one Flow per event. Reconcile with
  `listTasks` and `ModifiedSince` when a missed event matters.
- **Poll interval.** The connection's `pollInterval` setting is the delay
  between polls of each binding, at least 5 seconds. Every poll is one request
  against the user's quota.

`asana.NewProjectTaskTriggerRunner` is the durable path. It loads each
binding's saved project, records every event in the binding's project Trigger
inbox, and commits the sync token in the binding's project poll cursor only
after that, so a restarted or replaced replica neither misses nor repeats an
event. From [`examples/task-changed/main.go`](go/examples/task-changed/main.go):

```go
triggerRunner, err := asana.NewProjectTaskTriggerRunner(project, taskchanged.ConnectionName, asana.ProjectTaskTriggerRunnerConfig{
	TaskChangedRoutes: []asana.ProjectTaskChangedTriggerRoute{{
		BindingName: taskchanged.TaskChangedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, taskchanged.AcceptEveryTaskChange, taskchanged.ResolveFlowID,
			taskchanged.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, asana.WithLogger(logger))
```

`asana.NewTaskTriggerRunner` takes the targets and cursor stores directly. A
route without a cursor store keeps the sync token in memory. The generated
`asana.NewTaskChangedTrigger` factory always does, because it receives no
project storage. Such a binding records a new baseline on every process start,
so events made while the process is stopped are lost. Use them only for tests
and demonstrations. Under `dexcli dev`, the poll cursor also stays in process
memory; hosted project storage keeps it.

The binding configuration is `asana.TaskChangedTriggerConfiguration`. The
`projectPicker` unit saves `workspaceId`, `projectId`, and `projectName`; in a
Trigger binding it hides the section field, because the stream covers the whole
project. A project is required: `NewProjectTaskTriggerRunner` refuses a binding
without one. Changing the project of a binding that already polled records a
new baseline for the new project. Restart the Worker after saving.

Asana webhooks would push the same events, but they start with an
`X-Hook-Secret` handshake that `sdkgo/webhooktrigger` cannot answer yet, and
Asana refuses `localhost` targets, so this release polls.

## Example

[`examples/approved-request-task`](go/examples/approved-request-task) turns an
approved request into a task: it pages through the project's incomplete tasks
for one that already carries the request ID, creates the task once, assigns it
and moves it to the picked section, and comments with the approval. It uses all
five operations and composes the `projectPicker` unit.

[`examples/task-changed`](go/examples/task-changed) is a runnable Trigger
example: the `taskChanged` binding starts one `AsanaTaskChange` Flow per task
event, which reads the task back with `asana.NewGetTaskStep` and records it. A
deleted task completes without a read.

## Java and Rust task Steps

Java and Rust provide typed Dex Steps for all five task operations. Both
`createTask` and `addComment` save the provider ID for read-back after an
incomplete response. Use the detail query for notes, workspace and custom fields. To read another page,
pass `nextOffset` back to the list query with the same project or section and
filters. To change fields and move a task together, pass both to `updateTask`.
It moves the task first and reapplies the absolute changes if a response is lost.
The example Workers use the static connection name `asana`.

- [Java package, Workers and verification](java/README.md)
- [Rust crate, Workers and verification](rust/README.md)

## Python package

The `python/` package releases independently as `dex-connector-asana` v0.3.0.
It implements `listTasks`, `getTask`, `createTask`, `updateTask`, and
`addComment`, and, from 0.2.0, the `taskChanged` Trigger at parity with Go on
the Python Connector SDK's poll Trigger kit (`dex-connectors-sdk` 0.12.0 or
newer). Import `dex_connectors.asana` and bind
the generated operation-specific Step factories to one `Connection` or
`new_project_connection`. The package resolves the personal access token for
each call and never sends its Call ID as an Asana idempotency header.

[`python/examples/approved_task`](python/examples/approved_task) is the runnable
Python Flow. Its static connection name is `asana-tasks`; it reads a project
page, creates a task, moves it to the approved section, comments, and reads
back the task. Its real Dex Worker and Client integration test uses a fake
Asana endpoint. See the [example instructions](python/examples/approved_task/README.md)
for setup and commands. The Go-recorded provider replay scenarios under
`conformance/connectors/asana/` verify exact Python requests and outcomes.

[`python/examples/task_changed`](python/examples/task_changed/README.md) is the
Python Trigger example: `new_project_task_trigger_runner` starts one
`AsanaTaskChangePython` Flow per task event. The Python fetcher sends the same
requests, commits the same cursor documents byte for byte, and derives the same
Trigger event IDs as Go, so Go and Python replicas can share one binding's
cursor and inbox. Its real Dex integration tests repeat the Go example's
restart, 429, and 412 scenarios against a local Events API stand-in.

The Python package has not been tested against a live Asana account. In
particular, the five real endpoint responses, rate-limit behavior,
read-back after a lost create or comment result, and the Events API behavior
listed below remain unverified live.

## Verification

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

With the latest Dex development server running, the example owns its real
Worker, retry, RPC, persistence, and transition coverage:

```bash
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 GOWORK=off go test -tags=integration ./... -count=1 -v
```

From the repository root, check the manifest, generated code, and UI:

```bash
go run ./cmd/connectorctl validate connectors/asana/connector.yaml
go run ./cmd/connectorctl generate --check connectors/asana/connector.yaml
(cd connectors/asana/ui && npm ci && npm test && npm run build)
```

The `taskChanged` real-Dex tests run against a local stand-in for the Asana
Events API: the baseline starts no Flow, each task event starts exactly one
Flow, comment stories start none, events made while the Trigger process is
stopped arrive after a restart whose first poll answers 429, and an expired
sync token records a new baseline without delivering the gap.

The deterministic fakes cover every branch above, request bodies and query
parameters, offset paging, notes truncation, custom field encoding, rate limits
with `Retry-After`, redirects, oversized and malformed responses, token
reflection, header-unsafe tokens, and provider message text that never reaches a
Result.

No live Asana account was used. The following live behavior is unverified:
the developer console labels in the setup guidance; real response shapes of
every endpoint and the `opt_fields` this connector requests; `GET /tasks` with
`section` alone, which Asana's FAQ allows but the reference's parameter note
omits; `completed_since=now` and `modified_since` on `GET /tasks`; creating a
task in a section through `memberships`, which the reference marks both
create-only and read-only; `addTask` for a section of another project; the
status of an expired offset; 429 and 5xx behavior under load; task and story
read-back after a lost Step result; the three
Studio commands through Dex Web; and the Events API's 412 baseline, sync token
expiry, `has_more` paging, event shapes with the requested `opt_fields`, and
whether Asana orders events within one page.
