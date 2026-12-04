# Notion Connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/notion/go@v0.25.1`.

Install the Python package with `pip install dex-connector-notion==0.2.1`.
The Python package implements all five operations in the table below and,
from 0.2.0, the `databaseRowChanged` Trigger; its
[submission intake example](python/examples/submission_intake/README.md)
runs them through a Dex Flow using the static `notion-submissions` connection.
Python requests and outcomes replay 52 Go-recorded provider scenarios,
including retry and uncertain create decisions. The example ran through a
real local Dex Worker and Client with connector mocks and a local HTTP
stand-in; live Notion provider behavior has not been verified. Its
[row-changed example](python/examples/row_changed/README.md) starts one Flow
per row version through the Python `databaseRowChanged` Trigger.

Moved from `github.com/superdurable/dex-connectors-library/connectors/notion`.

The TypeScript package `@superdurable/connector-notion@0.2.1` implements all five operations and, from 0.2.0, the `databaseRowChanged` Trigger. See the [TypeScript README](typescript/README.md), the [runnable search example](typescript/examples/search-pages/README.md), and the [row-changed example](typescript/examples/row-changed/README.md). Its provider replay is Go-recorded; live Notion behavior remains unverified.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Notion; no live Notion workspace was used. See
> [verification status](../../docs/verification-status.md) for what is and
> is not verified.

The Notion connector runs Notion's public REST API as Dex Steps. It can search
the pages and data sources shared with a connection by title, query a
database's rows with typed filters, read a page's properties and plain-text
content, create database rows, and update page properties. The Go, Python, and
TypeScript `databaseRowChanged` Trigger starts a Flow for each row created or edited in
one data source. Every request
sends `Notion-Version: 2026-03-11`, Notion's current version, and the request
and response shapes follow it.

| Operation | Kind | Required branch | Durability | Languages |
| --- | --- | --- | --- | --- |
| `search` | Query | `searched` | async | Go, Python, TypeScript, Java, Rust |
| `queryDatabase` | Query | `queried` | async | Go, Python, TypeScript, Java, Rust |
| `getPage` | Query | `found` | async | Go, Python, TypeScript, Java, Rust |
| `createPage` | Mutation | `created` | sync | Go, Python, TypeScript, Java, Rust |
| `updatePageProperties` | Mutation | `updated` | async | Go, Python, TypeScript, Java, Rust |

| Trigger | Source | Languages |
| --- | --- | --- |
| `databaseRowChanged` | `POST /v1/data_sources/{id}/query` by `last_edited_time` | Go, Python, TypeScript, Rust |

Since `2025-09-03`, a Notion database is a container for one or more data
sources, and a database row is a page whose parent is a data source.
`queryDatabase` and `createPage` accept either a data source ID or a database
ID. A database ID resolves, with one extra read, to the database's only data
source. A database with several data sources selects `defect` and names their
IDs, so the caller can pick one.

