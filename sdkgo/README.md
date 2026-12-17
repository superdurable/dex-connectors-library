# Connector Go SDK

This module contains the provider-neutral contracts used by Dex connector
modules. It owns stable call identity, typed attempts and results, generic Step
factories, progress Streams, optional Result Attributes, and the canonical
metadata used by operation-specific generated factories.

Applications normally depend on a connector module such as OpenAI rather than
constructing the generic factories directly. Connector authors may use the
generic `NewQueryStep` and `NewMutationStep` APIs as an advanced escape hatch.

An application loads its project configuration once with
`projectconfig.LoadFromEnvironment` and opens every declared connection with the
connector's generated `NewProjectConnection(project, connectionName)`.
Credentials stay in project storage and are resolved during each call. The
generated code chooses `provider.NewCredentialProvider` or
`provider.NewRefreshingCredentialProvider` from the manifest's
`auth.refreshable`, so an application never wires credentials, codecs, or
refresh. Local development under `dexcli dev` starts the application with
`DEX_CONNECTOR_CONFIG_FILE` set to the connections file of Dex Web, which
`LoadFromEnvironment` reads through the same project configuration; see
[Local development with Dex Web](projectconfig/README.md#local-development-with-dex-web).

Connector Trigger sources run outside Dex Steps and deliver typed, stable-ID
events through `TriggerRunner`. Generated Trigger factories accept any typed
`TriggerTarget`. Applications choose `NewDexFlowTriggerTarget`,
`NewDexRPCTriggerTarget`, or a custom target. Both Dex targets require an
application-owned `TriggerFilter` and `FlowIDResolver`. Flow targets also take a
`FlowInputMapper`; RPC targets take an `RPCInputMapper` and may invoke any typed
application RPC. Every callback receives the same complete Trigger event. The
filter runs before Flow ID resolution and returns false to consume an irrelevant
event without calling Dex. These callbacks are pure functions without error
results. They should be deterministic and side-effect free because a persisted
delivery can be replayed after restart. The SDK uses the provider event ID as
the Flow-start request ID, and from v0.40.0 the RPC target sends one request ID
per RPC name and event ID; see
[RPC request IDs](#rpc-request-ids).

Provider Trigger configuration may reduce upstream traffic, but it is not the
application admission boundary. Applications use the typed filter to enforce
their own channel, sender, recipient, text, tenant, or other routing rules for
both Flow starts and RPC invocations.

RPC Trigger targets receive the same direct bound Flow method that the
application registers with `dex.DefineRPC`. The method carries the Flow
instance, durable RPC name, input type, and output type, so no configurable
RPC-name string can drift from registration. The application owns RPC options,
durable state, and locking; the RPC target's request ID deduplicates
redeliveries within the Flow run's request-ID window. Connector Triggers
preserve the provider event ID but do not impose a retention policy or create
hidden Attributes.

## Shared project configuration

Project Dex Web and application replicas can share versioned encrypted S3
configuration. An entry that names a shared connection reads its credential
from a credential broker instead. See
[projectconfig](projectconfig/README.md) for scope-bound configuration snapshots,
conditional credential admission, restart recovery, shared connections and the
broker's wire contract, the typed SDK adapter, and the runnable
environment-loader example. Existing providers are unchanged; applications
explicitly choose this provider.

## Trigger delivery outcomes

`HandleTrigger` has three outcomes:

- `nil` consumes the event. The Dex targets return nil when the filter rejects
  the event, when Dex accepts the Flow start or RPC, and when the Flow was
  already started. The RPC target also returns nil when Dex applied the RPC but
  the client cannot decode its response, because a retry would apply it again.
- An `UndeliverableTriggerError` also consumes the event, because no retry can
  deliver it. Wrap an error with `MarkTriggerUndeliverable` to report this, and
  test for it with `IsTriggerUndeliverable`.
- Any other error keeps the event pending for a retry.

The Dex targets report an event as undeliverable only when the event itself
cannot be delivered:

- its Flow completed, failed, stopped, or was never started;
- the RPC handler returned the error from `MarkTriggerUndeliverable`;
- the input cannot be encoded;
- the resolver returned an empty Flow ID, or the event has no ID;
- a Dex Server before 0.1.37 reports a request ID conflict for an RPC event; see
  [RPC request IDs](#rpc-request-ids).

Every other error is retryable. This includes:

- an unavailable Dex Server or Worker, lock conflicts, and timeouts;
- handler panics and plain handler errors;
- a handler that returns another Flow's Dex error unchanged, even though its
  gRPC code is `FailedPrecondition`;
- Flow registration errors, and requests that the Dex Server rejects as
  invalid, such as a Step heartbeat below the server's configured minimum or an
  unknown Attribute Store;
- a Channel message that another update consumed first.

A defect in the application or the server configuration therefore keeps its
events, and they replay once it is fixed.

`DeliverTrigger` retries a retryable error after 250 milliseconds and doubles
the delay up to 30 seconds. It returns as soon as its context ends, even during
a delay. Durable replay uses the same policy, so a Dex outage delays replay but
never ends it. A `dex.Worker` still needs the Dex Server when it starts:
`Worker.Start` fails when the Dex Server is unreachable, so an application that
runs a Worker should wait for the Dex Server first.

A failed attempt may still have been applied: a timeout or a dropped connection
can hide an RPC that Dex already ran. Flow starts are idempotent because the
event ID is the Flow-start request ID. From v0.40.0, RPC deliveries are too,
within the Flow run's request-ID window, because every attempt of one event
repeats one request ID; see [RPC request IDs](#rpc-request-ids). Before
v0.40.0, Dex ran every retried RPC as a new request, so every application RPC
had to treat a repeated event ID as a duplicate. If a retry finds the Flow
closed, the event is consumed as undeliverable, except when the closed run
recorded the event's request ID: Dex then answers the repeat and the event is
consumed as delivered. A locking or transactional RPC returns the recorded
reply without running its handler; any other RPC runs its handler again, and
Dex discards that attempt's Flow changes.

### RPC request IDs

From v0.40.0, `NewDexRPCTriggerTarget` invokes the RPC through
`dex.Client.InvokeRPCWithOptions` with `RPCInvokeOptions.RequestID` set to
`sdkgo.TriggerRPCRequestID(rpcName, event.ID)` on every delivery attempt of
the event: a durable inbox replay after a crash, a provider or relay retry, or
a retry after a timeout that hid an applied RPC. Dex Server applies the RPC's
Flow changes at most once per request ID. The ID is `trigger-rpc-` followed by
the first 16 bytes, as unpadded base64url, of the SHA-256 digest of the UTF-8
RPC name, one `0x00` byte, and the UTF-8 event ID; each byte that is not valid
UTF-8 counts as U+FFFD, as the durable inbox stores it. It is the TypeScript
SDK's `triggerRPCRequestId` byte for byte: `receiveReply` and `Ev1` yield
`trigger-rpc-kDFFz9I4ELDtzXkmvRTzlA`.

- The RPC name is the RPC's Go method name, such as `ReceiveThreadReply` for
  `flow.ReceiveThreadReply`. Pass `sdkgo.WithTriggerRPCName(name)` when the RPC
  registers a `dex.RPCOptions.Name`, so the IDs match a TypeScript target for
  the same wire name, and before renaming the method while events may still be
  redelivered. The name must contain a non-blank character and no NUL;
  otherwise the constructor panics.
- Register the RPC with `IsTransactional` or `LockAttributes`: Dex then answers
  a repeat with the recorded reply without running the handler. Any other
  handler runs again on a repeat, and Dex discards that attempt's Flow changes
  when it makes any. Both hold after the Flow closed too, until Dex deletes
  the closed run, so the target consumes such a redelivery as delivered.
- Each Flow run keeps only its newest request IDs, as many as the server's
  `limits.maxRequestIdsPerRun` (1000 by default), shared with its other
  requests that carry request IDs, such as Client Attribute writes. A
  redelivery after its ID was evicted applies again, so a handler that must
  ignore repeats beyond that window also keeps its own record of event IDs.
- The ID covers the RPC name and the event ID only, never the mapped input or
  the binding. Two bindings that route one event to the same RPC on the same
  Flow share one ID, and Dex applies only the first; give each binding its own
  RPC.
- Keep the `RPCInputMapper` deterministic. Dex Server 0.1.37 and later answer
  a repeat whose request differs with the first request's reply and apply none
  of its changes. Earlier servers compare the whole request and answer
  `INVALID_ARGUMENT` "request ID ... was already used for a different
  request", also while the earlier request is still in flight. The target then
  logs ERROR `trigger rpc request conflict; event dropped` and returns a
  `TriggerRPCRequestConflictError` wrapped in an `UndeliverableTriggerError`,
  so delivery drops the event on its first conflict; if the earlier request
  later fails without committing, the event is lost.
- Use Dex Server 0.1.37 or later with Dex payload encryption
  (`PayloadEncryptionOptions` on the Client). Each attempt encrypts the input
  with a fresh nonce, so to an earlier server every repeat is a different
  request, even from a deterministic mapper: every redelivery of an applied
  event is dropped as a conflict, and a retry while an earlier attempt is still
  in flight can lose the event.
- Without `WithTriggerRPCName`, an RPC value that is not a bound method is
  invoked without a request ID.

An RPC target cannot tell a reply that overtook its root from a reply in a
thread that never had a Flow, and it consumes both. Deliver a Flow's start
before its RPC events through one ordered runner.

The SDK logs every skip, retry, and replay; see [Trigger logging](#trigger-logging).
To tolerate an early event for a bounded time, wrap the RPC target in a
`TriggerTargetFunc` that returns `errors.Unwrap(err)` for an
`UndeliverableTriggerError` instead, which keeps the event pending. A durable
inbox wraps the application target, so that wrapper also sees replayed
attempts.

The durable inbox retries its own read and write failures the same way and
logs each one at ERROR. If a runner stops delivering, look for those records:
the inbox directory may not be writable, or the disk may be full. When only
the removal of a consumed event fails, the inbox retries the removal without
invoking the target again.

An RPC handler can reject an event for business reasons in two ways. It can
return a normal result, which consumes the event, or it can return
`MarkTriggerUndeliverable(err)` itself. The marker's gRPC status is
`FailedPrecondition` and its message starts with `Trigger event is
undeliverable`, so the classification survives the Worker boundary. Wrap the
reason inside the marker, not the marker inside another error: the RPC target
checks that the Worker's error type is the SDK's `UndeliverableTriggerError` and
that the error detail is exactly `Trigger event is undeliverable` or starts
with `Trigger event is undeliverable: `.

### Upgrading from v0.8

v0.9.0 changes how failed deliveries are handled. In v0.8 and earlier the
durable inbox kept every event whose target returned an error and retried it
indefinitely. Now the inbox and the Dex targets consume undeliverable events,
including an RPC event whose Flow has not started yet.

If separate runners deliver a Flow's start and its RPC events, an RPC event
that arrives before its Flow starts is now lost instead of retried. The Gmail
connector's generated per-Trigger factories poll independently and work this
way. Choose one:

- Deliver both through one ordered runner, such as Slack's or Gmail's
  `NewProjectMessageTriggerRunner`.
- Wrap the RPC target so it returns the unwrapped Dex error for a bounded time,
  as described above.

## Trigger logging

Trigger delivery logs through the standard library `log/slog`. It needs no
configuration: without a logger, each record goes to `slog.Default()` as of
that record, so `slog.SetDefault` in `main` routes every record, even when it
runs after the runners are built. To choose a logger, pass it to the API that
emits the record:

- `sdkgo.DeliverTrigger(ctx, target, event, sdkgo.WithTriggerLogger(logger))`;
- `sdkgo.NewDexFlowTriggerTarget(..., sdkgo.WithTriggerLogger(logger))` and
  `sdkgo.NewDexRPCTriggerTarget(..., sdkgo.WithTriggerLogger(logger))`;
- `provider.NewDurableTriggerTarget(..., provider.WithTriggerLogger(logger))`;
- the `Logger` field of `sdkgo.TriggerConfig` for runners built by `NewTrigger`.

A connector runner that builds durable inboxes should accept a logger in its
own options and pass it on with `provider.WithTriggerLogger`; see each
connector's README. When you build a Dex target by hand, attach the binding's
identity with `logger.With("connector", ..., "connection", ..., "trigger", ...,
"binding", ...)`, so its filtered and delivered records carry the same four keys
as the inbox's records.

Two helpers keep the records about one event together:

- `sdkgo.ContextWithTriggerLogAttrs(ctx, attrs...)` adds event-scoped IDs, such
  as a channel or thread ID, to every record written for that context:
  `DeliverTrigger`'s, and those of the inbox, the Dex targets, and `NewTrigger`
  runners inside it. A record keeps its own value for a key it already has.
- `sdkgo.TriggerAttempt(ctx)` is for a source that retries on its own schedule
  instead of with `DeliverTrigger`, such as a poller. Pass the returned context
  to `HandleTrigger`. After a nil result, the returned function reports whether
  an inbox or runner inside the attempt consumed the event as undeliverable and
  logged the skip, so the source logs `trigger delivered after retry` only when
  it reports false. `DeliverTrigger` runs every attempt this way.

| Level | Message | Emitted by | Attributes |
| --- | --- | --- | --- |
| WARN | `trigger event skipped: undeliverable` | whichever component consumes the undeliverable event: the durable inbox, `DeliverTrigger`, or a `NewTrigger` runner | `event_id`, `flow_id` for a Dex error, `error` |
| INFO | `trigger event skipped: filtered` | a Dex target whose `TriggerFilter` returned false | `target`, `event_id` |
| WARN | `trigger delivery failed; retrying` | `DeliverTrigger`, before every backoff | `event_id`, `attempt`, `delay`, `flow_id` for a Dex error, `error` |
| INFO | `trigger delivered after retry` | `DeliverTrigger`, when a later attempt delivers the event | `event_id`, `attempts` |
| DEBUG | `trigger event delivered` | a Dex target, when Dex starts the Flow or applies the RPC | `target`, `event_id`, `flow_id`, `duplicate` for Flow starts, and `request_id` for RPCs |
| WARN | `trigger event delivered; rpc response undecodable` | the RPC target, when Dex applied the RPC but its response cannot be decoded | `target`, `event_id`, `flow_id`, `request_id`, `error` |
| ERROR | `trigger rpc request conflict; event dropped` | the RPC target, when a Dex Server before 0.1.37 reports a request ID conflict | `target`, `event_id`, `request_id`, `rpc_name`, `flow_id` |
| INFO | `replaying pending trigger events` | the durable inbox, when replay finds pending events | `count` |
| INFO | `finished replaying pending trigger events` | the durable inbox, after that replay | `delivered`, `skipped`, `remaining`, and `error` when the context ended first |
| ERROR | `trigger inbox read failed`, `trigger inbox write failed`, `trigger inbox remove failed` | the durable inbox | `event_id` (except for the read at replay start), `error` |

Attribute keys:

- `connector`, `connection`, `trigger`, and `binding` identify a binding. The
  durable inbox and `NewTrigger` runners add all four to their records, and
  `DeliverTrigger` records inherit them during replay.
- `event_id` is the provider event ID, and `flow_id` is the resolved Flow ID.
  Skip and retry records carry `flow_id` when the error is a Dex error about
  one Flow.
- `target` is `flow_start` or `rpc`.
- `request_id` is the request ID the RPC target sent, and `rpc_name` the RPC
  name it was derived from. Records of an RPC sent without a request ID omit
  both.
- `attempt` numbers a failed attempt from 1, and `attempts` counts every
  attempt including the successful one. `delay` is the wait before the next
  attempt, as a Go duration such as `250ms` or `30s`.
- `count` is the number of events pending when replay starts. `delivered` and
  `skipped` count the events replay consumed; `delivered` includes filtered
  events. `remaining` counts the events replay did not reach.
- `error` is the error message.

The component that consumes an event logs its skip, so every skip appears
once. When a durable inbox consumes an event as undeliverable after a failed
attempt, `DeliverTrigger` does not also report it as delivered. A delivery that
succeeds on its first attempt logs only the DEBUG record, and a replay that
finds no pending events logs nothing, so logs at INFO stay quiet unless an event
is skipped, retried, or replayed.

The SDK's own records contain IDs and error messages only: never event
payloads or message text. The `error` attribute holds `err.Error()` as a
string, so a handler cannot reach an error's fields, and the SDK removes the
query string and user information of any URL in a wrapped `*url.Error`. Every
other part of an error message is logged as written. A Dex error message
includes the Flow ID and the Dex Server's or Worker's detail, which for an RPC
handler failure is the handler's error message. Every `TriggerTarget`,
including a `TriggerTargetFunc`, and every RPC handler must therefore keep
message text, credentials, and tokens out of the errors it returns.

Records report the SDK function that wrote them as their source, so a handler
with `AddSource` points at the delivery code rather than a logging helper.

## Webhook Trigger sources

A connector whose provider pushes events over HTTPS builds its Trigger sources
on the `webhooktrigger` subpackage instead of its own request pipeline. The
connector supplies what differs per provider: `VerifyRequest`, which
authenticates a request with the connection's resolved credentials, and
`DecodeEvent`, which returns a typed event with a stable provider ID or reports
a valid event that no binding handles. `webhooktrigger.Endpoint` owns the rest:

- it accepts only `POST` and reads at most `MaxBodyBytes`;
- it calls `sdkgo.PrepareTriggerDelivery` for every running source that accepts
  the event, so each binding's durable inbox records it, and answers `200` only
  after all of them did;
- it then delivers the event to each source in arrival order with
  `sdkgo.DeliverTrigger`.

The provider retries whatever this process could not record: the endpoint
answers `503` while no source runs, while credentials are unavailable or
`VerifyRequest` returns `webhooktrigger.ErrVerificationUnavailable`, when
recording fails, and when a source's queue is full. It answers `400` for a
request that fails verification or decoding, `405` for another method, and `413`
for an oversized body. Responses never carry verifier or decoder error text.
`RunningSourceCount` lets an application's readiness check wait for its
bindings. A connector whose signing secret lives beside OAuth tokens sets
`CredentialRefresh`, so each request resolves credentials through
`sdkgo.ResolveCredential` and an expired access token is refreshed instead of
answering `503`. A verifier that reads remote state, such as a signing key that
can rotate, sets `VerifyRequestContext` instead of `VerifyRequest` and receives
the request's context; an endpoint sets exactly one of them. A receiver of
events that a host relays verifies them with
`projectconfig.LoadedProject.VerifyRelayedRequest`
([relayed Triggers](projectconfig/README.md#relayed-triggers)).

A connector keeps one `Endpoint` per connection on its client, returns it as the
`http.Handler` that applications mount, and returns `endpoint.NewSource(accept)`
from each Trigger's generated source hook. `webhooktrigger.NewEndpointRunner`
combines the handler with the bindings' Trigger runners so an application
mounts one handler and runs one value. The Stripe connector's
`NewProjectCheckoutSessionWebhookRuntime` is built this way. Like `providerhttp`,
the package contains no provider host, signature format, event type, or
credential.

## Polling Triggers

A connector whose provider exposes a change feed (a sync token, a history ID, a
page token, or a sequence) builds its Trigger sources on the `pollingtrigger`
subpackage instead of its own poll loop. The connector supplies a
`ChangeFetcher`: `SeedCursor` returns the provider's current position without
reporting existing items, and `FetchChanges` returns one `ChangePage` of at
most `MaxChangesPerPage` (500) changes after a `Cursor`. The kit owns the
cursor, the schedule, and delivery.

- **Durable cursor.** `NewBindingPoller` keeps one cursor per binding in
  `poll-cursors/` and `NewFeedPoller` one cursor per shared feed in
  `poll-feeds/`, beside the bindings' `trigger-inboxes/`
  (`LoadedProject.PollCursorStore` and `PollFeedCursorStore`). The document
  `connectors.dex.dev/project-poll-cursor/v1alpha1` holds an opaque token of at
  most 64 KiB, an optional keyed snapshot, and commit and reset counters, and
  is written only by compare-and-swap. A poll whose page is empty and leaves
  the cursor where it was writes nothing.
- **Ordering rule.** The cursor commits past a change only after every member
  target recorded it (a target that implements `TriggerDeliveryPreparer`, such
  as `provider.NewDurableTriggerTarget`) or consumed it (any other target).
  Recorded events are delivered after the commit, in page order; while one
  fails, the poller retries it before fetching again. A commit conflict with a
  replica still delivers what this replica recorded. A retry from the same
  cursor skips the event IDs each member already recorded or consumed, even
  when the provider now returns a different page, and still delivers recorded
  events the retry no longer lists. Delivery is at least once:
  every event ID must be a pure function of the provider change, so a refetch
  after a crash yields the same IDs and `NewDexFlowTriggerTarget` starts one
  Flow per event.
- **Seed and reset.** The first poll seeds the cursor with no backlog. A fetch
  error marked with `MarkCursorInvalid` (for example 410 Gone for a sync token)
  reseeds, increments `resetCount`, and logs the gap at WARN; changes in the gap
  are not delivered.
- **Schedule.** One `Runner` serves every poller of one connection from one
  goroutine, in configuration order. `PollSchedule` sets `Interval` (at least
  1s), `JitterFraction` (default 0.1), `MaxBackoff` (default 15m), and
  `MaxPagesPerPoll` (default 10). Failures back off per poller,
  `Interval * 2^(n-1)` up to `MaxBackoff`. An error marked with
  `MarkRateLimited` pauses every poller of the runner for
  `max(RetryAfter, Interval)`, or backs off exponentially without a
  Retry-After. A fetcher calls `WaitForPollRequest` before every provider
  request, so an application `RequestLimiter` gates seeds and multi-request
  fetches too. `WakePoller` makes a poller due now.
- **Keyed snapshots.** `KeyedSnapshotOptions` enables a bounded snapshot
  (default 10,000 entries, at most 100,000) stored in the cursor document and
  committed with it. A full-listing Trigger calls `DiffKeyedSnapshot` inside
  `FetchChanges` and emits events from `Added`, `Changed`, and `Removed`; a delta
  feed calls `ApplyKeyedSnapshotChanges`, optionally with
  `EvictLeastRecentlySeen`. A feed member's selector receives the committed
  entry of a change that implements `KeyedItem`.

`Run` checks every stored cursor, replays each durable target, and then polls.
It returns early only for a stored document that fails strict decoding, which
it never overwrites. A cursor state over a bound is a configuration fault
retried every `MaxBackoff`. `NewTriggerCredentialCall` gives a poller the same
stable credential-call identity the Gmail Trigger uses, and
`NewBindingTriggerSource` adapts one binding poller to `TriggerSource` for
`NewTrigger`.

The runnable [`examples/polling-trigger`](examples/polling-trigger) wires a
fake change-log provider to a Dex Flow:

```go
cursor := pollingtrigger.NewMemoryCursorStore()
if project != nil {
	// Durable inbox: events are recorded here before the cursor moves past them.
	inbox, err := project.TriggerInbox(key)
	if err != nil {
		return err
	}
	if target, err = provider.NewDurableTriggerTarget(inbox, key, target, provider.WithTriggerLogger(logger)); err != nil {
		return err
	}
	if cursor, err = project.PollCursorStore(projectconfig.PollCursorKey(key)); err != nil {
		return err
	}
}
poller, err := pollingtrigger.NewBindingPoller(pollingtrigger.BindingPollerConfig[ItemChanged]{
	Definition: definition, Binding: binding, Cursor: cursor,
	Fetcher: &changeLogFetcher{api: api}, Target: target,
})
if err != nil {
	return err
}
runner, err := pollingtrigger.NewRunner(pollingtrigger.RunnerConfig{
	Connection: connection,
	Schedule:   pollingtrigger.PollSchedule{Interval: 2 * time.Second, MaxBackoff: time.Minute},
	Pollers:    []pollingtrigger.Poller{poller},
	Logger:     logger,
})
if err != nil {
	return err
}
// Replays the inbox, seeds on first start, then polls until ctx ends.
return runner.Run(ctx)
```

Records carry `connector`, `connection`, and `trigger` plus `binding` (or
`feed`), never payloads, cursor tokens, or snapshot values:

| Level | Message | When |
|---|---|---|
| INFO | `poll cursor seeded` | First seed of a binding or feed (`reset=false`). |
| WARN | `poll cursor invalid; reseeding` | `MarkCursorInvalid`; `reset_count`, `error`. |
| WARN | `poll failed; retrying` | Fetch, seed, or store failure; `attempt`, `delay`, `error`. |
| WARN | `poll rate limited; pausing connection` | `RateLimitedError`; `delay`, `pollers`. |
| WARN | `poll paused: trigger inbox full` | The durable inbox holds 1000 pending events. |
| ERROR | `poll paused: cursor state exceeds bound` | Oversize token, snapshot, page, or document. |
| ERROR | `poll cursor document invalid` | A stored document fails strict decoding. |
| DEBUG | `poll cursor committed`, `poll cursor commit conflict` | Each commit; `commit_count`, `events`. |

Delivery uses the `trigger delivery failed; retrying`, `trigger delivered after
retry`, and `trigger event skipped: undeliverable` records of
[Trigger logging](#trigger-logging). The application's storage grant needs
`GetObject` and `PutObject` on `poll-cursors/` and `poll-feeds/` as well.

## Renewable credentials

Connectors that use renewable access credentials implement
`CredentialRefreshDriver[C]`. The driver decides whether the current typed
credential state needs refresh and exchanges it with the provider. It does not
write files, databases, or object storage.

The host owns refresh serialization and persistence through
`RefreshingCredentialProvider[C]`. Connector operations call
`ResolveCredential` with their driver. Static API-key providers retain the
ordinary `CredentialProvider.Resolve` path.

If a provider explicitly rejects an otherwise unexpired access credential,
the connector may call `ResolveCredentialAfterRejection` once and retry that
provider operation once. The project provider refreshes only when the stored
expiry has passed. A second rejection is terminal for that operation and must
not create a refresh loop.

The project provider admits one refresh per expired credential across every
application replica through a conditional write, so concurrent calls refresh
once. Processes that share a local Dex Web `connections.json` also refresh once:
from v0.35.0 a refresh holds that file's cross-process lock and adopts a
credential that another process wrote back. See
[projectconfig](projectconfig/README.md#refresh-across-processes). A successful refresh must return a future expiry and the complete
replacement credential value, which is stored before it is returned. A driver
wraps terminal provider responses such as `invalid_grant` with
`NewReauthorizationRequiredError`; the connection then requires reauthorization.
Any other failed refresh keeps the existing credential authorized, returns
`projectconfig.ErrRefreshFailed`, and the next call refreshes again.
When an OAuth provider omits a new refresh token, the driver must copy the prior
refresh token into its result.

An entry that the configuration document marks with `sharedConnectionId` skips
this path. The project provider reads its credential from the
document's credential broker, and its settings stay in the document. It caches
the credential, reads again when it is near expiry, and never calls the driver.
The broker serves the credential without the refresh and minting secrets that
the host keeps, and the provider decodes it with the credential type's
`UnmarshalSharedCredential` when the connector generates one.
When a rejection read returns the rejected credential unchanged, `ResolveCredentialAfterRejection` returns
`projectconfig.ErrRejectedCredentialNotRefreshed`, never a reauthorization error.
A connector should not repeat the provider call then. A connector that ignores
the error returns the provider's authentication error, as it does for a refreshed
credential that is rejected again. See
[projectconfig](projectconfig/README.md#shared-connections).

Hosted credential providers implement the same interface behind their trusted
credential broker. Applications and Flow state receive only the resolved
short-lived value; long-lived renewal material remains in the host's encrypted
credential store.

### OAuth token endpoint exchanges

A driver for a standard OAuth 2.0 token endpoint delegates the exchange to the
`oauthtoken` subpackage instead of writing its own HTTP pipeline. The driver
keeps its typed `CredentialRefreshDriver[C]`, decides which credential fields
hold the tokens, and checks its own required scopes. `oauthtoken` provides:

- `TokenEndpoint.ExchangeRefreshToken` for the refresh-token grant, with the
  client presented by `ClientSecretPost`, `ClientSecretBasic`, or
  `PublicClient` for PKCE apps;
- `TokenEndpoint.ExchangeClientCredentials` for the client credentials grant,
  for own-account integrations that authenticate with a client ID and secret
  instead of a user's consent (the driver repeats it when the token expires);
- `TokenEndpoint.ExchangeJWTBearerAssertion`, `SignJWTBearerAssertion`, and
  `ParseRSAPrivateKeyPEM` for RS256 JWT-bearer grants such as service-account
  delegation;
- `TokenResponse.NextRefreshToken`, which returns the prior refresh token when
  the provider omits a replacement, as the rule above requires;
- `IsRefreshRequired` with `RefreshSkew` and a `MissingExpiryRule` for
  providers that do or do not issue non-expiring tokens;
- `IsRefreshRequiredWithIssueTime` and `ProportionalRefreshSkew` for a host that
  knows when a token was issued: the skew is `min(RefreshSkew, lifetime/4)`, so a
  60-second token is not expired on issue, and `RefreshSkew` stays the skew of a
  token whose lifetime is unknown;
- `ForcedRefreshFloor`, `min(60 seconds, lifetime/4)`, for a host that refuses to
  refresh a credential again right after issuing it;
- `HasAllScopes` and `HasExactScopes` for space- or comma-separated returned
  scopes.

Each exchange accepts only an absolute HTTPS endpoint unless the connector sets
`AllowsPlainHTTP`, never follows a redirect, reads at most 1 MiB, and requires
an access token, a positive lifetime, and an accepted `token_type` compared
without case. Missing refresh material and the connector's declared
`TerminalErrorCodes` return an error wrapped by
`NewReauthorizationRequiredError` on any status below 500, because providers
report grant errors with 200, 400, or 403. A 5xx response is always retryable,
even with a terminal code, because some providers report `invalid_grant` during
outages. Errors repeat only a declared terminal code,
never provider descriptions, secrets, or undeclared codes.

A `TokenEndpoint` also declares the provider differences its connector needs:

- `AllowsPlainHTTP` for a token endpoint that a connection setting supplies and
  whose owner may run it over plain HTTP, such as an identity provider on a
  private network. The refresh token and client secret then travel unencrypted,
  so a connector with a fixed provider URL never sets it;
- `AcceptsMissingTokenType` and `AcceptedTokenTypes` for providers that omit
  `token_type` or return a value other than Bearer;
- `AcceptsMissingExpiresIn` for providers such as Salesforce whose response has
  no lifetime; `TokenResponse.ExpiresIn` is then zero and the driver chooses
  the expiry;
- `RetainedResponseFields` for non-standard fields the driver must persist,
  such as `instance_url`, returned as raw JSON in `TokenResponse.RetainedFields`.
  Standard token fields cannot be retained, so secrets stay in `SecretString`;
- `UsesJSONRequestBody` for providers that document only JSON token requests,
  and fixed non-secret `AdditionalRequestParameters` that cannot replace a
  grant, client, or assertion parameter.

Like `providerhttp`, the package contains no provider host, error-code value,
scope, or credential: each connector passes those in from its own constants.

## Connector Steps

Connector Steps use `MapToOperationInput` to map application Step input to one
provider operation input. The mapper cannot fail and the branch target receives
only the current `QueryResult` or `MutationResult`. Applications should use an
initialization Step to validate start input and persist domain context before a
Connector Step. A Result Attribute is always optional. Configure one only when
the raw provider result must remain available outside the transition chain;
otherwise the result is already durable as the branch target's input.
Applications must register every configured Attribute and Stream explicitly in
the Flow persistence schema. The Connector SDK does not aggregate or register
those resources. Manifest progress declarations only control which typed Stream
fields code generation exposes; runtime operation definitions do not duplicate
or validate that metadata.

Generated Step and Trigger binding configs also accept a static
`ConnectorConfigurationUI`. A Flow composes release-owned UI units and binds
their ports to JSON Pointers in its own configuration shape. Dex CLI extracts
only static literals into the Flow Definition; dynamic UI composition is
rejected. UI metadata never contains selected values.

Load selected operation configuration once during startup:

```go
loaded, err := provider.LoadOperationConfiguration[ReplyConfiguration](project.Configuration,
    sdkgo.ConnectorConfigurationRef{
        ConnectorID: "slack", ConnectionName: "workspace", OperationID: "postThreadReply",
        FlowType: "ApprovalFlow", StepType: "PostCompletion",
    })
```

Pass the resulting `ConnectorLoadedConfiguration[ReplyConfiguration]` into the
Flow constructor and explicitly use `loaded.Value` inside
`MapToOperationInput`. The identity includes Flow and Step types, so two uses of
the same operation never share configuration implicitly.

When the configuration holds nothing for that identity, for example because
nobody has saved the Step's configuration yet, the error is
`projectconfig.ErrObjectNotFound`. Test for it with `errors.Is` to fall back to
a default; every other error means the saved value is invalid.

Every operation declares the standard `defect` branch. A Mutation declares the
standard `uncertain` branch only when the request may have reached the
provider, a read-back cannot confirm the outcome, and its `repeatOnUnknown`
tier forbids another send: always for `unsafe`, and once `maxSends` is reached
for `limited`. A `safe` Mutation retries an unknown outcome instead. A
Mutation that cannot produce uncertainty omits that branch and target. See
[Branch-only Result and strict Attempt](../docs/connector-contract.md#branch-only-result-and-strict-attempt).

### Step Execute retries

When a Query or Mutation definition leaves `StepDefaults.ExecuteRetry` nil,
the SDK supplies `DefaultConnectorStepExecuteRetryPolicy()`: one-second initial
delay, coefficient 2, five-minute maximum delay, unlimited attempts, and a
one-hour total duration. A Retry keeps trying transient failures within that
budget; when it runs out, the Flow fails unless the Step routes exhausted
retries to an `ExecuteFailure` recovery Step. The total duration can also cap
the first attempt (it does on the Temporal-backed Dex Server), so an Execute
timeout must be shorter than the policy's total duration to run for its full
duration; the omitted policy permits a timeout below one hour.

An explicit definition policy takes precedence. An application can replace
either policy for one Step with `StepOptionsOverride.ExecuteRetry`. This
replaces the entire policy; zero fields use Dex server defaults. Start with
`DefaultConnectorStepExecuteRetryPolicy()` and change the fields needed for
the override.

Omitting manifest `execution.retry` generates this default as a literal, so
connectors remain compatible with their pinned SDK releases. A manifest policy
with limited attempts or less than one hour requires `reason.kind` to be
`billedOperation`, `personWaiting`, or `duplicateWriteRisk`, and a specific
sentence in `reason.explanation`.

### Single-dispatch fence

Use `singledispatch.Fence` for a non-idempotent write that has no provider
deduplication guarantee. The operation's manifest declares
`execution: {executeMethodTimeout: 30s, durability: sync, dispatchFence: true}`.
Call `Decide` before credential resolution or provider lookups. Only
`SendAllowed` may call `Dispatch`; `ReadBackRequired` may reconcile a saved
provider ID, and otherwise selects uncertainty when no reliable read-back is
available. Record `notSent` before a pre-send Retry and `canResend` before a
Retry after a definite 429, 503, or proven undispatched request. A lost marker
never authorizes a second write. The Fences own all heartbeats for this Step;
do not record a nil heartbeat or allow another writer to replace their
checkpoint. Record a send-permitting marker only when the attempt has decided
to return Retry; `RecordNotSent` ends the send path for that attempt.
Construct exactly one Fence per Step call per attempt. The Fence methods are
safe for concurrent callers, and a five-second ticker re-records the claim
while a send is running; a blocked heartbeat can delay `Dispatch` returning.

From v0.39.0, one Step may make several fenced writes, such as an agent tool
that sends a Gmail message and then posts a Slack thread reply, also from
concurrent goroutines. Each Fence keeps the Marker of its own Call ID. Every
heartbeat that any Fence of the Step attempt records carries the Markers of
all its calls: the previous attempt's entries plus those recorded so far in
this attempt, so Fences never lose each other's entries. `Decide` reads only
its own Call ID's entry. A missing entry, or a heartbeat it cannot read,
counts as no marker: attempt one may send, and a later attempt assumes that
each earlier attempt sent once, which can only overcount. Only a heartbeat
read error from Dex, and an own entry with an impossible send count, fail
closed.

Each call has its own Call ID even when one Step calls the same operation
twice. `RunQuery`, `RunMutation`, and agent tools count the calls of each
operation in a Step attempt: the first keeps the Call ID derived from the Flow
ID, Step execution ID, connector ID, and operation ID, and the n-th call mixes
n into that derivation, so idempotency keys of single calls never change. The
count restarts each attempt, so a Step must make its connector calls in a
deterministic order, for example sequentially in input order. Calls of the same
operation started concurrently in a varying order could swap Call IDs between
attempts, so concurrent Mutation calls of one operation in a Step are
unsupported: `RunMutation`, and an agent tool, selects `defect` without
invoking the operation when an earlier call of the same operation in the Step
attempt is still running. The refused call still consumes its place in the
count, so the Call IDs of later calls depend only on call order, never on
which calls happened to overlap. Mutations of different operations may run
concurrently, and Queries are not restricted.

When `RecordProviderID`'s heartbeat fails, the Fence returns the error but
keeps the provider ID in the Step attempt's checkpoint, so a later heartbeat of
any Fence in the Step carries it, and refuses `RecordCanResend`. A
`dex.Context` test fake that embeds a nil `context.Context` still works with
`RunQuery`, `RunMutation`, and Fences.

The heartbeat format is internal to the connector SDKs and may change between
releases. Hosts, including agent hosts, must not parse it; classify a result
by the connector's selected branch. Connector tests seed a prior attempt's
checkpoint with `singledispatchtest.Context.SetPersistedMarkers`.

An application Mutation that runs its own checks before it calls a fenced
connector write, such as a tool that reads an external API and then sends a
Gmail message, can read how many sends of that write earlier attempts may have
made. `singledispatch.MaximumPriorSends(ctx, callID)` returns the upper bound
that `Decide` of the Fence for that Call ID computes in this attempt,
`Decision.MaximumPriorSends`, without a Fence and without parsing the
checkpoint. Pass the Call ID that the write's Fence uses:

- When the Mutation's `Invoke` calls the wrapped operation's `Invoke` with the
  `Call` it received, the wrapped Fence uses that Call's ID, so pass
  `call.ID`; `sdkgo.NextCallID` would name a different call there.
- When the Mutation starts the write as its own call in the same Step, through
  `RunMutation` or an agent tool, `sdkgo.NextCallID(ctx, operation)` names it:
  it returns the Call ID that the next call of the operation in the Step
  attempt gets, and it counts nothing, so call it before the write starts.
- A write in a separate Connector Step cannot be read from another Step. That
  Step has its own Step execution ID, so its Call ID differs from the one
  `NextCallID` derives elsewhere, and its checkpoint is in its own heartbeat.

When the application's check refuses on a retry whose bound is above zero, an
earlier attempt may already have sent, so the Mutation selects `uncertain`,
which an agent host reads as unknown. A definite refusal would let the caller
start a new call with a new Call ID and an empty fence, which sends again. When
the read returns an error, the bound is unknown, so return Retry. The read
records no heartbeat and does not count sends of the current attempt. The
example below starts its write as its own call with `RunMutation`.

From [`singledispatch/prior_sends_example_test.go`](singledispatch/prior_sends_example_test.go):

```go
func (mutation notifySubscriberMutation) Invoke(call sdkgo.Call, input SendNoteInput) sdkgo.MutationAttempt[NotifySubscriberOutput] {
	sendCallID, err := sdkgo.NextCallID(call.Context, sendNoteDefinition.Operation)
	if err != nil {
		failure := sdkgo.Failure{Kind: sdkgo.FailureLocalDefect, Provider: "example-app", Operation: "notifySubscriber", Message: "the note call cannot be named"}
		return sdkgo.NewMutationBranch(sdkgo.DefectBranchID, NotifySubscriberOutput{}, &failure, sdkgo.Receipt{})
	}
	if !mutation.subscribers[input.Recipient] {
		failure := sdkgo.Failure{Kind: sdkgo.FailureConflict, Provider: "example-app", Operation: "notifySubscriber", Message: "the recipient is not subscribed"}
		priorSends, err := singledispatch.MaximumPriorSends(call.Context, sendCallID)
		if err != nil {
			return sdkgo.NewMutationRetry[NotifySubscriberOutput](failure, 0)
		}
		if priorSends > 0 {
			// An earlier attempt may have sent the note; a definite refusal would invite a duplicate.
			return sdkgo.NewMutationUncertain(NotifySubscriberOutput{}, failure, sdkgo.Receipt{})
		}
		return sdkgo.NewMutationBranch("unsubscribed", NotifySubscriberOutput{}, &failure, sdkgo.Receipt{})
	}
	connection := sdkgo.ConnectionRef{Provider: "example-notes", Name: "work"}
	result, err := sdkgo.RunMutation(call.Context, mutation.sendNote, connection, input)
	var retryErr *sdkgo.RetryError
	if errors.As(err, &retryErr) {
		return sdkgo.NewMutationRetry[NotifySubscriberOutput](retryErr.Failure, 0)
	}
	if err != nil || result.Branch != "sent" {
		failure := sdkgo.Failure{Kind: sdkgo.FailureTransport, Provider: "example-app", Operation: "notifySubscriber", Message: "the note may have been sent"}
		return sdkgo.NewMutationUncertain(NotifySubscriberOutput{}, failure, sdkgo.Receipt{})
	}
	return sdkgo.NewMutationBranch("notified", NotifySubscriberOutput{NoteID: result.Value}, nil, sdkgo.Receipt{})
}
```

The initial budget is the smaller of Execute timeout and remaining Step time.
The request context ends after 7/12 of that budget by default, or at the
fraction selected with `WithWriteWindow` (at most 5/6). A send is refused when
less than budget/10 remains before that request deadline. Keep the default
when read-back needs time; choose the window deliberately for long operations
such as OpenAI `createResponse` (150-second Execute timeout, 87.5-second default
request window).
For an HTTP write, call `singledispatch.PrepareHTTPWrite(request)` after
constructing the request and before `http.Client.Do` inside `Dispatch`'s send
callback. Go's HTTP transport may otherwise transparently replay a request
with `Idempotency-Key` or `X-Idempotency-Key` when `GetBody` is present. The
helper clears `GetBody` and supplies a non-replayable empty body when needed.
It must do so even for bodyless writes to block HTTP/2 `PROTOCOL_ERROR`
replay. Under HTTP/1.1, a prepared bodyless POST, PUT, or PATCH uses
`Transfer-Encoding: chunked`; verify the provider accepts this before
migrating that endpoint.
An HTTP request used by the fence is single-use.

Releases before v0.39.0 recorded one Marker as the whole heartbeat. When that
Marker's Call ID equals the call's ID, `Decide` reads it as the call's entry
and keeps its state and provider ID, so a redeployed Worker never resends a
write that the earlier release recorded as accepted. A missing send count is
read as the Marker's attempt for `claimed` and the attempt minus one
otherwise. Later heartbeats carry that entry forward in the map format, even
when another Call ID's Fence records first. A legacy Marker of another Call ID,
and any other unreadable value, still counts as no marker. Fences always write
the map format. Releases before v0.39.0 fail closed on the new checkpoint
format.

### Bounded resend for `repeatOnUnknown: limited`

From v0.37.0, a Mutation definition carries `RepeatOnUnknown` and `MaxSends`
from the manifest's `execution.repeatOnUnknown` and `execution.maxSends`. A
`limited` operation passes the call's cap to its Fence:
`singledispatch.NewFence(call, timeout, singledispatch.WithMaxSends(call.MaxSends()))`.
`Call.MaxSends` returns the application's per-Step override or the
definition's cap, and 1 for every other tier; never hard-code the number.
Without `WithMaxSends`, or with 1, the Fence decides exactly as before.

With a cap of 2 or more, a later attempt that today gets `ReadBackRequired`
gets `ReadBackThenResendAllowed` while the upper bound of earlier possibly
effective sends, `Decision.MaximumPriorSends`, is below the cap. Read back
first when the provider allows it: a confirmed write selects the happy path,
and a definite absence or an inconclusive read-back permits `Dispatch`. A
saved `Marker.ProviderID` is read back before any resend. A connector without
read-back may call `Dispatch` directly. A pre-send Retry under this decision
records nothing, because `notSent` would let the next attempt skip read-back.
At the cap, the decision is `ReadBackRequired` and an unconfirmed write selects
`uncertain`. Every Fence, capped or not, records the exact `sendCount` in its
checkpoint entry, zero included, and `Decide` reads it exactly, so two sends
refused with 429 leave `MaximumPriorSends` at zero. An entry without the
count, such as one seeded from a `Marker` whose JSON omits zero, is counted
conservatively.

An application raises or lowers the cap of one Step with
`MutationStepConfig.MaxSends`, or the generated factory's `MaxSends` field, from
1 to `sdkgo.MaxSendsCeiling`. The factory rejects it for a `safe` or `unsafe`
operation. A raised cap adds the difference to a definition retry policy that
limits attempts; an explicit `StepOptionsOverride.ExecuteRetry` is used as
given. Direct `RunMutation` callers pass `sdkgo.WithMaxSends`, and agent hosts
pass it to `AgentTool.RunAttemptWithOptions`.

The complete runnable connector example is
[`examples/single-dispatch/main.go`](examples/single-dispatch/main.go). It uses a
fake Dex context and an HTTP test provider; the real-Dex checkpoint test runs in CI.

```go
// Copyright (c) 2026 Super Durable
// SPDX-License-Identifier: MIT

package main

import (
	"context"
	"errors"
	"fmt"
	"io"
	"net/http"
	"net/http/httptest"
	"strings"
	"time"

	"github.com/superdurable/dex-connectors-library/sdkgo"
	"github.com/superdurable/dex-connectors-library/sdkgo/singledispatch"
	"github.com/superdurable/dex-connectors-library/sdkgo/singledispatchtest"
)

var errRetry = errors.New("retry the Step")
var errUncertain = errors.New("write outcome needs operator reconciliation")

type noteConnector struct {
	client   *http.Client
	endpoint string
}

func (noteConnector) resolveCredential() (string, error) { return "example-token", nil }
func (connector noteConnector) send(ctx context.Context, credential string) (int, string, error) {
	request, err := http.NewRequestWithContext(ctx, http.MethodPost, connector.endpoint, strings.NewReader("example note"))
	if err != nil {
		return 0, "", err
	}
	request.Header.Set("Authorization", "Bearer "+credential)
	request.Header.Set("Idempotency-Key", "example-call")
	if err := singledispatch.PrepareHTTPWrite(request); err != nil {
		return 0, "", err
	}
	response, err := connector.client.Do(request)
	if err != nil {
		return 0, "", err
	}
	if err := response.Body.Close(); err != nil {
		return 0, "", err
	}
	return response.StatusCode, response.Header.Get("X-Note-ID"), nil
}
func (noteConnector) readBack(_ context.Context, providerID string) (bool, error) {
	return providerID == "note-1", nil
}

type noteSendAttempt struct {
	connector  noteConnector
	credential string
	status     int
	providerID string
}

func (attempt *noteSendAttempt) send(ctx context.Context) error {
	var err error
	attempt.status, attempt.providerID, err = attempt.connector.send(ctx, attempt.credential)
	return err
}

func (connector noteConnector) createNote(call sdkgo.Call) (string, error) {
	fence, err := singledispatch.NewFence(call, 30*time.Second)
	if err != nil {
		return "", err
	}
	switch decision := fence.Decide(); decision.Kind {
	case singledispatch.FailClosed:
		return "", errUncertain
	case singledispatch.ReadBackRequired:
		if decision.Marker.CallID != call.ID || decision.Marker.ProviderID == "" {
			return "", errUncertain
		}
		found, err := connector.readBack(call.Context, decision.Marker.ProviderID)
		if err != nil {
			return "", errRetry
		}
		if !found {
			return "", errUncertain
		}
		return decision.Marker.ProviderID, nil
	}
	credential, err := connector.resolveCredential()
	if err != nil {
		if checkpointErr := fence.RecordNotSent(); checkpointErr != nil {
			return "", errors.Join(errRetry, checkpointErr)
		}
		return "", errRetry
	}
	attempt := &noteSendAttempt{connector: connector, credential: credential}
	if err := fence.Dispatch(attempt.send); err != nil {
		if errors.Is(err, singledispatch.ErrCheckpoint) || errors.Is(err, singledispatch.ErrInsufficientTime) {
			return "", errRetry
		}
		return "", errUncertain
	}
	if attempt.status == 503 || attempt.status == 429 {
		if err := fence.RecordCanResend(); err != nil {
			return "", errors.Join(errRetry, err)
		}
		return "", errRetry
	}
	if attempt.status != 201 || attempt.providerID == "" {
		return "", errUncertain
	}
	// The accepted result is known even if its extra read-back checkpoint is lost.
	_ = fence.RecordProviderID(attempt.providerID)
	return attempt.providerID, nil
}

func main() {
	server := httptest.NewServer(http.HandlerFunc(func(response http.ResponseWriter, request *http.Request) {
		if request.Method != http.MethodPost {
			response.WriteHeader(http.StatusMethodNotAllowed)
			return
		}
		if _, err := io.Copy(io.Discard, request.Body); err != nil {
			response.WriteHeader(http.StatusBadRequest)
			return
		}
		response.Header().Set("X-Note-ID", "note-1")
		response.WriteHeader(http.StatusCreated)
	}))
	defer server.Close()
	ctx := singledispatchtest.NewContext("example-flow", "create-note")
	connector := noteConnector{client: server.Client(), endpoint: server.URL}
	providerID, err := connector.createNote(sdkgo.Call{Context: ctx, ID: "example-call"})
	if err != nil {
		panic(err)
	}
	fmt.Println(providerID)
}
```

## Text generation connectors

The llm connector exposes one `generateText` Query for every provider, built on
a shared framework in three subpackages instead of a request pipeline per
provider:

- `providerhttp` holds provider-neutral HTTP safety helpers: a client copy that
  never follows redirects, base-URL and header-safe credential checks, bounded
  body reads, `Retry-After` parsing capped at one hour, error-token extraction
  that never returns message text, a bounded server-sent event reader, and
  `NewAddressPolicyClient`, a client copy that connects only as an
  `AddressPolicy` allows. It resolves a host once, checks every resolved
  address, and dials only an address it checked. `PrivateNetworkHTTP` suits a
  connector whose URLs the connection owner enters: https to any address, plain
  http only when every address is loopback or private. `PublicHTTPS` suits a
  hosting platform's own provider calls: https to public addresses only.
  Link-local addresses such as the cloud metadata address, unspecified and
  multicast addresses are refused under both, and proxy settings are ignored.
- `textgen` holds the contract types (`TextGenerationRequest`,
  `TextGenerationResponse`, `Usage`, finish reasons, reasoning effort), the six
  branch IDs, the model-ID rules and precedence, the `ErrorRule` table, the
  portable structured-output subset with its transforms and post-validation,
  and `TextGenerationQuery`, the pipeline that implements
  `sdkgo.Query[TextGenerationRequest, TextGenerationResponse]`.
- `textgen/openaichat` is the OpenAI-compatible Chat Completions wire format,
  configured by a declarative `Profile`.

The root package stays provider-neutral. A subpackage holds a wire format only
when at least two connectors use it, and no `sdkgo` package contains a provider
host, model ID, error-code value, or credential: those stay in each connector's
manifest and profile. The contract is specified in
[Text generation connectors](../docs/connector-contract.md#text-generation-connectors).

### Build a generateText Query

A connector aliases the contract types and builds its Query once per client.
The fixture connector in
[`integrationtest/fixturellm/client.go`](integrationtest/fixturellm/client.go)
declares its provider's dialect:

```go
var chatProfile = openaichat.Profile{
	ProviderName:               ConnectorID,
	ChatCompletionsPath:        "/v1/chat/completions",
	InstructionsRole:           openaichat.InstructionsRoleDeveloper,
	MaxTokensField:             openaichat.MaxTokensFieldMaxCompletionTokens,
	Temperature:                textgen.TemperatureRange(0, 1.5),
	StructuredOutput:           textgen.StructuredOutputRules{Mode: textgen.StructuredOutputModeJSONSchema},
	ShouldSendStrictJSONSchema: true,
	Streaming:                  openaichat.StreamingPolicyAlways,
	ShouldRequestStreamUsage:   true,
	ErrorRules: []textgen.ErrorRule{
		{StatusCode: http.StatusTooManyRequests, ErrorToken: "fixture_quota_exhausted", Outcome: textgen.QuotaExhaustedOutcome()},
		{StatusCode: http.StatusBadRequest, ErrorToken: "fixture_content_filter", Outcome: textgen.BlockedOutcome()},
	},
	RateLimitHeaders: []string{"x-ratelimit-remaining-requests"},
	ModelRules: []openaichat.ModelRule{{
		ModelIDPrefix: "fixture-reasoner", Temperature: &temperatureNotAccepted,
		ReasoningEfforts: map[textgen.ReasoningEffort]string{textgen.ReasoningEffortLow: "low", textgen.ReasoningEffortHigh: "high"},
	}},
}
```

and returns the pipeline from its hand-written client, where the generated
Step factory finds it:

```go
wireFormat, err := openaichat.NewWireFormat(&chatProfile)
if err != nil {
	return nil, err
}
generateText, err := textgen.NewTextGenerationQuery(&textgen.TextGenerationQueryConfig{
	Definition: GenerateTextDefinition, WireFormat: wireFormat,
	BaseURL: config.Endpoint, ConnectionModel: config.Model,
	HTTPClient: resolved.httpClient, RequestTimeout: requestTimeout,
	ResolveCredential: func(call sdkgo.Call) (sdkgo.SecretString, error) {
		credential, err := credentials.Resolve(call)
		return credential.APIKey, err
	},
	MaxResponseBytes:    cmp.Or(config.MaxResponseBytes, defaultMaxResponseBytes),
	MaxStreamEventBytes: maxStreamEventBytes,
})
if err != nil {
	return nil, fmt.Errorf("fixture-llm: %w", err)
}
return &Client{generateText: generateText}, nil
```

```go
func (client *Client) GenerateText() *textgen.TextGenerationQuery {
	return client.generateText
}
```

`NewTextGenerationQuery` requires the operation ID `generateText`, exactly
the branches of `textgen.TextGenerationBranchDefinitions()`, and Step defaults
with sync Execute durability, a heartbeat timeout of zero or at least 10
seconds, and an Execute timeout longer than the request timeout. It trims the
connection model, so a blank one means every request must name a model. The
wire format carries the model-ID rule, because it follows from where the
model travels: `openaichat` sends it in the body and uses
`textgen.ModelIDRuleBody`. The constructor copies the wire format's map and
slices; its functions and any state they capture stay shared. A native API,
such as Claude Messages, supplies an `textgen.WireFormat` struct of functions from
its own module instead of a Profile; the pipeline, error table, schema checks,
and event reader stay shared.

Every Invoke runs the same order: resolve and validate the model, validate the
request against the wire format's declared `RequestFeatures` and the model's
rules, check and transform the structured-output schema, resolve a header-safe
credential, build the request, dispatch it, classify a non-2xx status, then
decode, map the finish reason, join non-reasoning text, and post-validate
structured output against the application's original schema. Every step
before dispatch selects `defect` without a provider request, and a non-zero
request field the wire format does not declare also selects `defect`, so an
older connector never silently ignores a newer field.

| Outcome | Branch or Retry | Failure kind |
| --- | --- | --- |
| Normal finish with text | `generated` | none |
| Output token limit | `truncated`, with any partial text | `RESPONSE_TOO_LARGE` |
| Content policy or refusal, or an error that a rule maps with `textgen.BlockedOutcome()`, such as a 400 `content_filter` | `blocked`, without text | `PROVIDER_REJECTION` |
| 401, 403, 404, 409, 501, and other 4xx | `providerRejected` | authentication, authorization, not found, conflict, or rejection |
| 402, or a quota rule such as a billing 429 | `providerRejected` | `QUOTA_EXHAUSTED`; never retried |
| 408, 429, 5xx except 501, a dropped connection, an interrupted event stream, a stall | Retry, after the provider's delay when it sends one | availability, rate limit, or transport |
| Malformed, oversized, or schema-mismatched response, or an unmatched 2xx error object | `invalidResponse` | protocol or response too large |
| Invalid model, request, schema, or credential | `defect`, zero requests | validation, authentication, or local defect |

A streaming request answered with a 2xx body that is not `text/event-stream`,
as from a gateway that ignores streaming, is decoded as a complete response,
so a finished generation or a 2xx error object is classified instead of being
retried as an interrupted stream. A structured-output mismatch names the JSON
pointer, never the value, and a returned number longer than 256 characters or
with an exponent beyond 400 selects `invalidResponse` before any exact
arithmetic. Failures and Receipts never contain prompts, provider message
text, or credentials; a provider model, response ID, or finish token that
contains the credential selects `invalidResponse`. A Receipt carries the Call
ID, provider, response ID, request ID, and only the rate-limit headers the
profile lists.

While an attempt is in flight, the pipeline records a nil Dex heartbeat every
5 seconds, so every valid `heartbeatTimeout`, including Dex's 10-second
minimum, detects a lost Worker even while a non-streaming provider stays
silent. The heartbeat stops before Invoke returns. It proves only that the
Worker's attempt is alive, so the request timeout, which should be the
Execute timeout minus 30 seconds, bounds a hung provider. A profile's
`StallTimeout` also returns Retry when no byte, counting keep-alive comments,
arrives for that long. A nil heartbeat clears any heartbeat checkpoint, so a
business Step that runs the Query through `sdkgo.RunQuery` must not rely on
its own heartbeat checkpoints. Keep the Step sync: an application override to
async durability sends a call that outlasts the seven-second local phase to
the provider a second time.

Streamed text reaches the Step's text Stream as it arrives, before the finish
reason is known, and a retry does not remove it. After a Retry the text
Stream can hold the interrupted attempt's partial text followed by the whole
text of the next attempt, and a streamed attempt that selects `blocked` or
`invalidResponse` can leave text on the Stream although its Result has none.
The Result's `Text` is the only authoritative text.

### Choose the model

The request's `Model`, trimmed, wins; a blank one uses the connection's model.
`RequestedModel` is set on every branch once the model is valid, and
`ServedModel` is the provider's echo. `textgen.ModelIDRuleBody` accepts 1 to 256
bytes of printable ASCII, and `textgen.ModelIDRulePathSegment` accepts a URL path
segment after stripping one `models/`. The shared cases in
[`textgen/textgentest/testdata/model_id_cases.json`](textgen/textgentest/testdata/model_id_cases.json)
pin both rules for the TypeScript picker.

An application reads a Step's model pick once at startup with
`provider.LoadOperationConfiguration`. An error that matches
`errors.Is(err, projectconfig.ErrObjectNotFound)` means no pick was saved, so
the Step inherits the connection's model. The Step's
`MapToOperationInput` then sets the loaded pick as the request's `Model`, and
an empty pick also inherits the connection's model.

### Prove a connector

`textgen/textgentest` holds the conformance kit. `RunTextGenerationExchangeSuite` runs
the provider-exchange cases against a credential-safe fake provider without
Dex, and `RunTextGenerationDexScenarios` runs one-Step Flows through a real
Worker. Both take closures, because each connector generates its own
Connection and Step config types. A Chat Completions connector describes its
replies with `openaichattest.NewProviderDialect`, as the fixture connector does
in [`integrationtest/fixturellm/exchange_test.go`](integrationtest/fixturellm/exchange_test.go):

```go
var fixtureDialect = openaichattest.NewProviderDialect(&openaichattest.ProviderDialectConfig{
	ConnectionModel: "fixture-model-a", AlternateModel: "fixture-reasoner-b", IsStreaming: true,
	QuotaExhaustedStatusCode: http.StatusTooManyRequests, QuotaExhaustedErrorToken: "fixture_quota_exhausted",
	ContentPolicyErrorToken: "fixture_content_filter",
})
```

```go
func TestGenerateTextFollowsTheExchangeContract(t *testing.T) {
	temperatureAboveRange, temperature := 1.6, 0.2
	textgentest.RunTextGenerationExchangeSuite(t, &textgentest.TextGenerationExchangeSuite{
		Dialect:  fixtureDialect,
		NewQuery: newFixtureQuery,
		LocallyRejectedRequests: []textgentest.NamedTextGenerationRequest{
			{Name: "temperature above the model range", Request: textgen.TextGenerationRequest{Temperature: &temperatureAboveRange}},
			{Name: "temperature on a reasoning model", Request: textgen.TextGenerationRequest{
				Model: "fixture-reasoner-b", Temperature: &temperature,
			}},
			{Name: "reasoning effort on a model without effort", Request: textgen.TextGenerationRequest{
				ReasoningEffort: textgen.ReasoningEffortHigh,
			}},
			{Name: "unmapped reasoning effort", Request: textgen.TextGenerationRequest{
				Model: "fixture-reasoner-b", ReasoningEffort: textgen.ReasoningEffortMax,
			}},
		},
	})
}

func newFixtureQuery(t testing.TB, connection textgentest.FakeConnection) *textgen.TextGenerationQuery {
	client := newFixtureClient(t, connection)
	return client.GenerateText()
}

func newFixtureClient(t testing.TB, connection textgentest.FakeConnection) *fixturellm.Client {
	t.Helper()
	client, err := fixturellm.New(fixturellm.Config{
		Model: connection.Model, Endpoint: connection.BaseURL, MaxResponseBytes: connection.MaxResponseBytes,
	}, sdkgo.StaticCredentialProvider[fixturellm.Credentials]{connection.Reference: {APIKey: connection.APIKey}})
	require.NoError(t, err)
	return client
}
```

A Chat Completions dialect also adds the optional cases: a content-policy
error when `ContentPolicyErrorToken` is set, a 2xx error object, an
interrupted stream and a complete body for a streaming request when
`IsStreaming` is set, and a request that sends no optional or sampling field.
`ErrorTokenPointers` places the error tokens where the Profile reads them, such
as `/type` and `/code` for a top-level error envelope, and the quota case
requires the Failure to name the quota token. The exchange suite runs without
Dex and records no text Stream; the real-Dex scenarios prove the streamed
text and its order.

The real-Dex scenarios use the Dex Server at `DEX_FLOW_SERVICE_ADDRESS`, or
`127.0.0.1:8801` when it is unset, and fail when that server is unreachable.
The caller's test file carries `//go:build integration`, as
[`integrationtest/llm_scenarios_integration_test.go`](integrationtest/llm_scenarios_integration_test.go)
does.

## Connector mocks

`connectormock` scripts connector operations for application tests that run
Flows on a real Dex Worker without calling a provider. `Query[IN, OUT]` and
`Mutation[IN, OUT]` implement `sdkgo.Query` and `sdkgo.Mutation` with the
operation's real definition, so the SDK validates each scripted answer as it
validates a provider connector: an undeclared branch, an invalid failure, or
an uncertain case on a Query still selects `defect`. A connector whose manifest
declares mocks also generates a mock package, such as `llm/llmmock`, that
builds these mocks for every operation; applications normally use that package.
`NewQuery` and `NewMutation` also accept sealed `WithRequestCheck` and
`WithAnswerCheck` options. A request check returns `*sdkgo.Failure` or nil;
the mock records a rejected call and selects `defect` with the same kind and
message without failing the test or consuming a case; a Failure that is
invalid, such as one with an empty kind or message, fails the test. An answer
check takes the request and the output of one named branch, whether a scripted
case or the default produced it. Its error reports an answer mismatch, naming
the default or a scripted case, with `t.Errorf` and selects `defect`. A mock
takes one request check and one answer check, and a second of either panics.
Operations without checks keep their existing behavior. Generated packages pass
these options when the manifest declares `mockChecks`.
For text generation operations, `textgen.ValidatePortableRequest` supplies
the request check. `textgen.ExtractStructuredAnswer` checks and extracts JSON
text; a connector answer check returns its error for the response's `Text`.

A generic Step can take a mock as its operation, as
[`integrationtest/connector_mock_integration_test.go`](integrationtest/connector_mock_integration_test.go)
does:

```go
checkStock := connectormock.NewQuery[stockRequest, stockLevel](t, checkStockDefinition)
checkStock.Respond(
	connectormock.Retry[stockLevel](sdkgo.Failure{Kind: sdkgo.FailureAvailability, Message: "warehouse busy"}, 0),
	connectormock.Branch(mockedInventoryFound, stockLevel{SKU: "sku-1", Quantity: 7}, nil),
)
flow := mockedStockFlow{checkStock: checkStock}
```

Scripting:

- `Respond(cases...)` queues cases that answer the next calls in order.
- `When(func(IN) bool, case)` answers every matching input and is never
  consumed. Rules are checked before the `Respond` queue.
- `ForFlow(idOrPrefix)` returns a script for the Flows whose ID starts with the
  value. The longest matching script answers first; a call it cannot answer
  falls through to the next matching script and then to the mock's own.
- `Default(cases...)` answers calls that no `Respond` or `When` case answers,
  in order, repeating the last. `Strict()` ignores every `Default`. A
  generated mock package installs the manifest default, so an unscripted
  Mutation call is answered with the happy path instead of failing the test.
  `Strict()` catches unscripted extra calls but cannot detect a missing call.
  Assert `Calls()` in Mutation tests to detect missing calls and verify the
  count, each input, and each branch.
- A call that nothing answers fails the test with `t.Errorf` and selects
  `defect`. A case that cannot be valid, such as an undeclared branch, fails the
  test when it is scripted and selects `defect` when it answers. A mock stops
  reporting once its test has finished, because a Worker can still call it
  during cleanup.

Cases:

- `Branch(id, value, failure)` selects a declared branch.
- `Retry[OUT](failure, after)` asks Dex to retry the Step, after the delay when
  it is positive. The retried attempt takes the next case.
- `Uncertain(value, failure)` selects the standard `uncertain` branch of a
  Mutation that declares it.
- `Paged(branch, page func(IN) int, pages...)` answers page `n` of a listing
  with `pages[n-1]`; a page outside the listing fails the test and selects
  `defect`. `CursorPageNumber(inputField, nextField, pages)` builds the page
  function from the listing's own JSON cursor fields, for numbered pages and
  page tokens alike.

A failure with an empty `Provider` or `Operation` is completed with the
operation's connector and operation IDs. A Mutation answers a repeated
idempotency key, which is the Call ID and therefore stable across the retries
of one Step execution, with its first terminal outcome without consuming a
case. `Calls()` returns each call's Flow ID, Call ID, idempotency key,
connection, input, and branch. `connectormock.RecordedCalls()` returns every
call that any mock in the process answered, without inputs and with stable JSON
field names, so a test harness can check that every wired branch was
exercised.

When the environment variable `DEX_CONNECTOR_MOCK_REPORT_DIR` names a
directory, every mock also writes each call it answers to
`connector-calls.json` there, so a harness needs no helper in the tests. The
file is one JSON object, `{"calls":[...]}`, in answer order. Each call has
`connection` (the logical connection name), `operation` (the operation ID) and
`branch` (the branch the SDK selected; absent for a Retry), plus `connectorId`,
`flowId`, `callId`, and the booleans `retry`, `replay` and `unscripted` when
true. The field names are stable. The directory belongs to one run, because the file accumulates every call of
the run, and a harness reads it after the tests end. Each call is added under
an in-process mutex and an exclusive `connector-calls.json.lock` file by
overwriting the document's closing `]}` in one write, so a call costs the same
however many came before, and parallel tests and several test processes of the
run lose no call. A lock held for 30 seconds fails the call, and a lock file
older than 10 seconds is removed as a killed process's. A write failure, or a
file that does not end as a document, fails the test. Without the variable
nothing is written.

`DecodeOutput[OUT]` strictly decodes a JSON fixture: unknown fields and
trailing data fail, and an output type with a `Validate() error` method must
pass it. Generated mock packages decode their manifest fixtures with it.

Mocks never write progress or text Streams and never resolve credentials. The
package imports `testing`; keep it in test code.

## Agent tools

An agent host, such as an MCP server, can offer a reviewed connector operation
to a model as a tool. This needs `sdkgo` v0.35.0 or later. Generated connector
code supplies an `AgentToolMetadata` per operation whose manifest sets
`agent.exposed: true`; see
[Agent tool metadata](../docs/manifest-authoring.md#agent-tool-metadata).
`NewQueryAgentTool` and `NewMutationAgentTool` bind the operation to one
connection and return a sealed `AgentTool`. They reject metadata that does not
match the operation definition: another operation or kind, branches or Step
defaults that differ, an `agent.branches` key that is not an optional branch,
`unknown` on a Query, `uncertain` listed as `rejected`, `IsRetrySafe` on a
Query, or a `ToolName` other than the connector ID, an underscore, and the
operation ID in connectorctl's snake case (`listStoryIDs` is
`list_story_ids`). The vectors in `testdata/agent_tool_names.json` hold the
SDK and connectorctl to the same snake case.

`Effect()` gives the Dex MCP effect class: `read` for a Query,
`idempotent_write` for a Mutation with `agent.retry: safe`, and
`non_idempotent_write` otherwise.

`RunAttempt(ctx, arguments)` decodes the JSON arguments strictly into the
operation input (one object, no unknown fields or trailing data; empty means
`{}`) and runs exactly one attempt through `RunQuery` or `RunMutation`. The
host supplies a Dex Step context whose Flow ID and Step execution ID stay the
same for every attempt of one tool call, because the Call ID and the provider
idempotency key derive from them. The attempt is classified in this order:

1. `uncertain` is `unknown`.
2. A Mutation `defect` is `unknown`, whatever `agent.branches` says and
   whether the connector or the SDK selected it.
3. A required branch other than `defect` is `succeeded`.
4. On a Mutation that uses the `singledispatch` Fence, any other branch is
   `unknown` when the Fence cannot prove that no request reached the
   provider: this attempt recorded a `claimed` checkpoint, even when
   `canResend` followed, or `Decide` withheld a send because of the prior
   checkpoint.
5. A branch listed in `agent.branches` takes its listed outcome.
6. An unlisted Mutation branch is `unknown`.
7. An unlisted Query branch, including `defect`, is `failed`: the read changed
   nothing, but correcting the input is not known to help. A listed `rejected`
   Query branch, including `defect`, is `rejected`.

Rules 1, 2, 5, 6, and 7 match the in-process classification of Dex agents, so
a tool behaves the same in process and through an MCP server. Rule 4 is a
safety net, not a substitute for the listing. Dex shows a recorded
heartbeat only to the next attempt, so the Fence itself reports its decision
and its `claimed` checkpoints for the call's Call ID and attempt while
RunAttempt runs. Heartbeats that the operation records itself do not
change the result, and the operation receives the host's own context, so
every Dex API behaves as in a Step. Nothing clears a possible dispatch: an
attempt that sent, saw `canResend`, and then selected a `rejected` branch is
`unknown`, and concurrent attempts with the same Call ID and attempt, which
share one observation even on other connections, can only become more
conservative. A Mutation with its own checkpoint, or
none, is classified by its listing alone: list every branch the operation can
select after the request may have been sent as `unknown`.

A connector Retry returns the outcome `retry` with the Failure and any
`RetryAfter`, and the host decides whether to repeat. `HasInvokedOperation`
is false when the attempt ended before `Invoke`, so the provider was not
called. From v0.37.0, `RunAttemptWithOptions(ctx, arguments, options...)`
passes `RunOption` values to `RunQuery` or `RunMutation`, so a host sets one tool's
send cap with `sdkgo.WithMaxSends`, from 1 to `sdkgo.MaxSendsCeiling`, on a
Mutation whose `RepeatOnUnknown` is `limited`; every attempt of one call passes
the same value. A raised cap needs one attempt per send, so a host that limits
attempts adds the difference to its limit. `RunAttempt` is the same call
without options. Either returns an error instead
of an attempt when a `RunOption` is nil, out of range, or set on a tool that is
not `limited` (`ErrAgentToolRunOptionInvalid`), arguments do
not decode (`ErrAgentToolArgumentsInvalid`), the operation panics
(`ErrAgentToolPanicked`), or the result value does not encode as JSON
(`ErrAgentToolResultUnencodable`); only `HasInvokedOperation` is meaningful
then. Error text names a category or a Go type, never argument or result
content, so a host may log it.

From [`agent_tool_example_test.go`](agent_tool_example_test.go):

```go
tool, err := sdkgo.NewMutationAgentTool(postReplyMutation{}, sdkgo.ConnectionRef{Provider: "example-chat", Name: "work"}, metadata)
if err != nil {
	fmt.Println(err)
	return
}
fmt.Println(tool.Metadata().ToolName, tool.Metadata().Effect())

ctx := singledispatchtest.NewContext("agent-host", "tool-call-1")
for _, arguments := range []string{`{"text":"On it."}`, `{"text":""}`, `{"text":"hi","channel":"C1"}`} {
	attempt, err := tool.RunAttempt(ctx, json.RawMessage(arguments))
	if err != nil {
		fmt.Println("error:", err)
		continue
	}
	fmt.Println(attempt.Outcome, attempt.Branch, string(attempt.Value))
}
```

The example uses the `singledispatchtest` fake context; a host runs attempts
with its own Step context. An agent host loads a Dex Web `connections.json`
by path with `projectconfig.LoadDexWebConnectionsFile`.

A host that records which connection target a tool call was checked against
uses `ConnectionConfiguration.ConnectionTargetFingerprint`, a stable
`sha256:` value that includes Dex Web's `authorizationId`. From v0.36.0 the
host passes `projectconfig.ContextWithExpectedConnectionTarget` in the attempt
context, and the project credential provider then refuses a credential whose
connection was rebound. It returns `projectconfig.ErrConnectionTargetChanged`,
or `ErrConnectionTargetUnverifiable` for a source other than a Dex Web
connections file, before any provider request. A connector handles it as any
credential error and returns Retry: it is a definite not-sent outcome, never
`uncertain`. See
[Connection targets](projectconfig/README.md#connection-targets).

### Wrapping a connector operation

From v0.40.0, `QueryAttempt` and `MutationAttempt` have read accessors that
mirror the TypeScript SDK's attempt fields: `Kind()` (`AttemptKindBranch`,
`AttemptKindRetry`, or `AttemptKindUncertain`; empty for a zero attempt),
`Branch()`, `Value()`, `Receipt()`, `Failure()` (a copy, or nil), and
`RetryAfter()`. An application operation, such as an agent tool that adds the
thread and draft number to Slack's result or posts a note and returns its own
value, can then wrap a connector operation: its `Invoke` calls the wrapped
`Invoke` with the `Call` it received, reads the attempt, and returns its own
attempt for the same branch with the wrapped `Failure` and `Receipt`. Calling
the wrapped `Invoke` directly, rather than a nested `RunMutation` of the same
operation, which `RunMutation` refuses as a concurrent call, keeps the wrapped
call's Call ID, idempotency key, send cap, and Fence. A wrapper whose
`Definition` and `IdempotencyKey` delegate to the wrapped operation gets the
Call ID and key of a direct call. `Invoke` cannot return an error, so a wrapper
reports its own refusal as a declared branch.

From [`mutation_attempt_example_test.go`](mutation_attempt_example_test.go):

```go
func (wrapper reviewPostMutation) Invoke(call sdkgo.Call, input ReviewPostInput) sdkgo.MutationAttempt[ReviewPostOutput] {
	attempt := wrapper.postReply.Invoke(call, PostReplyInput{Text: input.Draft})
	review := ReviewPostOutput{MessageID: attempt.Value().MessageID, Draft: input.Draft}
	switch attempt.Kind() {
	case sdkgo.AttemptKindBranch:
		return sdkgo.NewMutationBranch(attempt.Branch(), review, attempt.Failure(), attempt.Receipt())
	case sdkgo.AttemptKindUncertain:
		return sdkgo.NewMutationUncertain(review, *attempt.Failure(), attempt.Receipt())
	case sdkgo.AttemptKindRetry:
		return sdkgo.NewMutationRetry[ReviewPostOutput](*attempt.Failure(), attempt.RetryAfter())
	default:
		return sdkgo.MutationAttempt[ReviewPostOutput]{}
	}
}
```

## Trigger bindings

Project configuration stores named connections and named Trigger bindings
separately. `Configuration.DecodeTriggerConfiguration` selects a binding by
connector ID, connection name, trigger name, and binding name. This allows
several Flows to reuse one provider connection without sharing their event
filters. Generated project Trigger factories also wrap the target in the
binding's durable inbox in project storage (`provider.NewDurableTriggerTarget`).
A source persists a matched event before provider acknowledgement and replays
pending events after a restart, on any replica. The inbox removes an event when
the target consumes it: the target returns nil, or it reports the event
undeliverable.

Before an inbox first reads its object, it creates an empty one with a
create-only write (`If-None-Match: *`); a conflict means the object already
exists. Without `s3:ListBucket`, S3 answers a read of a missing key with 403
instead of 404, so the inbox never reads a missing key, and a 403 always means
the grant does not cover the inbox. The application's grant needs `GetObject`
and `PutObject` on its scope's `trigger-inboxes/` objects and no `ListBucket`.

## Release and tests

The module is released independently with directory-prefixed tags such as
`sdkgo/v0.1.0`. Connector modules must require an already-published SDK
release.

The module requires the Dex Go SDK, `github.com/superdurable/dex/sdk-go`,
v1.45.16 or later. That is a minimum: an application may require any newer
stable Dex Go SDK release, and Dex Server stays compatible with earlier SDK
releases. Connector SDK v0.40.0 raised it from v1.26.0 for
`RPCInvokeOptions.RequestID`, which Dex Go SDK v1.45.3 began sending. The
breaking changes in Dex Go SDK releases since v1.26.0 include:

- v1.35.0: Workers and the Client's first call require server-zd 0.1.17 or
  later; Worker startup fails when `MaxConcurrentTasks` exceeds the server's
  `matching.maxConcurrentTasksCap` (256 by default); `RetryPolicy.TotalDuration`
  starts at the first hand-out and only gates another retry; a Step with no
  available Worker waits durably without consuming a retry; and a Step attempt
  interrupted after its hand-out committed fails with `NOT_COMPLETED` and
  consumes a retry.
- v1.43.0: `Client.TriggerContinueAsNew` and the other continue-as-new APIs,
  `SearchFlowsOptions` with `Client.SearchFlowsWithOptions`, and the
  `InternalHandlerTimeout` wait options are removed, and generated bindings
  rename `FlowExecutionID` to `FlowRunID`.
- v1.45.0: a Step type containing `-` cannot start SubFlows.

Read the Breaking Changes in the
[Go SDK change log](https://docs.superdurable.io/reference/go/changelog/)
before upgrading. Dex Go SDK v1.25.0 uses pull Workers exclusively. Clients and Workers
need the Dex Server address, without a Worker address or target. Dex Go SDK
v1.5.0 began registering Flow and Step types by their Go type name without the
package, and Dex CLI v1.5.0 renders Flow definitions with the same names.
Connector factory Steps are generic and name
themselves through `GetStepType`, so their registered names do not change.
Dex Go SDK v1.2.1 renamed `dex.FlowNotActiveError` to
`dex.FlowNotActiveOrNotFoundError`, and v0.12.1 replaced
`dex.WaitHandlerTimeoutError` with `dex.RequestTimeoutError`. Connector SDK
releases through `sdkgo/v0.18.0` use `dex.FlowNotActiveError`, so they do not
build with Dex Go SDK v1.2.1 or later. An application that uses a newer Dex Go
SDK requires a later Connector SDK release directly; Go then selects it for
every connector the application uses.

Run its supported checks without the repository workspace:

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

The `integrationtest` package behaves like an independently authored
connector. It defines typed Connection and Credentials, Query and Mutation
operations, operation-specific Step factories, branch targets, an Attribute,
and a progress Stream using only this module's public API. It also drives
Trigger delivery through the durable project inbox:

- an approval after completion, and an approval in a thread without a Flow;
- a handler rejection, and a handler that returns another Flow's Dex error;
- an RPC event delivered twice that Dex applies once, for a locking RPC that
  answers the repeat without running and for an RPC without locks that runs
  again with its changes discarded, a `WithTriggerRPCName` wire name, and a
  redelivery whose input mapper changed, which a Dex Server before 0.1.37
  drops as a request ID conflict and a later one answers with the first
  reply;
- a Flow-start input that cannot be encoded;
- a Flow start that the Dex Server rejects, replayed once the Flow is fixed;
- an RPC response the client cannot decode;
- replay while the Worker is unavailable;
- the log records for each skip, filter, backoff, recovery, and replay summary,
  with a sentinel that proves message text never reaches a record.

`connector_mock_integration_test.go` runs `connectormock` mocks on a real
Worker: a Retry whose retried attempt takes the next case with the same Call
ID, a Mutation whose Step loses its first response and replays the first
outcome for the repeated idempotency key, an unscripted call that fails the
test and sends the Flow to the unwired `defect` branch, and two concurrent
Flows answered by their own `ForFlow` scripts.

The `integrationtest/fixturellm` package is a fixture connector built on
`textgen` and `openaichat`. Its exchange test runs with the ordinary suite, and the
integration run adds the real-Dex text-generation scenarios: a generated
result streamed in order, a rate limit retried after its `Retry-After`, an
unwired optional branch whose Flow failure names the operation, connection,
branch, and safe failure kind and message, a Step's model pick overriding
the connection model, a provider that stays silent past Dex's minimum
heartbeat timeout, a Worker lost mid-exchange whose call is repeated on a new
Worker, and an interrupted stream whose partial text stays on the text Stream
before the retry's text. The silent provider takes about 20 seconds.

Run it against a real Dex Server:

```bash
GOWORK=off go test -tags=integration ./integrationtest/... -count=1 -v
```
