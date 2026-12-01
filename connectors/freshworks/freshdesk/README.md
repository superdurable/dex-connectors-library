# Freshdesk Connector

The [Rust package](rust/README.md) supports all five ticket operations and the
`ticketChanged` polling trigger. The [Java package](java/README.md) supports
ticket lookup and filtered search.

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/freshworks/freshdesk/go@v0.24.1`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/freshworks/freshdesk`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Freshdesk; no live Freshdesk account was used. See
> [verification status](../../../docs/verification-status.md) for what is and
> is not verified.

The TypeScript package `@superdurable/connector-freshdesk` v0.2.1 is also available at
[`typescript/`](typescript/README.md). It implements all five ticket operations and,
from 0.2.0, the [`ticketChanged`](#ticketchanged-trigger) poll Trigger at parity with
Go, sharing its cursor documents byte for byte. It has Go-recorded conformance,
Go-recorded ticket-list cursors, a runnable
[search example](typescript/examples/search-tickets/README.md), and a
[ticket change example](typescript/examples/ticket-changed/README.md) whose real Dex
integration tests poll a stateful ticket-list fake. Its live Freshdesk behavior has
not been verified.

The Python package `dex-connector-freshworks-freshdesk` v0.2.1 is available at
[`python/`](python/README.md). It implements all five ticket operations and, from
0.2.0, the [`ticketChanged`](#ticketchanged-trigger) poll Trigger at parity with Go,
sharing its cursor documents byte for byte. It includes a runnable
[search Flow](python/examples/search_tickets/README.md) and a
[ticket change Flow](python/examples/ticket_changed/README.md). Its provider
requests replay the Go conformance fixtures, its ticket-list fetches replay
Go-recorded cursors, and both examples passed through a real local Dex Worker and
Client, the search with the generated mock and the ticket change Flow against a
stateful ticket-list fake. Live Freshdesk API behavior and the Dex Web
authorization form remain unverified for Python.

The Freshdesk Connector reads and writes Freshdesk tickets from Dex Flows
through Freshdesk API v2. It exposes these operation-specific Dex Step
factories:

| Operation | Kind | Durability | Happy branch | Other branches |
| --- | --- | --- | --- | --- |
| `freshdesk.NewSearchTicketsStep` | Query | async | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `freshdesk.NewGetTicketStep` | Query | async | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `freshdesk.NewCreateTicketStep` | Mutation | sync | `created` | `providerRejected`, `uncertain`, `defect` |
| `freshdesk.NewUpdateTicketStep` | Mutation | async | `updated` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `freshdesk.NewAddNoteStep` | Mutation | sync | `added` | `notFound`, `providerRejected`, `uncertain`, `defect` |

Only the happy-path branch of each operation is required; every other branch
is optional, and an unwired optional branch fails the Flow. Every operation
uses a 30-second Execute timeout. Reads and `updateTicket` use the one-hour default retry budget; `createTicket` and `addNote` keep five attempts within five minutes.
`createTicket` and `addNote` use sync durability because Freshdesk has no
idempotency key; see [Duplicate safety](#duplicate-safety).

It also exposes one poll Trigger, [`ticketChanged`](#ticketchanged-trigger),
which starts a Flow for every ticket created or updated in the helpdesk. This
release has no Studio pickers and no webhook Trigger; see
[Not in this release](#not-in-this-release).

## Freshdesk setup

A connection needs two values:

- **domain**, non-secret configuration: the `acme` in
  `https://acme.freshdesk.com`. Every request goes to
  `https://{domain}.freshdesk.com/api/v2`. Freshdesk serves its API only on
  freshdesk.com domains, so a custom support domain does not work.
- **api_key**, a secret credential field: the API key of the agent the
  connector acts as. Tickets, notes, and replies it writes are authored by
  that agent, and the agent's role limits what it can read and change.

The agent signs in to the helpdesk, selects the profile picture at the top
right, chooses **Profile Settings**, then **View API key**, and completes the
captcha, as Freshdesk's
[API key article](https://support.freshdesk.com/support/solutions/articles/215517)
describes. Freshdesk shows the key only to a verified agent, and the Sprout
and Free plans have no API access. The connector authenticates with HTTP Basic,
the key as the user name and `X` as the password, as Freshdesk's API
documentation specifies. Resetting the key in Freshdesk revokes it and
disconnects every app that uses it.

Credentials are reread before every provider call, so replacing a key in Dex
Web takes effect without a restart. The domain, response limit, and
`pollInterval` are startup configuration.

## Project configuration

Name the factory connection and open the same name from the project
configuration at application startup, as
[`examples/triage-issue/main.go`](go/examples/triage-issue/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := freshdesk.NewProjectConnection(project, triageissue.ConnectionName, connectionOptions()...)
```

Dex Web or Superverse Studio writes that configuration, and the application
reads it through the `DEX_PROJECT_*` environment described in
[project configuration loading](../../../sdkgo/projectconfig/README.md#application-loading).
The stored credential holds exactly `api_key`; the connector resolves it for
every call and rejects anything else without repeating the value.

## Statuses, priorities, and sources

The connector takes and returns Freshdesk's own integers and never maps them to
another vocabulary. A Flow that needs words maps them itself, in the open; the
example's `DescribeTicketPriority` shows both, such as `High (3)`.

| Freshdesk status | Value | Go constant |
| --- | --- | --- |
| Open | 2 | `TicketStatusOpen` |
| Pending | 3 | `TicketStatusPending` |
| Resolved | 4 | `TicketStatusResolved` |
| Closed | 5 | `TicketStatusClosed` |
| Waiting on Customer (custom) | 6 | `TicketStatusWaitingOnCustomer` |
| Waiting on Third Party (custom) | 7 | `TicketStatusWaitingOnThirdParty` |

Freshdesk fixes 2 through 5, which cannot be deleted
(`freshdesk.FixedTicketStatuses()`). Statuses 6 and 7 are custom statuses that
Freshdesk's API documentation shows in its ticket-field sample and in its "all
unresolved tickets" filter, `status:2 OR status:3 OR status:6 OR status:7`; an
account may lack them, rename them, or add more under **Admin > Workflows >
Ticket Fields**. The account's own list is the `choices` of the
`default_status` field from `GET /api/v2/ticket_fields`. Inputs therefore
accept any status from 2 up and let Freshdesk reject an unknown one as
`providerRejected`, and Results pass through every value Freshdesk returns.

| Freshdesk priority | Value | Go constant |
| --- | --- | --- |
| Low | 1 | `TicketPriorityLow` |
| Medium | 2 | `TicketPriorityMedium` |
| High | 3 | `TicketPriorityHigh` |
| Urgent | 4 | `TicketPriorityUrgent` |

Priorities are built in and cannot be edited, so inputs accept only 1 to 4
(`freshdesk.TicketPriorities()`). A ticket's `source` uses Freshdesk's values:
1 Email, 2 Portal, 3 Phone, 7 Chat, 9 Feedback Widget, 10 Outbound Email. A
conversation's `source` is 0 for a reply and 2 for a note.

## Operations

### searchTickets

`searchTickets` builds one Freshdesk filter query from typed filters and reads
one page of `GET /api/v2/search/tickets?query="..."`:

- `statuses`: any of the given statuses (`(status:2 OR status:3)`).
- `priorities`: any of the given priorities (`priority:4`).
- `tags`: any of the given tags (`tag:'billing'`).
- `updatedSinceDate`: a UTC calendar date written `YYYY-MM-DD`
  (`updated_at:>'2026-01-21'`, which Freshdesk documents as greater than or
  equal). Freshdesk's filter query compares dates, not instants.
- `requesterEmail`: the requester's email address. Freshdesk's filter query
  has no requester field, so the connector first reads
  `GET /api/v2/contacts?email=...`, then keeps only that contact's tickets
  from the page. A customer without a contact returns an empty page without
  searching.

At least one of `statuses`, `priorities`, `tags`, or `updatedSinceDate` is
required. `BuildTicketFilterQuery` returns the query for review. Freshdesk's
documented limits shape every page:

- a page holds at most 30 tickets (`SearchPageSize`) and `page` is 1 to 10
  (`MaxSearchPage`), so a search reaches at most 300 tickets; `nextPage` is
  zero after page 10 even when `totalMatched` is larger;
- the query, with its enclosing double quotes, is at most 512 characters
  (`MaxFilterQueryLength`);
- `totalMatched` is Freshdesk's `total`, counted before the `requesterEmail`
  filter, so a page can hold fewer than 30 tickets, even none, while
  `nextPage` is set. Combine `requesterEmail` with narrowing filters such as an
  issue tag;
- archived tickets are excluded, and Freshdesk indexes changes within a few
  minutes, so search is not a duplicate check immediately after a write;
- search pages omit descriptions, and Freshdesk's documented search results
  carry no tags, so read the ticket before relying on its tags.

Tags must be 1 to 64 letters, digits, spaces, and `_ . / + -`, so a tag can
never change the query.

### getTicket

`getTicket` reads `GET /api/v2/tickets/{id}?include=requester`, then the first
conversations with `GET /api/v2/tickets/{id}/conversations?per_page={limit}&page=1`.
`conversationLimit` is 1 to 20, 10 by default. Conversations are oldest first,
the order Freshdesk documents for embedded conversations, replies and notes
alike with `isPrivate` set, and `hasMoreConversations` reports Freshdesk's
`Link: rel="next"` header. A missing ticket selects `notFound`.

Every description and conversation body is Freshdesk's plain-text field
(`description_text`, `body_text`), cut at 16 KiB (`freshdesk.MaxTextBytes`) on
a UTF-8 boundary and flagged `isDescriptionTruncated` or `isBodyTruncated`, so
Step state stays bounded.

### createTicket

`createTicket` sends `POST /api/v2/tickets` with the subject, a plain-text
description, the requester's email and optional name, and optional status,
priority, type, tags, group, and agent (`responderId`). Freshdesk adds a contact
for an unknown email. Zero values leave Freshdesk's defaults: status Open (2),
priority Low (1), and source Portal (2). The description is HTML-escaped with
line breaks kept, so text is never interpreted as markup.

### updateTicket

`updateTicket` sets status, priority, group, and agent, and adds or removes
tags. It reads `GET /api/v2/tickets/{id}`, then sends
`PUT /api/v2/tickets/{id}` with only the fields that differ, and the complete
resulting tag list when tags change. Tags match without regard to letter case.
When nothing differs, it selects `updated` with `wasAlreadyApplied: true` and
writes nothing. A missing required field returns 400, which selects
`providerRejected`. A 405, which Freshdesk may return for a spam or deleted
ticket, is not on the list of definite refusals, so the absolute write is
retried until the Step retry budget runs out. An earlier attempt's `PUT` may
have applied before the read, so the read, like the `PUT`, selects a branch
only for a definite refusal with a trusted body; a malformed, oversized, or
unlisted answer to either is retried, and the declared `invalidResponse` is no
longer selected. This release cannot clear an agent or group.

### addNote

`addNote` adds one private note with
`POST /api/v2/tickets/{id}/notes` and `private: true`, or, with
`isPublicReply`, one reply with `POST /api/v2/tickets/{id}/reply`, which
Freshdesk emails to the requester. The body is plain text, escaped like the
ticket description. A missing ticket selects `notFound`.

## Duplicate safety

Freshdesk API v2 documents no idempotency key, so a repeated create or note is
a duplicate ticket, a second internal note, or a second email to the customer.
Dex retries a Step after a lost Worker, so the operations take these positions:

- **updateTicket** declares `repeatOnUnknown: safe`. Its write sets absolute
  values computed from a fresh read, so a second dispatch sends the same values
  or finds them applied without another write. It keeps async durability, and
  every unconfirmed outcome of the `PUT`, including a 5xx, a 409, an unlisted
  status, a lost response, or an invalid answer, is retried.
- **createTicket** and **addNote** use the shared
  [single-dispatch fence](../../../sdkgo/README.md#single-dispatch-fence) with
  sync durability and the manifest send cap (`maxSends`, 3 by default). The
  fence reads the prior checkpoint before credentials and counts every
  possible send of the Call ID. Freshdesk has no ticket or conversation
  read-back by Call ID, so an unknown outcome returns Retry and the next
  attempt resends while fewer sends than the cap may have taken effect; the
  send that reaches the cap selects `uncertain`, and the fence refuses any
  further send. Each resend below the cap can add a duplicate ticket, note, or
  customer email. An unreadable or untrusted checkpoint returns Retry without
  sending. A 429 or 503 resend keeps the earlier unknown send in the count, so
  a later refusal or credential failure still selects `uncertain`.
- A 2xx is never resent, even when its body breaks off, is cut off by the
  fence's write window after the status arrived, exceeds
  `maxResponseBytes`, reflects the credential, or does not decode. When the
  body yields the ticket or conversation ID, the connector checkpoints it and
  reads the write back in the same attempt: `createTicket` with
  `GET /api/v2/tickets/{id}`, and `addNote` by paging
  `GET /api/v2/tickets/{id}/conversations` 100 at a time through the first
  1,000 conversations, because Freshdesk has no single-conversation read. A
  confirmed read selects `created` or `added`; a 429, 503, 5xx, or lost read
  returns Retry only when the ID checkpoint was recorded; a 404, a refusal, an
  invalid page, or a missing conversation selects `uncertain`. Without an ID
  the 2xx selects `uncertain`. A later attempt that finds a saved ID reads it
  back the same way and never resends. A non-2xx body that carries a
  top-level `id` is treated the same way.
- A definite refusal (400, 401, 403, 404, 411, 413, 414, 415, or 422) of a
  first send records `canResend` and selects its branch. After a possible
  earlier send it selects `uncertain`, because the earlier send may have been
  applied. A refusal whose body exceeds `maxResponseBytes` cannot be checked
  for acceptance, so it is an unknown outcome.
- A write starts only when its request window retains at least one tenth of
  the attempt budget, capped by the 30-second Execute timeout. A full attempt
  therefore needs at least three seconds for the request, plus one second
  reserved before the observed Step deadline to record the outcome. A skipped
  request records `canResend` and returns Retry.
- On a first send, a transient credential-store read failure records `notSent`
  and returns Retry, and a missing or invalid credential records `notSent` and
  selects `defect`. After a possible earlier send nothing is recorded: a
  transient failure returns Retry and a terminal one selects `uncertain`, so
  credential trouble cannot hide a possibly accepted earlier write.
- The example leaves `uncertain` unwired, so the Flow fails at the cap; an
  operator can inspect Freshdesk before deciding what to do next.

[Freshdesk API v2](https://developers.freshdesk.com/api/#create_ticket) documents ticket
creation; [filter tickets](https://developers.freshdesk.com/api/#filter_tickets)
and [ticket notes](https://developers.freshdesk.com/api/#list_all_ticket_notes)
document search and conversation reads. The API does not
document a per-request idempotency key, a ticket lookup by connector Call ID,
or a conversation marker field. Ticket search indexing can lag by minutes.
An account-specific ticket custom field would change the customer's ticket
form and still leave note or reply correlation unresolved. A search miss
cannot prove that a possibly accepted write did not happen.

Keep these two Steps sync so results are committed promptly. Dex does not
acknowledge heartbeat persistence. A later attempt with no stored checkpoint
therefore counts one possible send for every earlier attempt, and a lost
`canResend` checkpoint can use up the cap for a request Freshdesk never
received; that direction never sends more than the cap.

Checkpoints written by v0.24.0 and earlier (Python and TypeScript 0.2.0 and
earlier), which use `freshdeskDispatchedCallId`, are untrusted by the SDK
fence. An in-flight `createTicket` or `addNote` that wrote one retries without
sending after the upgrade until its retry budget runs out. Reconcile those
calls before upgrading.

## Errors

A non-2xx response never exposes Freshdesk's `description` or `message` text.
A Failure repeats only Freshdesk's machine-readable `code` and up to five
`errors` entries as `field=code`, such as
`Freshdesk rejected the request (HTTP 400) [errors: status=invalid_value]`. A
token that contains the API key is dropped.

| Response | Reads and updateTicket | createTicket and addNote |
| --- | --- | --- |
| 400, 422 | `providerRejected`, `VALIDATION` or `PROVIDER_REJECTION` | `providerRejected` on a first send, otherwise `uncertain` |
| 401, 403 | `providerRejected`, `AUTHENTICATION` or `AUTHORIZATION` | same as 400 |
| 404 | `notFound` where declared, otherwise `providerRejected` | `notFound` or `providerRejected` on a first send, otherwise `uncertain` |
| 411, 413, 414, 415 | `providerRejected` | `providerRejected` on a first send, otherwise `uncertain` |
| 405, 409, other 4xx | `providerRejected` for reads; Retry for both `updateTicket` requests | resend within the send cap, then `uncertain` |
| 3xx | `providerRejected`, `PROTOCOL`, for reads; Retry for both `updateTicket` requests; redirects are never followed | resend within the send cap, then `uncertain` |
| 429 | Retry after `Retry-After` | Retry after `Retry-After` with `canResend` checkpoint |
| connection refused before sending | Retry | Retry with `canResend` checkpoint |
| 503 | Retry, after `Retry-After` when present | Retry with `canResend` checkpoint |
| 408, other 5xx, lost or unreadable response | Retry, after `Retry-After` when present | resend within the send cap, then `uncertain` |
| refusal status with an oversized or credential-reflecting body | the status's branch for reads; Retry for both `updateTicket` requests | resend within the send cap, then `uncertain` |
| oversized, malformed, broken-off, or credential-reflecting 2xx | `invalidResponse` for reads; Retry for both `updateTicket` requests | read back by the decoded ticket or conversation ID, never resent; `uncertain` without an ID |
| unreadable or untrusted fence checkpoint | not applicable | Retry without sending |
| invalid input | `defect`, with no request | `defect`, with no request |
| terminal connection credentials: reauthorization required, a missing or unselected connection, a credential broker refusal, or an unusable key | `defect`, with no request, on the first attempt; Retry on a later one, which may follow an applied `PUT` | `notSent` checkpoint and `defect` on a first send; `uncertain` after a possible send |
| any other credential failure, such as a credential-store or broker outage or a connection the static provider does not configure | Retry, with no request | Retry with no request; `notSent` checkpoint only on a first send |

The Receipt carries the Call ID, the ticket or conversation ID, and
Freshdesk's `X-Request-Id` header when present.

## ticketChanged Trigger

`ticketChanged` polls Freshdesk's
[List All Tickets](https://developers.freshdesk.com/api/#list_all_tickets)
endpoint, `GET /api/v2/tickets`, with `updated_since`, `order_by=updated_at`,
`order_type=asc`, and `per_page=100`. It needs no Freshdesk setup and no
permission beyond the connection's API key: it sees every ticket the agent's
role can read. Each delivery is a `freshdesk.TicketChangedEvent` with
`ChangeKind` (`created` or `updated`) and the listed `Ticket`. The list omits
the description unless a request pays extra API credits, so read the ticket
with `getTicket` for its text, requester, and conversations, as the example
does.

- **Baseline.** The first poll of a binding records Freshdesk's current time,
  from the response `Date` header, as the cursor and delivers no existing
  ticket.
- **Cursor.** The cursor is the highest `updated_at` read so far. Each poll
  starts its window one minute earlier (`freshdesk.TicketChangeOverlap`), so a
  ticket whose update commits a little after its timestamp is still read. The
  cursor remembers the ID and `updated_at` of each ticket version inside that
  window, so a version is never delivered twice. Once Freshdesk's clock, from
  the `Date` header, is more than the overlap and the request timeout past an
  update, every earlier update has committed, so the window never starts
  before that point and a quiet helpdesk costs one request per poll. The
  remembered set holds at most 1,500 versions; a larger burst moves the window
  start up to the oldest second still remembered instead of redelivering. The
  Trigger event ID is `freshdesk-ticket-<id>-<updated_at Unix seconds>`, the
  same on every refetch.
- **Change kinds.** Freshdesk reports no change type. A ticket created inside
  the window that the binding never delivered is `created`; any other version
  is `updated`. Several changes between two polls arrive as one delivery of the
  latest version. Spam and deleted tickets are not listed, so moving a ticket
  to spam or trash is not delivered.
- **Pages.** A poll that reads a full page continues at once, with a new
  query that starts at the last `updated_at` second read, so a ticket that
  changes during a backlog cannot shift later tickets past the cursor. Only
  when more than 100 tickets share that one second does the cursor page by
  offset through it, up to Freshdesk's 300-page limit; a ticket in that second
  updated while the paging runs can shift the offsets, which is the one case
  in which a change can be missed, and tickets past 30,000 in one second are
  skipped.
- **Rate limits.** Freshdesk limits API calls per account per minute, with a
  lower Tickets List sublimit, such as 40 per minute on the Growth plan, and
  answers 429 with `Retry-After` in seconds. A 429 pauses every binding of the
  connection for `Retry-After`, or at least the poll interval. Each poll
  normally makes one request, so the default `pollInterval` of one minute
  leaves almost all of the quota to other work.
- **Rejected cursor.** A 400, such as `invalid_value` for `updated_since`, or
  an undecodable cursor records a new baseline and logs a WARN record; changes
  between the last commit and the new baseline are not delivered. Other
  failures back off per binding and retry.

The binding configuration, `freshdesk.TicketChangedTriggerConfiguration`, has
one optional field. `changeKinds` limits deliveries, for example to
`["created"]`. Empty delivers both kinds. Skipped changes still move the
cursor. Freshdesk setup commands cannot send the agent's HTTP Basic API key
(see [Studio pickers](#studio-pickers)), so the binding has no picker units;
the configuration is saved under the binding in the project configuration.

`freshdesk.NewProjectTicketTriggerRunner` loads each saved binding and records
every change in the binding's project Trigger inbox before the cursor commits,
so a restarted or replaced Worker neither misses nor repeats a change. From
[`examples/ticket-changed/main.go`](go/examples/ticket-changed/main.go):

```go
triggerRunner, err := freshdesk.NewProjectTicketTriggerRunner(project, ticketchanged.ConnectionName, freshdesk.ProjectTicketTriggerRunnerConfig{
	TicketChangedRoutes: []freshdesk.ProjectTicketChangedTriggerRoute{{
		BindingName: ticketchanged.TicketChangedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, ticketchanged.AcceptEveryTicketChange, ticketchanged.ResolveFlowID,
			ticketchanged.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, options...)
```

`freshdesk.NewTicketTriggerRunner` takes explicit routes and cursor stores.
The generated `freshdesk.NewTicketChangedTrigger` keeps its cursor in memory,
so it records a new baseline on every start.

## Not in this release

### Webhook Trigger

Freshdesk sends webhooks only from automation rules: an administrator adds a
**Trigger webhook** action and chooses the URL, method, encoding, content, and
optional custom headers. Freshdesk documents no request signature, so a
receiver can authenticate a webhook only by a static shared header value that
the rule sends in plain configuration, and failed calls are retried every 30
minutes up to 48 times. The connector declares no webhook Trigger until a
signed or otherwise verifiable source exists. Use the
[`ticketChanged`](#ticketchanged-trigger) poll Trigger instead.

### Studio pickers

A group, agent, or status picker would list `GET /api/v2/groups`,
`GET /api/v2/agents`, or `GET /api/v2/ticket_fields`, but Studio setup commands
declare a fixed HTTPS host and support only bearer or raw-header credentials.
Freshdesk's host is per helpdesk and an API key needs HTTP Basic, so the
connection uses guided inputs. Group and agent IDs are operation input; the
`GET /api/v2/groups` and `GET /api/v2/agents` responses list them.

### Conflict detection

Freshdesk documents no conditional update, so `updateTicket` has no
`expectedUpdatedAt` check: a concurrent change by another agent between the
read and the write is overwritten for the fields this Step sets.

## Example

[`examples/triage-issue`](go/examples/triage-issue) is a runnable Dex Web
**Start Flow** example that uses all five operations: it finds the customer's
unresolved ticket about an issue or creates one, sets its priority, and adds
one private triage note.

[`examples/ticket-changed`](go/examples/ticket-changed) starts one Flow per
ticket created or updated through the `ticketChanged` Trigger, reads the
ticket back with `getTicket`, and records it.

## Mocks

The generated `freshdeskmock` package gives each operation one realistic
default and named definite rejection cases. Its defaults describe Jane's
billing issue: search page 1 is empty, page 2 finds ticket 1201, getTicket
confirms it, updateTicket reprioritizes it, and addNote adds the triage note.
createTicket has a default for the alternate new-issue path. Tests should
assert call inputs and counts; unscripted calls otherwise receive defaults.
The runnable example's real-Dex mock test uses:

```go
mock := freshdeskmock.New(t, ConnectionName)
harness := newTriageHarnessForConnection(t, mock.Connection())
input := integrationIssueInput()
outcome := harness.runTriage(t, "mock-default", input)
```

## Verification

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

With the latest Dex development server running, the example owns its real
Worker, retry, persistence, duplicate-dispatch, and transition coverage:

```bash
GOWORK=off go test -tags=integration ./... -count=1 -v
```

From the repository root, check the manifest and generated code:

```bash
go run ./cmd/connectorctl validate connectors/freshworks/freshdesk/connector.yaml
go run ./cmd/connectorctl generate --check connectors/freshworks/freshdesk/connector.yaml
```

The provider fakes cover Basic authentication, filter-query building and quoting,
page limits, the contact lookup and requester filter, the requester embed and
oldest-first conversations, escaped HTML bodies, attempt-scoped dispatch and
retry checkpoints, only-changed-field updates and complete tag lists, Freshdesk error
codes and field tokens without message text, `Retry-After`, redirects,
oversized, malformed, and credential-reflecting responses, and invalid
credentials. The ticket-list fake covers the `ticketChanged` baseline, change
kinds, the overlap window, a late commit, a bulk update sharing one second
across three pages, a burst drained while one of its tickets changes again, a
burst larger than the remembered set and the quiet polls after it, the
300-page limit, the `changeKinds` filter, 429 with `Retry-After`, and a
rejected cursor; the example's real-Dex tests cover one Flow per change across
a Worker restart, a rate limit, and a reseed.

No live Freshdesk account was used. The following live behavior is
unverified: whether `GET /api/v2/contacts?email=` matches only a contact's
primary email and how it treats agents; whether filter-query results include
tags; how the filter query treats a status value the account does not define;
whether `PUT /api/v2/tickets/{id}` replaces the tag list with the sent list;
whether `/conversations` is ordered oldest first and sets the `Link` header as
other list endpoints do; whether 429 responses are always returned before a
write is applied; whether a 503 always means no write was accepted; the
`X-Request-Id` header; whether `updated_since` is inclusive and accepts an
instant one minute in the past, the order of tickets that share one
`updated_at` second, whether a 400 is Freshdesk's answer to page 301, whether
the ticket list's `Date` header tracks Freshdesk's clock, and the Tickets List
sublimit headers for the `ticketChanged` Trigger; deadline and checkpoint behavior against a real
Freshdesk account; and the Profile Settings path in
the setup guidance.
