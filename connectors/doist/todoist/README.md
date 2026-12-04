# Todoist Connector

Safe close and reopen commands retry HTTP responses that do not clearly prove refusal or success.

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/doist/todoist/go@v0.5.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/doist/todoist`.

List, read, create, update, close, reopen, and delete tasks through typed Dex Steps using the
[Todoist API v1](https://developer.todoist.com/api/v1/).
The module is `github.com/superdurable/dex-connectors-library/connectors/doist/todoist/go`;
the connector ID and provider are `todoist`.

| Factory | Kind | Input | Required branch | Optional branches |
| --- | --- | --- | --- | --- |
| `NewListTasksStep` | Query | `ListTasksInput` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `NewCreateTaskStep` | Mutation | `CreateTaskInput` | `created` | `providerRejected`, `uncertain`, `defect` |
| `NewDeleteTaskStep` | Mutation | `DeleteTaskInput` | `deleted` | `alreadyAbsent`, `providerRejected`, `defect` |
| `NewGetTaskStep` | Query | `GetTaskInput{TaskID}` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `NewUpdateTaskStep` | Mutation | `UpdateTaskInput{TaskID, Content?, Description?}` | `updated` | `notFound`, `providerRejected`, `defect` |
| `NewCloseTaskStep` | Mutation | `CloseTaskInput{TaskID}` | `closed` | `notFound`, `providerRejected`, `defect` |
| `NewReopenTaskStep` | Mutation | `ReopenTaskInput{TaskID}` | `reopened` | `notFound`, `providerRejected`, `defect` |

`closeTask` sends an `item_close` command to Todoist Sync with the Dex call ID
as its command UUID. Todoist deduplicates repeated command UUIDs, so retries
cannot advance a recurring task twice. Closing a recurring task advances its
occurrence; closing a regular task completes it. See the
[Todoist Sync command contract](https://developer.todoist.com/api/v1/).

`reopenTask` sends POST `/tasks/{task_id}/reopen` and accepts Todoist's JSON
`null` success response. It restores a completed task and any completed
ancestors. A repeated request targets the same task and converges on active
status; the branch is `reopened` after Todoist acknowledges it.

The [CRUD Flow](go/examples/task-crud/flow/workflow.go) defaults to read-only listing.
Its explicit lifecycle mode creates its own task, reads it, updates specified fields,
and reads back the confirmed update.
Confirmed matching updates continue to paginated list verification, deletion,
and a final not-found lookup. Its `close` mode closes a task by ID, and its
`reopen` mode restores a completed task by ID.
The application opens its declared connection with `NewProjectConnection` after
`projectconfig.LoadFromEnvironment`. Tests can construct `New` and
`NewConnection`, with `WithHTTPClient` for a custom transport.

`TaskID` is an opaque Todoist ID, not a URL. `Content` is a complete non-blank UTF-8 title when creating a task or explicitly replacing its title. The encoded update must fit Todoist's 1 MiB request limit. Get, create, and update
return a `Task` projection with `ID`, `ProjectID`, `Content`,
`Description`, and `IsCompleted` (the provider's `checked` field). Additional
provider fields are ignored. Provider text is untrusted; escape it when rendering.
Completed tasks are outside the get-active-task operation's scope.

## Python package

Install `dex-connector-doist-todoist==0.2.0` for the seven typed Todoist
operations in Python. The [Python package README](python/README.md) describes
provider outcomes and the [runnable CRUD Flow](python/examples/task_crud/README.md)
that creates, reads, updates, lists, closes, reopens, and deletes one disposable task. Its
conformance suite replays Go-recorded provider requests and results. Live
Todoist authorization and provider behavior have not been verified.

## TypeScript package

Install `@superdurable/connector-doist-todoist@0.2.0` for the same seven task operations. The [TypeScript package README](typescript/README.md) and [runnable task CRUD Flow](typescript/examples/task-crud/flow/workflow.ts) cover its Dex connection and task lifecycle. Go-recorded scenarios verify provider request and outcome parity; live Todoist behavior remains unverified.

## Partial updates

`UpdateTaskInput` requires `TaskID` and at least one of `Content` or
`Description`, both `*string`. Nil (or an omitted/null JSON property) leaves
that field unchanged; a pointer to an empty string clears `Description`.
Specified `Content` must remain non-blank. `ProjectID` is supported on creation
only: Todoist uses a separate move endpoint, outside this connector's scope.
The connector sends only specified fields and verifies those fields in the
returned `Task`. An unusable or mismatched response triggers a read by task ID:
matching fields confirm `updated`; otherwise the absolute replacement retries.
Todoist's GET returns only active tasks, so a 404 from that read means the task
was completed or deleted after the update was sent. The connector then selects
`notFound` instead of retrying, because no repetition can confirm the fields of
an inactive task. A read that Todoist rejects definitely, such as 401 or 403,
selects `providerRejected` with the read's failure kind, for the same reason.
In both cases repeating the same absolute replacement later stays safe.

The runnable CRUD Flow accepts `updateContent` and `updateDescription` to
exercise these semantics on its disposable task. If neither is specified,
it retains the existing example's default title change. For example, this
changes only the new task's description before verifying and deleting it:

```json
{"mode":"lifecycle","content":"Temporary task","description":"Before","updateDescription":"After"}
```

Use `"updateDescription":""` to exercise clearing.

The former task-content example and Worker are replaced by the single CRUD
and recovery example. Its registry registers only `TodoistTaskCRUDFlow`;
old `TodoistTaskContentFlow` executions are not served by this Worker.

Version `v0.2.0` removes the optional `uncertain` branch from
`updateTaskContent`. Applications that wire that branch must remove the target;
the operation ID and other branch IDs remain stable.

## Execution and recovery

Each attempt makes one HTTP request, except an unusable update response, or one
that mismatches the requested fields, also reads GET `/tasks/{task_id}`, as does
a create response with a task ID but unusable fields. Other calls use GET/POST
`/tasks` for list/create, or GET/POST/DELETE `/tasks/{task_id}` for
read/update/delete. Steps use
async durability and a 30-second Execute timeout. `createTask` keeps five attempts within two minutes, of which at most its send cap send the POST; reads, update, and delete use the one-hour default retry budget. Update and delete declare `repeatOnUnknown: safe`, because they set absolute field values or delete an immutable task ID. Their Step factories also expose `MaxSends`, which has no effect because those operations repeat safely without a Fence.
An unwired optional branch fails the Flow.

The connector ends its requests inside the attempt deadline it observes on the
Step context, with a reserved margin, so under normal engine timing Dex records
the operation's own result instead of timing out the attempt and running it
again, which for create would send a second POST. The attempt time is the
30-second Execute timeout, or less when the Step context's deadline is earlier;
the connector reserves part of that budget for recording the result. A create or update POST must finish within seven twelfths of
that time, and every request, including a read-back, within five sixths; the
rest covers recording the result. These limits also cut a longer `Timeout` or
caller-supplied `http.Client.Timeout`. A request with less than a tenth of the
attempt time left is not sent: the attempt retries, and a skipped create
read-back retries only that read-back, as described below. A create POST cut off by its limit
before any response headers has an unknown outcome, so it resends up to the send cap described
below; one cut off after 2xx headers was accepted and selects `uncertain`. An
update cut off by its limit retries.
Credentials are resolved once per attempt, before its first request, and a
read-back reuses them. A residual risk remains: a heavily loaded engine may not
record the result within the margin, and a custom transport that ignores the
request context is not interrupted by these limits.

The existing get/update pair has the following contract:

| Response | GetTask | UpdateTask |
| --- | --- | --- |
| Valid HTTP 2xx | `found` | `updated` when every specified field matches the returned task |
| HTTP 404 | `notFound` | `notFound` |
| HTTP 400, 401, 403, 411, 413, 414, 415, or 422 | `providerRejected` | `providerRejected` |
| HTTP 409 | `providerRejected` with failure kind `CONFLICT` | Retry with failure kind `CONFLICT` |
| HTTP 429 | Retry, honoring `Retry-After` | Retry, honoring `Retry-After` |
| HTTP 408, 5xx, transport failure | Retry | Retry |
| Malformed, oversized, or mismatched HTTP 2xx | `invalidResponse` | Read by task ID; see below |
| Interrupted HTTP 2xx body | Retry | Read by task ID, as for a malformed answer |
| Other status, including redirects | `providerRejected` | Retry, because only a definite refusal is terminal for a write |
| Invalid input | `defect`, before dispatch | `defect`, before dispatch |
| Credentials missing from project storage, needing reauthorization, not selected for this scope, rejected by the credential broker, or invalid | `defect`, before dispatch | `defect`, before dispatch |
| Any other credential resolution failure, such as a store read failure or broker timeout | Retry, before dispatch | Retry, before dispatch |

The update's read by task ID is classified like the update's own answer:

| Read-back answer | UpdateTask |
| --- | --- |
| Valid task whose specified fields match | `updated` |
| HTTP 404 (completed or deleted task) | `notFound` |
| HTTP 400, 401, 403, 411, 413, 414, 415, or 422 | `providerRejected` with the read's failure kind |
| Any other answer, such as 408, 409, 429, 5xx, a redirect, a transport failure, or an unusable or mismatched 2xx | Retry the absolute replacement |

The update Mutation's stable key is derived from the Dex Call ID. Replacing
specified fields with the same absolute values is replayable; Todoist provider
key deduplication is not assumed. A replay can overwrite a concurrent edit.
The connector retries safe failures until the Step budget runs out, when the
Flow fails. The example reads the task again after a confirmed update.

## List, create, and delete

`ListTasksInput` supports an optional `ProjectID`, `Cursor`, and `Limit`.
It reads active tasks across projects when the project is blank. A zero limit
uses the provider default of 50; explicit limits are 1 through 200.
`TaskPage.Tasks` contains one page, including an empty page, and `NextCursor`
is empty at the end. Keep the same project and limit when following the cursor
in another Step execution. The connector does not fetch all pages internally
or promise snapshot consistency while tasks change. List retries and invalid
response handling match the get Query; a rejected project/filter selects
`providerRejected`.

`CreateTaskInput` requires `Content`, with optional `Description` and
`ProjectID`. A blank project creates in Inbox. It sends a stable UUID-shaped
`X-Request-ID` derived from the Dex Call ID. The [current API v1 reference](https://developer.todoist.com/api/v1/)
shows the header in an example but does not specify deduplication retention,
error caching, or the response to a repeated request. The [older REST v1
reference](https://developer.todoist.com/rest/v1/) says a repeated ID discards a
previously processed POST but does not provide those guarantees for API v1.
Any HTTP 2xx with a valid task selects `created` with the task as Todoist
returned it. The API v1 reference documents no rule that the answer echoes the
request, so the returned content, description, and project ID are the stored
values and are not compared with the input. Invalid input and the credential
failures above select `defect` before dispatch; any other credential resolution
failure retries.

`createTask` is a `limited` Mutation behind the SDK single-dispatch Fence, with
`execution.maxSends` 3, overridable per Step with the factory's `MaxSends`.
The Fence checkpoints each send in the Step heartbeat; when no checkpoint was
persisted, it counts every earlier attempt as a possible send, which still
bounds sends by the cap. A transport failure with trace evidence that the
request never left the process (a DNS, connect, or TLS failure before any
connection was obtained), too little attempt time to start the POST, HTTP 429,
and HTTP 503 record that nothing was processed and retry with the same
identity. HTTP 400, 401, 403, 404, 411, 413, 414, 415, and 422 are definite
refusals: the first send selects `providerRejected` and is never resent. Any
other answer is unknown: a lost response or a custom transport that reports no
connection trace, HTTP 408, 409 (failure kind `CONFLICT`; Todoist does not
document whether it means the request ID was already processed), another
status, and any other 5xx. An unknown outcome
resends the POST with the same `X-Request-ID` while fewer than the cap's sends
may have taken effect, and selects `uncertain` at the cap. A 429 or 503 after
an earlier unknown outcome keeps that send counted. A refusal or
credential defect after a possible earlier send also selects `uncertain`,
because the earlier send may have created the task, and a credential failure
then never records that nothing was sent. Any 2xx means Todoist accepted the
creation, so a 2xx without a valid task ID, whether its body is malformed,
oversized, or broken after its headers arrived, selects `uncertain` and is
never resent. Todoist offers no lookup
by request ID, so without a task ID no read-back can confirm the creation. No
exactly-once guarantee is made; up to the cap's number of duplicate tasks is
the accepted risk of an unknown outcome.

A 2xx with a valid task ID is different: the task was accepted and its ID is
known, so the connector saves the ID in the checkpoint and never resends the
creation. When other fields are missing or malformed, it confirms the task by
GET `/tasks/{task_id}` in the same attempt. A valid task with that ID selects
`created`. A 408, 429, 5xx, transport failure, or no time left in the attempt
retries, and the next attempt reads the saved ID again; when the ID could not
be saved, it selects `uncertain` instead. Any other read answer, including
404, 403, or an unusable body, selects `uncertain`. A later attempt that finds a saved task ID reads that task
instead of sending: a valid task selects `created`, a 408, 429, 5xx, or
transport failure retries the read, and any other answer selects `uncertain`.
The `uncertain` result carries no `Task`; the task ID appears only in its safe
failure message, so treat it as unconfirmed rather than as a readable ID.
Do not reconcile ownership by title alone. Creating another Flow is another
logical creation with another request ID.

`DeleteTaskInput` requires an immutable `TaskID`. It deletes that task **and
its subtasks**, as defined by Todoist. Any HTTP 2xx selects `deleted`; 404 selects
`alreadyAbsent`, meaning missing or inaccessible, possibly after an earlier
successful attempt. It does not prove this caller performed the original
delete. HTTP 400, 401, 403, 411, 413, 414, 415, and 422 select
`providerRejected`; any other answer, including transport loss, 408, 409,
429, 5xx, and redirects, safely retries the same task ID. `DeleteTaskOutcome.TaskID` identifies the
requested target. Both deletion branches should be wired when an application
wants confirmed absence to complete its process.

Only the initial basic task fields and project filter are supported. Advanced
scheduling, labels, task completion/reopening, and additional list filters are
outside this first release.

## Connection setup

In Dex Web's connector connection form, follow the guide to
[Todoist Settings > Integrations > Developer](https://app.todoist.com/app/settings/integrations/developer).
Copy the personal API token into `api_token` without a `Bearer` prefix. It is
secret and grants access to that Todoist account. Blank credentials prevent
requests. Replace/revoke it from the same provider page, then save the replacement
connection credential. Credentials are resolved on every call.

| Non-secret setting | Default | Override purpose |
| --- | --- | --- |
| `baseUrl` | `https://api.todoist.com/api/v1` | A compatible HTTPS gateway or loopback test server |
| `timeout` | `15s` | Positive Go duration for one HTTP request |
| `maxResponseBytes` | `1048576` | Positive byte limit for unusually large task responses |

