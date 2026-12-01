# Google Calendar Connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/google/calendar/go@v0.25.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/google/calendar`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Google Calendar; no live Google account was used. See
> [verification status](../../../docs/verification-status.md) for what is and
> is not verified.

The Google Calendar Connector supplies time as a Flow input. It exposes these
operation-specific Dex Step factories:

- `calendar.NewListEventsStep` lists one page of events on one calendar that
  overlap a bounded window, with recurring events expanded and ordered by start.
- `calendar.NewGetEventStep` reads one event by ID.
- `calendar.NewCreateEventStep` creates one timed or all-day event under a
  stable event ID, optionally with guests and a Google Meet conference.
- `calendar.NewUpdateEventStep` patches the summary, description, start and
  end, or guests of an existing event.
- `calendar.NewQueryFreeBusyStep` returns the busy intervals of 1 to 50
  calendars in a bounded window.

It also exposes one Trigger:

- `eventChanged` delivers each event created, updated, or cancelled on one
  calendar, read through Google Calendar incremental sync. See
  [eventChanged Trigger](#eventchanged-trigger).

## TypeScript package

`@superdurable/connector-google-calendar@0.2.1` implements the same five operations as TypeScript Dex Steps and the `eventChanged` Trigger on the TypeScript poll Trigger kit (`@superdurable/connectors-sdk@0.12.0`). Its sync cursor documents match Go's byte for byte, so Go and TypeScript replicas share a binding's cursor and inbox. Its [package README](typescript/README.md) covers setup, generated OAuth refresh, the runnable meeting lookup, and the runnable [event change example](typescript/examples/event-changed/README.md). Its TypeScript version is independent of this Go connector's version.

| Capability | Kind | Languages |
| --- | --- | --- |
| `listEvents`, `getEvent`, `queryFreeBusy` | Operations | Go, TypeScript, Python, Rust, Java |
| `createEvent`, `updateEvent` | Operations | Go, TypeScript, Python, Rust, Java |
| `eventChanged` | Trigger | Go, TypeScript, Python, Rust, Java |

## Python package

The Python package `dex-connector-google-calendar==0.2.1` implements the same five operations with generated connection and OAuth refresh wiring, and the `eventChanged` Trigger on the Python poll Trigger kit (`dex-connectors-sdk>=0.12.0`). Its sync cursor documents match Go's byte for byte, so Go and Python replicas share a binding's cursor and inbox. Its [runnable event listing example](python/examples/calendar_events/README.md) uses the static `google-calendar-events-reader` connection name and a real Dex Worker, and its [event change example](python/examples/event_changed/README.md) starts one Flow per change from the `calendar-event-changes` binding. Go-recorded provider scenarios cover the Python request and branch behavior. Google consent, Workspace delegated minting against Google, and live Calendar API calls remain unverified for Python.

## Rust package

The Rust package supports all five Calendar operations and the `eventChanged` Trigger through Google OAuth and Workspace domain-wide delegation. Its event IDs and cursor documents follow the Go binding format. [Rust package and runnable Flows](rust/README.md)

## Java package

The Java package supports all five Calendar operations and the `eventChanged` Trigger through Google OAuth and Workspace domain-wide delegation. The Trigger uses the same sync cursor and event identities as Go. [Java package and runnable Flows](java/README.md)

## Scopes

The OAuth grant requests exactly these scopes, each by its canonical URI:

| Scope | Why |
| --- | --- |
| `https://www.googleapis.com/auth/calendar.events` | `listEvents`, `getEvent`, `createEvent`, `updateEvent`, and the `eventChanged` Trigger's `events.list` sync on every calendar the account can read or edit. |
| `https://www.googleapis.com/auth/calendar.events.freebusy` | `queryFreeBusy` on the account's calendars and on colleagues' calendars that share availability. |
| `https://www.googleapis.com/auth/calendar.calendarlist.readonly` | The Studio calendar picker lists the calendars the account subscribes to. |

These are the narrowest scopes that cover the operations. The full
`calendar` scope would also allow sharing changes and deleting calendars.
`calendar.events.owned` would exclude shared team calendars the account can
edit but does not own. `calendar.freebusy` covers only the account's own
availability, so it cannot answer "is this colleague free". The connector
never deletes events or changes calendar settings or sharing.

A refresh or delegated token that reports fewer scopes requires
reauthorization. Google lets a user uncheck individual scopes on the consent
screen, so the authorization guide asks the user to keep every scope checked.

## Authorization

The connector supports two authorization methods:

- `google-oauth` is recommended for personal Google accounts and ordinary
  Workspace users. Dex requests offline access and refreshes the access token
  before it expires.
- `workspace-domain-delegation` is an administrator-only option. It signs a
  service-account assertion for `delegated_user` with the same three scopes and
  mints a delegated access token. `primary` then means that user's primary
  calendar.

The refresh driver uses `sdkgo/oauthtoken`: the refresh-token grant with
`ClientSecretPost`, `RefreshWhenExpiryMissing`, and an RS256 JWT-bearer
assertion from `SignJWTBearerAssertion` for delegation. `invalid_grant`,
`invalid_client`, and `unauthorized_client` require reauthorization. When
Google omits a new refresh token, the prior one is kept. After a 401 the
connector asks once for a refresh, which the project connection performs only
when the stored expiry has passed, and then retries once; otherwise the 401
selects `providerRejected`. There is never a refresh loop.

The driver never owns persistence. The project connection that
`NewProjectConnection` opens admits one refresh per credential generation
across application replicas and stores the complete replacement before the call
uses it. OAuth client secrets, refresh tokens, and service-account keys stay in
encrypted project storage and never enter a Flow.

## Time

Every time the connector accepts is explicit, and every time it returns is
unambiguous. `EventDateTime` keeps Google's native shape, with exactly one of
`date` and `dateTime`:

- A timed boundary sets `dateTime` to RFC 3339 with a `Z` or `±hh:mm` offset,
  such as `2026-02-24T09:00:00-08:00`, and `timeZone` to an IANA name, such as
  `America/Los_Angeles`. The offset fixes the instant; `timeZone` is the zone
  Google displays. `2026-02-24T09:00:00` has no offset and selects `defect`
  instead of being guessed.
- An all-day boundary sets `date` to `YYYY-MM-DD` and no `timeZone`. The end
  date is exclusive, so a one-day event on 24 February ends on `2026-02-25`.

`ValidateEventTimes` applies the rules `createEvent` and `updateEvent` enforce:
both boundaries are the same kind, and the end is a later instant than the
start even when the two offsets differ. IANA names are validated against the
zone database embedded in the connector, so validation does not depend on the
host. `listEvents` and `queryFreeBusy` require both `timeMin` and `timeMax` with
explicit offsets and a window of at most 366 days.

Returned events carry `isAllDay` and an explicit `transparency`: Google omits
the field for busy events, and the connector reports `opaque`.
`EventDateTime.Instant` converts a boundary to a `time.Time`. An all-day date
needs the calendar's zone, which `ListEventsOutput.TimeZone` reports. The
connector never reads a time from a summary or description, so text such as
"Starts 2:00 PM PST" cannot move an event.

## Idempotent writes

`createEvent` writes under a client-supplied event ID: `eventId` when the
application sets one for business-level deduplication, otherwise the Step's
Call ID without dashes. A UUID's hexadecimal digits are valid Google event ID
characters, and the ID is also the Meet conference request ID. Each attempt
first reads that ID:

- an existing event selects `created` with `wasAlreadyCreated: true` and no
  insert;
- a missing ID is inserted; a duplicate-ID `409` reads the event back;
- a deleted event under the ID, or one the connection cannot read, selects
  `conflict`, because Google does not reuse a deleted event's ID.

Because a repeated attempt finds its own event, a lost connection or 5xx after
the insert is retried rather than reported as uncertain, and the operation has
no `uncertain` branch. Google documents that it cannot always detect a
duplicate ID at insert time, and the pre-read narrows that window further. A
new Step execution is a new logical create; set `eventId` to deduplicate across
executions.

`updateEvent` reads the event, returns it with `wasAlreadyApplied: true` when it
already holds every requested value, and otherwise patches only the requested
fields with `If-Match` set to the read ETag. A retry after a lost response
therefore finds its own change and sends no second patch and no second guest
notification. A `412` from a concurrent edit, a transport failure, or a 5xx is
retried from the read. `start` and `end` change together, and a switch between
timed and all-day clears the other form. A cancelled event selects `notFound`.

## Branches

Every operation uses `defect` for invalid local input, connection
configuration, or connector contract violations, before any provider request.
A conclusive Google refusal, a 400, 401, 403, 404, 411, 413, 414, 415, or 422
such as a read-only calendar, uses `providerRejected` with a safe failure that
names only a documented Google reason code. A malformed or oversized response
uses `invalidResponse` on a Query; `createEvent` and `updateEvent` declare
`repeatOnUnknown: safe`, so they retry it and reread the event. `404` and `410`
use `notFound` where the operation declares it. `429`, a `403` with
`rateLimitExceeded` or `userRateLimitExceeded`, `408`, 5xx, and any other
status retry and honor `Retry-After`; a `403` with `quotaExceeded` is terminal.
After an earlier attempt, a `createEvent` 409 whose event cannot be read retries
instead of selecting `conflict`, because the event may be the earlier insert.

`queryFreeBusy` selects `incomplete` when Google reports an error for any
requested calendar, such as `notFound` for a calendar that does not share its
availability. The value still lists every calendar with its busy intervals and
errors. An unwired `incomplete` branch fails the Flow, so an unknown
availability never looks free.

Only the happy-path branch of each operation is required; every other branch is
optional.

## Studio calendar picker

The `calendarPicker` unit lists the calendars from the declared read-only
`listCalendars` command, a `GET` of
`https://www.googleapis.com/calendar/v3/users/me/calendarList` with the
connection's bearer access token injected by Dex Web. It saves the stable
`calendarId` and the display `calendarName`. It lists only calendars the Step's
operation can use: `writer` or `owner` for `createEvent` and `updateEvent`,
`reader` or above for reads and for an `eventChanged` Trigger binding, and any
calendar for `queryFreeBusy`. A manual
calendar ID field remains, because `queryFreeBusy` and shared calendars can use
IDs outside the account's calendar list.

The `ui/` package builds the credential-safe Studio setup bundle published as
`connector-ui.tgz` with the connector release. Dex Web renders every Studio
unit, including a manifest-declared picker, through that bundle, and release
metadata requires the artifact whenever `spec.studio` is declared.

## eventChanged Trigger

`eventChanged` polls one calendar with Google Calendar's
[incremental sync](https://developers.google.com/workspace/calendar/api/guides/sync)
and delivers one `calendar.EventChangedEvent` per changed event. It is built on
the Connector SDK's durable poll Trigger kit
([`sdkgo/pollingtrigger`](../../../sdkgo/README.md#polling-triggers), sdkgo v0.38.0).

- **Baseline.** The first poll of a binding runs a full
  [`events.list`](https://developers.google.com/workspace/calendar/api/v3/reference/events/list)
  sync and keeps only the final `nextSyncToken`. Existing events are never
  delivered.
- **Changes.** Each later poll sends `events.list?syncToken=...` and pages with
  `pageToken`, repeating the same query as Google requires. Every request of a
  sync sends only `maxResults` (250) and the tokens. The filters Google forbids
  with `syncToken` (`timeMin`, `timeMax`, `q`, `orderBy`, `updatedMin`,
  `iCalUID`, extended properties) are never sent. Recurring events are not
  expanded: a series change arrives once, and a changed or cancelled single
  instance arrives as its own event with `recurringEventId` and
  `originalStartTime`.
- **Change kind.** Google reports no change type, so `ChangeKind` is derived.
  `cancelled` is `status: cancelled`, which covers a deleted event and a
  cancelled recurring instance. Google guarantees only `id` on a deleted event,
  and also `recurringEventId` and `originalStartTime` on a cancelled instance.
  `created` means Google's `updated` time is within one second of `created`.
  Every other change is `updated`, including an event created and edited again
  before the next poll read it.
- **Expired token.** A `410 Gone` means Google invalidated the sync token. The
  binding runs a new full sync, records a new baseline, and logs a WARN
  `poll cursor invalid; reseeding` record. Changes between the last poll and
  the new baseline are not delivered.
- **Rate limits.** A 429, or a 403 with `rateLimitExceeded`,
  `userRateLimitExceeded`, `quotaExceeded`, or `dailyLimitExceeded`, pauses
  every binding of the connection for `Retry-After` (seconds or an HTTP date),
  or backs off exponentially without it. Other failures back off
  per binding. None of them moves the cursor.
- **Delivery.** Delivery is at least once. The Trigger event ID is a hash of
  the calendar, event ID, ETag, `updated`, and status, so a refetch yields the
  same ID and a Flow target keyed by it starts one Flow per change.
- **Poll interval.** The connection's `pollInterval` setting is the delay
  between polls, at least 5 seconds. Every poll uses Calendar API quota.

`calendar.NewProjectEventTriggerRunner` is the durable path. It loads each
binding's saved calendar, records every change in the binding's project Trigger
inbox, and commits the sync token in the binding's project poll cursor only
after that, so a restarted or replaced replica neither misses nor repeats a
change. From
[`examples/event-changed/main.go`](go/examples/event-changed/main.go):

```go
triggerRunner, err := calendar.NewProjectEventTriggerRunner(project, eventchanged.ConnectionName, calendar.ProjectEventTriggerRunnerConfig{
	EventChangedRoutes: []calendar.ProjectEventChangedTriggerRoute{{
		BindingName: eventchanged.EventChangedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, eventchanged.AcceptEveryEventChange, eventchanged.ResolveFlowID,
			eventchanged.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, calendar.WithLogger(logger))
```

`calendar.NewEventTriggerRunner` takes the targets and cursor stores directly.
A route without a cursor store keeps the sync token in memory. The generated
`calendar.NewEventChangedTrigger` factory always does, because it receives no
project storage. Such a binding records a new baseline on every process start,
so changes made while the process is stopped are lost. Use them only for tests
and demonstrations.

Under `dexcli dev`, the Dex Web connections file keeps Trigger inboxes on disk,
but the poll cursor stays in process memory. A restarted local Worker therefore
records a new baseline. Hosted project storage keeps both.

The binding configuration is `calendar.EventChangedTriggerConfiguration`: the
`calendarPicker` unit saves `calendarId` and `calendarName`. A blank or unsaved
binding watches the authorized account's `primary` calendar. Changing the
calendar of a binding that already polled makes its next poll record a new
baseline for the new calendar. Restart the Worker after saving.

This release polls. Google Calendar
[push notifications](https://developers.google.com/workspace/calendar/api/guides/push)
(`events.watch`) need a public HTTPS endpoint and channel renewal, so they are
not implemented yet.

## Project connection

Load the project configuration once at application startup and open the
connection by the name its operations use, as
[`examples/schedule-meeting/main.go`](go/examples/schedule-meeting/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := calendar.NewProjectConnection(project, schedulemeeting.ConnectionName)
```

`projectconfig.LoadFromEnvironment` reads the `DEX_PROJECT_*` configuration
that Dex Web or Superverse Studio writes; see
[`sdkgo/projectconfig`](../../../sdkgo/projectconfig/README.md#application-loading).
Set the same `ConnectionName` beside the typed `Connection` in each operation:
a Step whose `ConnectionName` is empty or differs from its connection's name
panics at construction.

## Test with calendarmock

The generated `calendarmock` package answers every operation's required branch
by default. Pass its typed connection to the example Flow to test without
Google credentials:

```go
mock := calendarmock.New(t, ConnectionName)
flow, harness := newScheduleMeetingHarnessWithConnection(t, mock.Connection(), CalendarSelection{})
```

This snippet comes from
[`workflow_mock_integration_test.go`](go/examples/schedule-meeting/flow/workflow_mock_integration_test.go).
The event-list default has three ordered pages, including a repeated event and
a transparent event. The example follows every page and schedules the meeting
after confirming no opaque event blocks the slot. A separate test scripts the
named `busyMeetingWindow` case to verify that a conflicting event leaves the
hold uninvited. Other named cases cover missing or inaccessible events, a
stable-ID conflict, and incomplete free/busy information.

The defaults answer one meeting: calendar `primary`, 2026-02-20 14:00 to 15:00
in `America/Los_Angeles`, with guests `priya@meridian.example.com` and
`alice@example.com`. The example's read-back check compares the stored start
and end from `getEvent` with the request, so a Flow for another meeting time
fails on that default. The `createEvent` default holds the same times, and the
`updateEvent` default returns those two guests whatever the request names. The
`listEvents` default contains the hold `meetinghold0001`, which the Flow skips
by ID, so scripting `createEvent` and `getEvent` with another hold ID for the
same window makes the listing report `meetinghold0001` as an unexpected
conflict. Script these operations, `listEvents` included, for any other
meeting with `Respond` or `When`, as described in
[`sdkgo/connectormock`](../../../sdkgo/README.md#connector-mocks).

## Example

[`examples/schedule-meeting`](go/examples/schedule-meeting) is a runnable Dex Web
**Start Flow** example that uses all five operations: it checks free/busy,
places an uninvited hold, reads it back, lists the window for a double booking,
and only then invites the attendees.

[`examples/event-changed`](go/examples/event-changed) is a runnable Trigger
example: the `eventChanged` binding starts one `GoogleCalendarEventChange`
Flow per change, which reads a created or updated event back with
`calendar.NewGetEventStep` and records it.

## Verification

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
npm ci --prefix ui
npm test --prefix ui
npm run build --prefix ui
```

With the latest Dex development server running, the example owns its real
Worker, retry, persistence, and transition coverage:

```bash
GOWORK=off go test -tags=integration ./... -count=1 -v
```
