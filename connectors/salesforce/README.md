# Salesforce Connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/salesforce/go@v0.26.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/salesforce`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Salesforce; no live Salesforce org was used. See
> [verification status](../../docs/verification-status.md) for what is and
> is not verified.

The Salesforce Connector reads and writes Salesforce CRM records through the
REST API. It is the system of record in most processes, so it favors lookup
fidelity and writes that are safe to retry. It exposes operation-specific Dex
Step factories:

- `salesforce.NewQueryRecordsStep` runs one SOQL statement whose values are
  typed bind values and returns one bounded page plus a page cursor.
- `salesforce.NewGetRecordStep` reads the chosen fields of one record by
  sObject type and ID.
- `salesforce.NewUpsertRecordByExternalIDStep` creates or updates one record
  keyed by an External ID field value, which is the create a retried Step needs.
- `salesforce.NewUpdateRecordStep` updates the named fields of one record by ID.
- `salesforce.NewCreateRecordStep` creates one record without requiring an External ID field. It bounds ambiguous POST retries to three possible sends and selects `uncertain` when the outcome cannot be confirmed.
- `salesforce.NewDeleteRecordStep` deletes one record by ID. Repeating the request converges on absence.

Python and TypeScript v0.3.0 also provide create and delete Steps. The create Step retries a proved pre-send connection failure without consuming a send, and it reads back a checkpointed Salesforce ID before considering another create. The [Python Contact example](python/examples/record_lookup/README.md#create-and-delete-a-disposable-contact) and [TypeScript Contact example](typescript/examples/record-lookup/README.md#create-and-delete-a-disposable-contact) run both operations.

The `recordModifiedPolled` Trigger starts a Flow for each record of one object
that is created or modified, read by polling SOQL with a durable cursor. See
[Polling Trigger: recordModifiedPolled](#polling-trigger-recordmodifiedpolled).

Every request uses REST API `v62.0` unless the connection overrides
`apiVersion`, and runs with the object, field, and sharing access of the
authorized user. Change Data Capture and
Platform Event Triggers need a Pub/Sub API streaming design that is still open.

## Mocks

`salesforcemock.New` returns a typed connection. The write and read defaults describe Contact `003RM000001AbcdYAC`: an
update links external ID `ERP-88213` and title `CTO`, an upsert updates the
same Contact, and a read returns those fields. The query default models a
broad Contact query without LIMIT: 401 distinct records over three pages at
the default 200-record batch size, with full `nextRecordsUrl` cursors. The
example scripts its `LIMIT 5` email lookup as one matching Contact. Script
different contacts or values. Named cases cover missing records, invalid SOQL,
duplicate external IDs, rejected fields, and denied access.

The [runnable mock integration test](go/examples/record-sync/flow/workflow_mock_integration_test.go)
scripts the one-page lookup and uses the other defaults on a real Dex Worker:

```go
mock := salesforcemock.New(t, ConnectionName)
mock.QueryRecords().Respond(salesforcemock.QueryRecordsFound(salesforce.QueryRecordsOutput{
	Records: []salesforce.Record{{
		Type: "Contact", ID: "003RM000001AbcdYAC",
		Fields: map[string]json.RawMessage{
			"Id": json.RawMessage(`"003RM000001AbcdYAC"`), "ERP_Id__c": json.RawMessage(`null`),
		},
	}},
	TotalSize: 1, IsDone: true,
}, nil))
flow, harness := newSalesforceIntegrationHarnessForConnection(t, mock.Connection())
harness.startWorker(t)
ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
defer cancel()
input := Input{MatchValue: "priya@meridian.example.com", ExternalID: "ERP-88213", Fields: map[string]string{"Title": "CTO"}}
run := runRecordSync(t, ctx, harness.client, flow, fmt.Sprintf("salesforce-mock-%d", time.Now().UnixNano()), input)
require.Equal(t, dex.FlowCompleted, run.status, run.errorMessage)
```

## Authorization

A connection selects one method:

| Method | Login host | Use it for |
| --- | --- | --- |
| `salesforce-oauth` (recommended) | `login.salesforce.com` | Production and Developer Edition orgs |
| `salesforce-sandbox-oauth` | `test.salesforce.com` | Sandboxes |
| `salesforce-jwt-bearer` | `login.salesforce.com` or `test.salesforce.com` | A pre-authorized integration user without interactive consent |

Production and sandbox are separate methods because Dex Web runs the OAuth web
server flow against fixed endpoints in the manifest, and a sandbox
authorization code can only be exchanged at the sandbox login host. Both hosts
sign in users of any org, so a My Domain URL is never entered. An org whose
administrator blocks login from `login.salesforce.com` or `test.salesforce.com`
cannot use the OAuth methods in this release.

Both OAuth methods request exactly `api` and `refresh_token`, with PKCE.
`api` allows REST calls and `refresh_token` returns the refresh token that keeps
a connection working. The guide in `connector.yaml` walks through an External
Client App: Callback URL, the two scopes, PKCE, the refresh-token policy, and
the consumer key and secret.

Salesforce's token response has no `expires_in` and carries the org's
`instance_url`, which is the base URL of every REST call. `CredentialRefreshDriver`
delegates the exchange to `sdkgo/oauthtoken` with `ClientSecretPost` at the
method's login host, `AcceptsMissingExpiresIn`, and `RetainedResponseFields`
set to `instance_url`:

- Dex Web maps `access_token`, `refresh_token`, and `instance_url` from the
  authorization response. A session without an access token or instance URL,
  such as a new `salesforce-jwt-bearer` connection, is refreshed before its
  first call, which fills both in.
- A session without a recorded expiry, such as the one saved at
  authorization, is kept (`KeepWhenExpiryMissing`). After a refresh the driver
  records a nominal two-hour expiry, Salesforce's default session timeout, and
  the session is refreshed within five minutes of it; a longer org timeout only
  refreshes early.
- After a 401 `INVALID_SESSION_ID` the connector asks once for a refresh.
  Project storage refreshes only when the recorded expiry has passed, and the
  connector then resends once; otherwise, or after a second rejection, the call
  selects `providerRejected`. It never loops. Salesforce rejects a request with
  401 before applying it, so resending a write is safe. A session that
  Salesforce ends before its recorded expiry, because the org timeout is
  shorter than two hours, therefore keeps selecting `providerRejected` until it
  is within five minutes of that expiry; a session without a recorded expiry
  keeps selecting it until the connection is authorized again.
- `invalid_grant`, `invalid_client`, `invalid_client_id`,
  `invalid_client_credentials`, `unauthorized_client`, `unsupported_grant_type`,
  `inactive_user`, `inactive_org`, and a session without the `api` or `full`
  scope require reauthorization. Every Step then selects `providerRejected`
  without calling Salesforce. A token endpoint 5xx and `rate_limit_exceeded`
  stay retryable.
- A new refresh token is stored only when the app rotates refresh tokens;
  otherwise the prior one is kept.

`salesforce-jwt-bearer` signs an RS256 assertion with the saved private key:
`iss` is the consumer key, `sub` the username, `aud` the login host, and `exp`
two minutes after `iat`. It has no `scope` claim, because Salesforce takes the
scopes from the app. The response has no refresh token, so every refresh mints
a new session with a new assertion.

The driver never owns persistence. Project storage keeps the credentials, and
each refreshed session replaces them atomically there.

Dex Web or Superverse Studio saves the connection in the project configuration.
Name the factory connection and open the same name at application startup, as
[`examples/record-sync/main.go`](go/examples/record-sync/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := salesforce.NewProjectConnection(project, recordsync.ConnectionName)
```

`LoadFromEnvironment` reads the `DEX_PROJECT_*` environment described in
[project configuration](../../sdkgo/projectconfig/README.md).

## Querying with bound values

`queryRecords` takes one SOQL statement with `:name` placeholders, the Apex
bind syntax Salesforce developers already know, and a map of typed values:

```go
// MapToQueryRecordsInput binds the configured names as identifiers and the match value as a string literal.
func (flow *Flow) MapToQueryRecordsInput(input Input) salesforce.QueryRecordsInput {
	return salesforce.QueryRecordsInput{SOQL: matchQuery, Bindings: map[string]salesforce.SOQLValue{
		"externalIdField": salesforce.SOQLIdentifier(flow.configuration.ExternalIDField),
		"sObjectType":     salesforce.SOQLIdentifier(flow.configuration.SObjectType),
		"matchField":      salesforce.SOQLIdentifier(flow.configuration.MatchField),
		"matchValue":      salesforce.SOQLString(input.MatchValue),
	}}
}
```

The REST API has no server-side bind parameters, so the connector renders each
value as an escaped SOQL literal. We chose bindings over a typed filter input
because SOQL is the vendor-native query language that CRM processes use as
often as simple search: a filter structure would give up relationship fields,
aggregates, `ORDER BY`, and date literals such as `LAST_N_DAYS:30`. Bindings keep
all of SOQL while making string concatenation unnecessary:

- `SOQLString`, `SOQLStringList` (for `IN`), `SOQLNumber` (a decimal written as
  text, so currency keeps its digits), `SOQLBoolean`, `SOQLNull`, `SOQLDate`,
  and `SOQLDateTime` render literals. Quotes, backslashes, and line breaks are
  escaped, so bound text never leaves its literal.
- `SOQLLikeContains` and `SOQLLikeStartsWith` build `LIKE` patterns in which
  `%` and `_` in the text match themselves.
- `SOQLIdentifier` binds a configured object or field API name, or a dotted
  relationship path, after checking that it contains only letters, digits,
  underscores, and dots.
- A placeholder inside a string literal is left alone. A placeholder without a
  binding, a binding without a placeholder, an invalid value, or a statement
  longer than one REST request selects `defect` before any request, and the
  Failure never repeats the value.

Each page asks for `batchSize` records through `Sforce-Query-Options`, 200 by
default (Salesforce's minimum) and up to 2,000. Salesforce treats it as a hint,
so `maxResponseBytes` also bounds every page; an oversized page selects
`invalidResponse`. When `isDone` is false, pass `nextRecordsCursor` back as the
next input's cursor. Salesforce expires an unused cursor after about 15
minutes, which selects `queryRejected` with `INVALID_QUERY_LOCATOR`. A cursor is
accepted only in the `nextRecordsUrl` form for the connection's API version.

`found` means the page has records, more pages remain, or an aggregate such as
`SELECT COUNT() FROM Contact` counted rows. `notFound` means the query matched
nothing, so an empty lookup is never a silent success. Records keep each field's
exact JSON value; `Record.StringField` and `Record.DecodeField` read one field.

## Reading a record

`getRecord` reads 1 to 200 fields of one record, which keeps Results small and
avoids fields the user cannot see. It selects `notFound` for `NOT_FOUND` and
`ENTITY_IS_DELETED`. Salesforce reports an unknown sObject type with the same
404, so `notFound` also covers a misspelled type. An unknown field selects
`providerRejected` with `INVALID_FIELD`. Relationship paths belong in
`queryRecords`.

## Creating without duplicates: upsert by external ID

`upsertRecordByExternalId` sends `PATCH /sobjects/{type}/{externalIdField}/{value}`.
Salesforce creates the record when no record carries the value and updates it
when exactly one does, and the Result reports `isCreated`. Repeating the same
input therefore converges on one record, so the connector retries every
ambiguous outcome instead of declaring it uncertain: a timeout, a dropped
connection, a 5xx, or an unreadable success returns Retry, and the next attempt
updates the record the first attempt created.

- Mark the field both External ID and Unique. A Worker failure or retry can
  repeat one Step's upsert. The unique field lets a later attempt update the
  first record. Without Unique, concurrent requests can create two records,
  and later upserts select `multipleMatches`.
- `multipleMatches` (HTTP 300) lists the record IDs that share the value and
  changes nothing.
- Salesforce runs triggers, flows, and validation again on every repeat, so a
  side effect those automations perform is repeated too.
- The request body cannot set `Id` or the external ID field, which the path
  already names. A value containing `/` is path-escaped; whether every org
  accepts it has not been verified.

`TestRecordSyncSlowUpsertSentTwiceKeepsOneRecordWithRealDex` proves the
behavior on a real Dex Server: an upsert retried after Worker loss and the fake
provider, which serializes writes like a unique index, ends with one record.

## Updating a record

`updateRecord` sends `PATCH /sobjects/{type}/{id}` with at least one field;
fields it does not name keep their values and JSON `null` clears one. Setting
the same values again leaves the record in the same state, so a lost response,
timeout, or 5xx returns Retry, and there is no `uncertain` branch. Automations
run again on a repeat. This release has no conditional update: an
`If-Unmodified-Since` check would report a false conflict when a retry follows
an attempt that already applied, so stale-write protection needs its own
design.

## Branches and Salesforce errors

Salesforce reports errors as an array of `errorCode`, `message`, and `fields`.
The connector keeps the codes and field API names in `ProviderError` values on
the write Results, and names the first code in the Failure message. It never
keeps the message text, which can repeat record values.

| Salesforce response | Result |
| --- | --- |
| `REQUEST_LIMIT_EXCEEDED`, 429 | Retry, as a rate limit |
| `UNABLE_TO_LOCK_ROW` | Retry, as a conflict |
| `SERVER_UNAVAILABLE`, 5xx, transport failure | Retry |
| `DUPLICATE_VALUE` on upsert | Retry, as a concurrent attempt |
| 401, `INVALID_SESSION_ID`, after one refresh and resend only when the stored session has expired | `providerRejected` (authentication) |
| `INSUFFICIENT_ACCESS`, `INSUFFICIENT_ACCESS_OR_READONLY`, `API_DISABLED_FOR_ORG`, 403 | `providerRejected` (authorization) |
| `NOT_FOUND`, `ENTITY_IS_DELETED`, 404 | `notFound` on `getRecord` and `updateRecord`; `providerRejected` on `queryRecords` and upsert, where it means an unknown path, object, or external ID field |
| Other 400, 422, such as `MALFORMED_QUERY`, `INVALID_FIELD`, `REQUIRED_FIELD_MISSING`, `FIELD_CUSTOM_VALIDATION_EXCEPTION`, `DUPLICATES_DETECTED`, `ENTITY_IS_LOCKED`, and 409 or 412 on a read | `queryRejected`, `recordRejected`, or `providerRejected` on `getRecord` |
| A write's 409, 412, 3xx other than the upsert's 300 (including a 300 to `updateRecord`, which Salesforce defines only for external ID paths), or a 4xx other than 400, 401, 403, 404, 411, 413, 414, 415, and 422 | Retry, because both writes are repeat-safe (`repeatOnUnknown: safe`) |

`REQUEST_LIMIT_EXCEEDED` covers both the concurrent long-request limit, which
clears in seconds, and the org's 24-hour API allocation, which does not; the
second may exhaust the remaining one-hour default retry budget and fail the Step. Applications
that expect to reach the daily allocation can widen the window with
`StepOptionsOverride` or add `ProceedToOnExecuteFailure`. Invalid input,
unusable credentials, and an absent, unselected, or broker-refused connection
select `defect` before any request; any other credential read failure
Retries. Only each
operation's happy-path branch is required; every other branch is optional and
fails the Flow when unwired.

## Polling Trigger: recordModifiedPolled

`recordModifiedPolled` watches one object, such as Opportunity or
`Invoice__c`, through the REST query resource
(`GET /services/data/vNN.0/query`) with the connection's existing `api`
scope. Each poll sends

```text
SELECT Id, CreatedDate, LastModifiedDate, SystemModstamp, <fields> FROM <object>
WHERE SystemModstamp <= <horizon>
  AND (SystemModstamp > <cursor stamp> OR (SystemModstamp = <cursor stamp> AND Id > '<cursor id>'))
ORDER BY SystemModstamp ASC, Id ASC LIMIT <pollPageSize>
```

and delivers each returned record as one `RecordModifiedEvent`: the object, the
record ID, the record with the system fields and the binding's extra fields,
its `SystemModstamp`, and a derived `changeKind`. `created` means
`LastModifiedDate` still equals `CreatedDate`; everything else is `updated`,
including system changes such as roll-up summary recalculations, which move
`SystemModstamp` but not `LastModifiedDate`.

- **Durable cursor.** The cursor is the `(SystemModstamp, Id)` of the last
  delivered record, kept by the Connector SDK poll Trigger kit in the binding's
  project poll cursor and committed only after the binding's Trigger inbox
  recorded every change before it. `Id` breaks ties, so a bulk load of
  thousands of records stamped in the same second pages through in
  `pollPageSize` steps without repeating or skipping one.
- **Baseline.** The first poll records the newest existing record as the
  cursor and delivers nothing. Changing the binding's object makes the stored
  cursor invalid, and the next poll records a new baseline with a WARN record;
  changing only the field list keeps the cursor.
- **Settle delay.** A poll never reads records stamped within the last 15
  seconds, so a transaction that commits shortly after its stamp is not
  skipped. The 15 seconds count on the earlier of the Worker's clock and
  Salesforce's clock, read from each response's `Date` header, so a Worker
  clock running ahead of Salesforce cannot shorten them. Flows start 15
  seconds to one `pollInterval` after a change. A transaction that commits
  more than 15 seconds after it stamped a record, such as a long Bulk API
  batch, can commit behind the cursor, and that change is not delivered until
  the record changes again.
- **At least once.** A record changed several times between polls arrives once,
  in its latest state. Each event ID is a hash of the object, record ID, and
  `SystemModstamp`, so a refetch after a crash yields the same Flow ID.
- **Limits.** Every poll costs one request from the org's 24-hour API
  allocation, plus one per extra page while a backlog remains, at most ten per
  poll. `REQUEST_LIMIT_EXCEEDED` or 429 pauses every binding of the connection
  for `Retry-After`, or backs off exponentially to 15 minutes without it. Other
  failures, such as `INVALID_TYPE` for an object the user cannot read, back
  off per binding.
- **Not delivered.** Deleted records, and records the authorized user cannot
  see through sharing, are never delivered. SOQL dateTime literals have
  whole-second precision, so a page whose `SystemModstamp` carries nonzero
  milliseconds fails the poll rather than risk a loop.

The connection fields `pollInterval` (at least 5s) and `pollPageSize` (1 to
500) tune the loop. The runnable example wires the Trigger to a Dex Flow with
the project's durable inbox and cursor:

```go
triggerRunner, err := salesforce.NewProjectRecordTriggerRunner(project, recordchanges.ConnectionName, salesforce.ProjectRecordTriggerRunnerConfig{
	RecordModifiedPolledRoutes: []salesforce.ProjectRecordModifiedPolledTriggerRoute{{
		BindingName: recordchanges.RecordModifiedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, recordchanges.AcceptEveryRecordChange, recordchanges.ResolveFlowID,
			recordchanges.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, salesforce.WithLogger(logger))
```

The Python package implements the same Trigger from `0.2.0` as
`new_project_record_trigger_runner`; see the [Python README](python/README.md).

`NewRecordTriggerRunner` takes explicit routes, cursors, and targets instead,
and the generated `NewRecordModifiedPolledTrigger` keeps its cursor in memory,
so it records a new baseline on every start.

The TypeScript package implements the same Trigger from `0.2.0` as
`newProjectRecordTriggerRunner`; see the [TypeScript README](typescript/README.md).

## Studio units

The manifest declares three configuration units and no Studio command:

- `sObjectPicker` stores an object API name. It lists standard CRM objects and
  accepts a custom object's API name from Setup > Object Manager.
- `fieldNameInput` stores one validated field API name, such as an External ID
  field.
- `fieldNamesInput` stores up to 50 validated field API names that a
  `recordModifiedPolled` binding reads with each record.

Studio commands only reach fixed HTTPS hosts, while every org answers on its
own instance URL, so the units cannot list an org's objects or fields with
describeGlobal. Listing needs a Studio command whose host comes from the
connection's `instance_url`. The `ui/` package builds the credential-safe
bundle published as `connector-ui.tgz`, rendering the connection status and
these units from the shared `@superdurable/dex-connectors-react` components.

## Example

[`examples/record-sync`](go/examples/record-sync) is a runnable Dex Web
**Start Flow** example that matches a record by a field value, links the one
match to an external ID or creates the record by that ID, and reads it back.

[`examples/record-changes`](go/examples/record-changes) is started by the
`recordModifiedPolled` Trigger: each created or modified record starts one
Flow, which reads the record back, or records that it was deleted first.

The [Python record changes](python/examples/record_changes) example ports
`record-changes` to the Python package, which implements `recordModifiedPolled`
from `dex-connector-salesforce==0.2.1` with cursor documents and event IDs
that match Go's byte for byte. Its real Dex integration tests cover the
baseline, one Flow per change, `Id` paging of a bulk load, a
`REQUEST_LIMIT_EXCEEDED` pause, a record deleted before the read-back, restart
recovery, and a changed object. Live Salesforce polling has not been verified
for the Python port.

The [Python record lookup](python/examples/record_lookup) is a runnable Dex Worker
using the static `salesforce-crm` connection. Its real Dex integration test
checks a successful `getRecord` and the unwired `notFound` branch against an
inert local Salesforce HTTP fake. The authorization form and `getRecord`
configuration UI use the manifest guidance above; no additional fields appear
in this example. Live Salesforce OAuth consent, JWT bearer authorization, and
org API access have not been verified for the Python port.

## Verification

### TypeScript port

The TypeScript package `@superdurable/connector-salesforce@0.3.0` implements
all six operations and the `recordModifiedPolled` Trigger through the
Connector SDK 0.12.0 and uses generated Salesforce OAuth and JWT bearer refresh
declarations. Its Trigger cursor documents and event IDs match Go's byte for
byte, and the [`examples/record-changes`](typescript/examples/record-changes)
example starts one Flow per changed record; its real Dex integration tests
cover the baseline, `Id` paging of a bulk load, a `REQUEST_LIMIT_EXCEEDED`
pause, a record deleted before the read-back, restart recovery, and a changed
object. Live Salesforce polling remains unverified. The runnable
[`examples/record-lookup`](typescript/examples/record-lookup) Flow reads a
Contact using the static `salesforce-crm` connection. Its integration test
starts `dexcli dev`, runs a real Dex Worker and Client, and uses an inert local
Salesforce HTTP fake for the provider boundary. Live Salesforce OAuth consent,
JWT bearer authorization, and org API access remain unverified.

```bash
npm ci --prefix connectors/salesforce/typescript
npm run check --prefix connectors/salesforce/typescript
npm run test:integration --prefix connectors/salesforce/typescript
```

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
npm ci --prefix ui
npm test --prefix ui
npm run build --prefix ui
```

With the latest Dex development server running, the same module owns its real
Worker, retry, persistence, and transition coverage:

```bash
GOWORK=off go test -tags=integration ./... -count=1 -v
```