Leave these settings blank to use their manifest defaults. There are no operation
or Trigger configuration UI units. Task ID and replacement content belong to the
Flow input, not the connection configuration.

The token travels only in the Authorization header. Redirects are disabled.
Failure messages exclude raw provider bodies and transport errors. Responses
reflecting the token are rejected before returning durable values.

## Mocks

`todoistmock` provides defaults for one disposable Inbox task and a three-page
listing with unrelated tasks and a duplicate across pages. The create,
update, list, and delete defaults describe that task's lifecycle. A Flow that
reads between those transitions scripts the corresponding `getTask` answers,
including the final `notFound`. Optional cases cover missing tasks and
permission denials. See [connector mocks](../../../sdkgo/README.md#connector-mocks).

The [runnable real-Dex test](go/examples/task-crud/flow/workflow_mock_integration_test.go)
scripts those reads and verifies that the Flow pages before deleting:

```go
	mock := todoistmock.New(t, ConnectionName)
	mock.GetTask().Respond(
		todoistmock.GetTaskCreatedTask(),
		todoistmock.GetTaskFound(todoist.Task{ID: "created-task", ProjectID: "inbox-project", Content: "Original title - updated", Description: "Original description"}, nil),
		todoistmock.GetTaskDeletedTaskMissing(),
	)
```

## Verification

From this module:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 GOWORK=off go test -tags=integration ./... -count=1
```

Provider tests cover request encoding, credentials and credential resolution
failures, rejected and retryable responses, non-200 success statuses, refused
connections, ambiguous writes, malformed/oversized responses, update read-back
outcomes, create confirmation by task ID, attempt deadlines, validation, and
redirect protection.
Real Dex tests cover Attributes, result routing, retry, a create answer
confirmed by task ID, a credential read that fails once, update replacement
after applied/unapplied 503 responses, an unusable update answer whose read-back
finds no active task or is forbidden (the update repeats, and only the repeated
update's definite answer selects `notFound` or `providerRejected`), retained Display RPCs,
rejection, unwired failure branches, pagination, create request identity across
rate-limit and 503 retries, and delete retry after an applied write. See the
[CRUD example](go/examples/task-crud/README.md) and
[CRUD and recovery example](go/examples/task-crud/README.md) for strict FDG generation,
Worker startup, and opt-in live tests of the same checked-in Flows.

## Rust package

The [Rust package](rust/README.md) provides typed Steps and runnable Workers for creating a task, reading a task, listing a page, replacing task fields, closing a task, reopening a task, and deleting a task by ID.

## Java package

The [Java package](java/README.md) provides typed Steps and runnable Flows for all seven task operations, including bounded creation retries and read-back, field replacement, and recurring-task closure.