The [databaseRowChanged Trigger](#databaserowchanged-trigger) runs in Go and,
from 0.2.0, in Python and TypeScript. See the
[Python README](python/README.md) and the
[TypeScript README](typescript/README.md#databaserowchanged-trigger). Its Studio
`dataSourcePicker` unit resolves a database link to its data sources.

## Notion setup

The connector authenticates with the API token of a Notion internal
connection. Notion's docs now call integrations *connections*.

1. Sign in as a Workspace Owner and open the Developer portal at
   <https://app.notion.com/developers/connections>. In **Build**, select
   **Internal connections**, choose **Create a new connection**, name it, and
   pick the workspace.
2. On the connection's **Configuration** tab, enable **Read content**,
   **Update content**, and **Insert content**. The connector reads no users
   or comments.
3. Copy the **API token** from the same tab. New tokens start with `ntn_`;
   older ones start with `secret_`. **Refresh** rotates the token, and Notion
   then rejects the old one.
4. Share every database and page the Flows use with the connection. Use the
   connection's **Content access** tab, or open the page in Notion and choose
   **•••** > **Connections** > **+ Add connection**. Sharing a page shares its
   children. Notion reports an unshared object as `object_not_found`, so the
   connector's `notFound` branches name sharing as a likely cause.

A Notion personal access token also works in the same field. It acts as its
creator and has that user's page permissions instead of the connection's.

### Finding IDs

Notion has no GET endpoint that lists databases or data sources, so the
operations cannot offer a picker. They accept the values users can copy, and
`notion.ParseID` normalizes them to the dashed form:

- a database ID from the database's address bar, with or without dashes, or
  the URL itself, such as `https://www.notion.so/acme/Form-submissions-1f3c…?v=…`;
  the view parameter `v` is ignored;
- a page URL such as `https://app.notion.com/p/1f3c…`;
- a data source ID from the database's settings menu > **Manage data
  sources** > **Copy data source ID**;
- a title, found through `search`, as the example does.

The title property's ID is always `title`, whatever the column is named, so
`notion.TitlePropertyID` writes or filters the title without knowing its name.

## Project configuration

Dex Web or Superverse Studio writes the connection to the project
configuration: the token as the connection's credential and the optional
configuration fields as its settings. The application reads it through the
`DEX_PROJECT_*` environment described in
[project configuration loading](../../sdkgo/projectconfig/README.md#application-loading)
and opens the connection with `NewProjectConnection`, as the
[examples](#examples) do.

| Field | Default | Meaning |
| --- | --- | --- |
| `endpoint` | `https://api.notion.com` | API base URL without `/v1`; change it only for a supported gateway or a loopback test server. |
| `maxResponseBytes` | `4194304` | Largest accepted response. An oversized read selects `invalidResponse`; an oversized response to an accepted create selects `uncertain`. |
| `pollInterval` | `30s` | Wait between `databaseRowChanged` polls, at least `5s`. |
| `pollPageSize` | `100` | Rows per `databaseRowChanged` query page, 1 to 100. |
| `api_token` | | Secret internal connection API token. |

Configuration is read when the application starts; the token is reread before
every call.

## Operations

Every failure names the HTTP status and Notion's machine-readable error code,
such as `validation_error` or `restricted_resource`, and never Notion's
message text. Receipts carry Notion's `x-notion-request-id`. Reads retry
transport failures, 408, 409, 429, 529, and 5xx, waiting for `Retry-After`.
A 429 whose `rate_limit_reason` is `public_api_request_blocked` selects
`providerRejected`, because Notion documents that no retry can help.

### search

Searches page and data source titles, which is all Notion search matches. It
returns one page of `SearchMatch` values, with object type, ID, title, parent,
last edit time, and trash state, plus Notion's cursor. `ObjectType` limits the
search to `page` or `data_source`, and `SortDirection` orders by last edit
time instead of relevance. Notion documents that search is not exhaustive and
indexes new pages with a delay. An empty first page selects `noMatch` instead
of an empty success, so a misspelled title or an unshared database cannot pass
for "nothing to do". An empty continuation page is still `searched`.

### queryDatabase

Queries one page of rows, 1 to 100 per page, from a data source with a typed
`QueryFilter` and `QuerySort`s. It always sends `result_type: page`.
`Properties` limits the returned properties through `filter_properties`. The
output names the resolved `DataSourceID`. `IsResultLimitReached` reports
Notion's 10,000-row limit for one query.

A filter is a property condition, a timestamp condition, or an `and`/`or`
group nested at most two levels, with at most 100 conditions. Each property
type accepts only the conditions Notion documents for it. The condition takes
exactly one value field: `Text`, `Number`, `Checkbox`, `Date`, or `ID`, or
none for `is_empty`, `is_not_empty`, and relative dates such as `past_week`.
The connector checks every combination before it sends anything, and an
unsupported one selects `defect`. Formula, rollup, and verification filters
are not supported.

### getPage

Reads a page and up to `MaxBlocks` top-level blocks, 100 by default and at
most 500, following block cursors. `Content.Text` renders one line per block.
List items start with `- ` or a number, to-do items with `[ ] ` or `[x] `,
table rows join their cells with ` | `, and child pages and databases show
their titles. Blocks inside toggles, columns, and other parents are not read;
`NestedBlockCount` counts the blocks that have them. Text stops at
`MaxTextCharacters`, 20,000 by default, with `IsTextTruncated` set.
`ShouldSkipContent` reads only the properties.

Property values arrive as `PageProperty`: the typed value, the property ID, a
one-line `PlainText`, and `IsTruncated` when Notion returned only the first 25
relation entries. Read-only types fill the closest typed field, such as
`Number` for a numeric formula. A type Notion adds later keeps its name with
an empty value.

### createPage

Creates one row in a data source. `Properties` maps property names, or IDs
such as `title`, to typed `PropertyValue`s built with constructors such as
`TitleValue`, `SelectValue`, and `DateValue`. `BodyText` becomes paragraph
blocks: blank lines separate paragraphs, and the text is never read as markup.
Long text is split into Notion's 2,000-character rich text objects, counted in
UTF-16 code units as Notion counts them.

### updatePageProperties

Sets property values on one page with a `PATCH`. Properties it omits keep
their values. Each listed value replaces the whole property, including every
entry of a multi-select, people, or relation value. `ClearedValue` empties a
property; checkbox and status properties cannot be cleared.

## databaseRowChanged Trigger

`databaseRowChanged` delivers each row created or edited in one data source,
read by polling `POST /v1/data_sources/{id}/query` with a `last_edited_time`
`on_or_after` filter, sorted by `last_edited_time` ascending. It needs only
the **Read content** capability the connection already has.

- **Baseline.** The first poll reads the newest `last_edited_time` with one
  descending query of one row, then remembers every row edited in the two
  minutes before it. Existing rows are never delivered. An empty data source
  starts at the Unix epoch instead of the host clock, so a clock running
  ahead of Notion's cannot hide its first rows.
- **Cursor.** The committed cursor holds the newest `last_edited_time` read
  (the high water), a 96-bit digest of each row ID seen at each time inside
  the two-minute lookback, and Notion's `start_cursor` while one query spans
  pages. Each poll queries from the high water minus the lookback, so rows
  that share a timestamp, rows Notion indexes late, and timestamps Notion
  rounds down are still delivered once. At most 2,000 seen rows, and 48 KiB
  of them once encoded, are kept, which keeps the cursor under the kit's
  64 KiB limit even when every row has its own millisecond timestamp; a row
  evicted past that bound can arrive again with the same event ID, which a Dex Flow target
  does not start twice.
- **Events.** `DatabaseRowChangedEvent` carries the data source ID, the row
  as `notion.Page` with its properties, and a derived `changeKind`: `created`
  when `created_time` equals `last_edited_time`, otherwise `updated`. The
  event ID hashes the data source, row ID, and `last_edited_time`, so a
  refetch after a crash yields the same ID. Several edits Notion reports with
  one `last_edited_time` arrive once. Trashed and archived rows are not
  returned by the query, so they are not delivered.
- **Limits.** Each request reads `pollPageSize` rows, at most Notion's 100,
  and a poll follows at most ten pages. A sequence ends at Notion's
  10,000-row query limit, and the next poll queries again from the new high
  water.
- **Failures.** A 429 `rate_limited` or 529 `service_overload` pauses every
  binding of the connection for Notion's `Retry-After` seconds, or backs off
  exponentially without it. Notion averages three requests per second per
  connection, shared with the Flows' own Steps. A 400 `validation_error` for
  a stored `start_cursor` restarts the query from the high water, without a
  gap. A cursor for another data source, after the binding is re-picked,
  records a new baseline and logs `poll cursor invalid; reseeding`. A
  `404 object_not_found` (the database is no longer shared), a revoked token,
  or `public_api_request_blocked` backs off per binding up to 15 minutes.

The binding saves `dataSourceId` and `dataSourceName` through the
`dataSourcePicker` unit. The user pastes a database link from **•••** >
**Copy link**, and the unit lists that database's data sources with
`GET /v1/databases/{id}`. A pasted data source ID is checked with
`GET /v1/data_sources/{id}`. A binding without a saved data source fails
the runner at startup.

`notion.NewProjectDatabaseRowTriggerRunner` records each change in the
binding's project Trigger inbox before the cursor commits in its project poll
cursor, as the [row-changed example](go/examples/row-changed) does:

```go
triggerRunner, err := notion.NewProjectDatabaseRowTriggerRunner(project, rowchanged.ConnectionName, notion.ProjectDatabaseRowTriggerRunnerConfig{
	DatabaseRowChangedRoutes: []notion.ProjectDatabaseRowChangedTriggerRoute{{
		BindingName: rowchanged.DatabaseRowChangedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, rowchanged.AcceptEveryRowChange, rowchanged.ResolveFlowID,
			rowchanged.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, notion.WithLogger(logger))
```

`notion.NewDatabaseRowTriggerRunner` takes targets and cursor stores
directly. The generated `NewDatabaseRowChangedTrigger` keeps the cursor in
memory, so each start records a new baseline. The module requires sdkgo
v0.38.0, which provides the `pollingtrigger` kit.

## Python databaseRowChanged Trigger

The Python package's `databaseRowChanged` Trigger delivers each row created or
edited in one data source, read by polling `POST /v1/data_sources/{id}/query`
with a `last_edited_time` `on_or_after` filter, sorted by `last_edited_time`
ascending, on the Python Connector SDK's poll Trigger kit
(`dex-connectors-sdk` 0.12.0 or newer). It needs only the **Read content**
capability the connection already has. The first poll records a baseline and
delivers no existing row; each poll then queries again from two minutes before
the newest `last_edited_time` read, so shared, rounded, or late-indexed
timestamps are delivered once, and a trashed row is never delivered. See the
[Python README](python/README.md#databaserowchanged-trigger) for the cursor,
event IDs, limits, and failures.

`new_project_database_row_trigger_runner`, `new_database_row_trigger_runner`,
and `new_database_row_changed_trigger` mirror the Go Trigger's constructors. The
Python fetcher sends the same queries, commits the same cursor documents byte
for byte, and derives the same Trigger event IDs as the Go Trigger, so Go and
Python replicas can share one binding's cursor and inbox; its unit tests replay
polls recorded from the Go fetcher. See the
[Python row-changed example](python/examples/row_changed/README.md).

## Avoiding duplicate rows

Notion has no idempotency key or client request ID. Its [request-limit guidance](https://developers.notion.com/reference/request-limits)
retries only 429 and 529 for writes, and warns that a write can be saved and
still answer 503. A response without `committed_resource_id` does not prove
that the page was not saved.

`createPage` is `limited` with `maxSends: 3` and uses the shared
single-dispatch fence with sync durability, passing the Step's send cap. It
records a claim before POST and counts every send that may have taken effect.
A 429 or positive transport evidence that no connection was obtained records
`canResend` and retries. A checkpoint that cannot be read returns Retry without
sending. Credential or data source lookup failures before the first POST record
`notSent`, so a later attempt may send. Reauthorization, an absent or
unselected connection, a broker refusal, malformed stored credentials, and an invalid API token select
`defect` after recording `notSent`, or `uncertain` once an earlier send may
have created the page. Every other credential failure Retries.

- A definite refusal of the first send (400, 401, 403, 404, 411, 413, 414,
  415, or 422) records `canResend` and selects `providerRejected` or
  `notFound`. After an earlier possible send, a refusal cannot prove that no
  page exists, so it selects `uncertain`.
- An unknown outcome returns Retry, and the next attempt posts again while the
  possible sends stay below the cap; at the cap it selects `uncertain`. That
  covers a timeout after dispatch, a 409 `conflict_error`, a 529, a 503
  without a committed ID, every other 5xx, and any status not listed above,
  such as 406 `row_limit_exceeded`. A resend can create a second page.
- A 503 without a committed ID deliberately counts as a possible send, unlike
  a 429. Notion warns that a write can be saved and still answer 503, so the
  connector never records `canResend` for it, and the send cap bounds the
  resends. This holds whether the 503 body is readable or breaks.
- A 429 whose body is oversized or breaks while it arrives still records
  `canResend` and retries, because a 429 proves nothing was written.
- When the fence write window ends after Notion answered 2xx but before its
  body arrived, the page was accepted, so `createPage` selects `uncertain`
  without a resend. A 429 cut off this way records `canResend` and retries.
- A 503 whose `additional_data.committed_resource_id` names the saved page
  reads that page back. A transient read failure retries the read without
  resending POST; a confirmed page selects `created`. A later attempt with a
  saved page ID reads it back instead of posting again.
- An accepted 2xx with a valid page ID but unusable remaining fields also
  reads the page back; an accepted 2xx without an ID, or an interrupted,
  oversized, or credential-reflecting 2xx, selects `uncertain` without a
  resend.
- A 503 with a committed ID whose read-back conclusively fails, including 403
  or 404, selects `uncertain`; a transient read-back failure retries only GET
  until the retry budget ends and the Flow fails. When the accepted page ID
  could not be checkpointed, a later attempt could not find it, so a transient
  read-back failure selects `uncertain` instead of retrying. Terminal
  credentials while a saved page ID awaits read-back also select `uncertain`.
- A refusal whose body is oversized or breaks while it arrives proves nothing,
  so it is an unknown outcome.
- The 120-second Execute and heartbeat timeout leave a 70-second fence window
  for the 60-second HTTP request and time for read-back. Every request remains
  bounded by the Step deadline.

Notion documents `committed_resource_id` and the 503 ambiguity, but this
fence behavior has not been verified against a live Notion workspace. A
generic `createPage` cannot reliably search for a page without its ID; the
example uses its application-owned Submission ID property to reconcile an
uncertain create.

`updatePageProperties` sends absolute values, so a repeated `PATCH` leaves the
page in the same state. It keeps async durability and retries every
ambiguous outcome, including a 503 after Notion saved, a redirect, and any 4xx
other than 400, 401, 403, 404, 411, 413, 414, 415, or 422. An accepted 2xx
whose page is oversized, credential-reflecting, interrupted, or unusable also
retries, as does an unreadable refusal and a temporary credential failure, so
its declared `invalidResponse` branch is no longer selected. A retry can
overwrite an edit someone else made to the same properties in between.

The connector's protection covers one Step execution. Across Flow runs, give
each row a business key and query for it before creating, as the example does
with its Submission ID property:

```go
// MapToFindSubmissionRowsInput reads the rows with the submission ID in Notion's largest pages.
func MapToFindSubmissionRowsInput(record SubmissionRecord) notion.QueryDatabaseInput {
	return notion.QueryDatabaseInput{
		DataSourceID: record.DataSourceID,
		Filter: &notion.QueryFilter{
			Property: SubmissionIDProperty, Type: notion.PropertyTypeRichText, Condition: notion.FilterEquals, Text: record.Submission.SubmissionID,
		},
		Sorts:    []notion.QuerySort{{Timestamp: notion.TimestampCreatedTime, Direction: notion.SortAscending}},
		PageSize: queryPageSize, StartCursor: record.QueryCursor,
	}
}
```

Wire `uncertain` to a reconciliation Step that queries the same key again
rather than creating again:

```go
dex.DefineStep(notion.NewCreatePageStep(notion.CreatePageStepConfig[SubmissionRecord]{
	StepType: createSubmissionRowStepType, ConnectionName: ConnectionName,
	Annotations: sdkgo.StepAnnotations{
		GroupID: "notion", GroupLabel: "Notion",
		Explanation: "Create the submission row with its properties and the message as the page body.",
	},
	Connection: flow.connection, MapToOperationInput: MapToCreateSubmissionRowInput,
	Created: sdkgo.GoTo(recordCreatedSubmission{}),
	// Query the submission ID again after an uncertain create before deciding whether to update the row.
	Uncertain: sdkgo.GoTo(recordUncertainSubmission{}),
})),
```

A Worker lost while a create is in flight can still repeat it on the next
attempt, because nothing durable records the dispatch. The business-key query
finds such a duplicate on the next run.

## Not in this release

- **OAuth for public connections.** Notion's REST OAuth has no scopes, and its
  token response carries no `scope` string. It documents HTTP Basic client
  authentication with a JSON body, issues refresh tokens, and returns no
  `expires_in`. The manifest schema requires at least one OAuth scope, and Dex
  Web `cli-v1.1.0` requires every declared scope in the token response's
  `scope` string. It also sends a form-encoded body with the client secret in
  the body. A Notion OAuth method therefore cannot complete authorization in
  Dex Web, and the connector ships only the API token method.
- **Listing pickers.** Studio commands are HTTPS `GET` only. Notion lists
  databases and data sources only through `POST /v1/search`, so no picker
  lists the workspace. The Trigger's `dataSourcePicker` resolves a pasted
  database link with `GET /v1/databases/{id}` instead, and operations take
  guided ID input.
- **Webhook Triggers.** Notion webhooks start with a one-time POST of a
  `verification_token` that the user pastes back into Notion, then sign
  deliveries with `X-Notion-Signature` as an HMAC-SHA256 of the body. The
  shared `webhooktrigger` endpoint has no handshake hook yet, and the events
  carry IDs only, so each would also need a follow-up read. The
  `databaseRowChanged` poll Trigger covers new and edited rows; trashed rows,
  comments, and schema changes have no Trigger.
- Nested block content, Notion's markdown endpoints, formula and rollup
  filters, page property pagination beyond Notion's 25-entry page values,
  trashing pages, and comments.

## Connector mocks

`notionmock.New` returns a typed connection with a default for every operation.
The defaults match the database title `Form submissions` and the submission ID
`sub-new-1`; a Flow that sends other values needs a script, because the default
row reads back with Submission ID `sub-new-1`. Unscripted calls search three
pages for the data source, find one saved submission row on the second of three
query pages, update it, and read it back.

The default pages are laid out so that a Flow fails its test when it reads too
few pages, keeps trashed or archived results, or does not de-duplicate by ID.
The search pages hold title decoys and a trashed match first, the data source on
page 2, and the same data source again on page 3. The query pages hold only a
trashed and an archived row first, the saved row on page 2, and the same row
again on page 3. Named cases cover definite missing and rejected outcomes; tests
can script them, and any other pages, when a business reaction needs that
branch.

The [runnable integration test](go/examples/submission-intake/flow/workflow_mock_integration_test.go)
uses the defaults without provider credentials:

```go
mock := notionmock.New(t, ConnectionName)
flow, harness := newNotionIntegrationHarnessWithConnection(t, mock.Connection())
record := runSubmissionFlow(t, integrationContext(t), harness, flow, "mock-default", submissionInput("sub-new-1"))
require.Equal(t, PhaseUpdated, record.Phase)
```

## Examples

[examples/row-changed](go/examples/row-changed) starts one Flow per row
created or edited in the picked data source and reads the row back with
`getPage`.

[python/examples/row_changed](python/examples/row_changed/README.md) starts one
Flow per row created or edited in the picked data source through the Python
`databaseRowChanged` Trigger and reads the row back with `getPage`.

[examples/submission-intake](go/examples/submission-intake) records a form
submission as a database row and reads it back. It finds the database by
title, updates the row that already holds the Submission ID or creates one,
and reconciles an uncertain create by querying again. The Worker loads the
project configuration once with `projectconfig.LoadFromEnvironment` and opens
the connection from it:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := notion.NewProjectConnection(project, submissionintake.ConnectionName)
if err != nil {
	return err
}
```

## Verification

From the repository root:

```bash
GOWORK=off go run ./cmd/connectorctl validate connectors/notion/connector.yaml
GOWORK=off go run ./cmd/connectorctl generate --check connectors/notion/connector.yaml
GOWORK=off go run ./cmd/connectorctl catalog --check --catalog catalog.yaml
```

From this directory:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 GOWORK=off go test -tags=integration ./... -count=1 -v
```

The integration tests need a running `dexcli dev`. They drive the example
through a real Dex Server against a stateful fake Notion. The scenarios are:

- a created row;
- a resubmission that updates the existing row;
- duplicate rows;
- a missing or ambiguous database title;
- a rejected create;
- a rate-limited create retried after `Retry-After`;
- a saved create whose answers are lost, resent up to the send cap and
  reconciled by query as duplicate rows, and an unsaved one that stays
  uncertain after three sends;
- a create Notion saved before a 503;
- a delayed create, which Notion receives once;
- a delayed update that currently completes with one dispatch and leaves the row in the intended state;
- an unwired optional branch;
- invalid Start Flow input.

The row-changed integration tests run the `databaseRowChanged` Trigger
against a stateful fake data source. Existing rows are a baseline. Each later
row version starts exactly one Flow, and a trashed row starts none. Edits
made while the Trigger process is stopped arrive after a restart. A 429
pauses for `Retry-After`, and a cursor for another data source records a new
baseline. The UI tests in `ui/` cover the picker's guidance, ID parsing, both
read-only commands, and secret-safe rendering. Live Notion polling and the
picker against a real workspace have not been verified.

`go test -tags=live -run TestLive ./...` exercises every operation against a
real workspace when `NOTION_CONNECTOR_TEST_TOKEN` and
`NOTION_CONNECTOR_TEST_DATA_SOURCE_ID` name an internal connection token and a
disposable data source shared with it. It leaves one created row for manual
cleanup.

## Java package

The [Java package](java/README.md) supports the `search`, `queryDatabase`, and `getPage` Queries and the `createPage` and `updatePageProperties` Mutations.

## Rust package

The [Rust package](rust/README.md) supports all five operations and the `databaseRowChanged` Trigger.
The page read includes typed properties and bounded top-level block rendering
when requested. Both Queries have runnable Flows that verify retry behavior
through a real Dex Worker using recorded Notion API responses.
