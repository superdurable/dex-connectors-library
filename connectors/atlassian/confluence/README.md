# Confluence Cloud Connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence/go@v0.25.1`.

The TypeScript package is `@superdurable/connector-atlassian-confluence@0.2.1`.
It implements all five operations with the same branch identities and OAuth
refresh declaration as Go, and from 0.2.0 the `pageChanged` Trigger. The
generated TypeScript models, Step factories, project credential decoders, and
mocks come from `connector.yaml`.
The [TypeScript read-page example](typescript/examples/read-page/README.md)
binds the static `confluence-policy` connection and verifies a page read
through a real Dex Worker and local Confluence stand-in, and the
[TypeScript page-changed example](typescript/examples/page-changed/README.md)
starts one Flow per changed page version through the same kind of stand-in. The
[recorded scenarios](../../../conformance/connectors/atlassian/confluence/scenarios.json)
replay all five operations against Go and TypeScript. Live Atlassian OAuth,
site selection, page writes, and comment delivery have not been verified.

Moved from `github.com/superdurable/dex-connectors-library/connectors/atlassian/confluence`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Confluence; no live Atlassian site was used. See
> [verification status](../../../docs/verification-status.md) for what is and
> is not verified.

This module searches, reads, publishes, updates, and comments on Confluence
Cloud pages through Atlassian's OAuth 2.0 (3LO) gateway,
`https://api.atlassian.com/ex/confluence/{cloudId}/wiki`. Pages, spaces, and
footer comments use REST API v2 (`/wiki/api/v2`); CQL search uses the REST API
v1 content search (`/wiki/rest/api/content/search`), because v2 has no CQL
endpoint.

## Rust package

The Rust package implements `searchPages`, `getPage`, `createPage`, `updatePage`,
`addComment`, and the `pageChanged` Trigger through the Atlassian OAuth gateway. See the [Rust package README](rust/README.md) for runnable Flows.

## Java package

The Java package implements `searchPages`, `getPage`, `createPage`, `updatePage`,
`addComment`, and the `pageChanged` Trigger through the Atlassian OAuth
gateway. The [Java package README](java/README.md) links to the runnable Flows.

## Python package

The [`dex-connector-atlassian-confluence`](python/README.md) package implements
all five operations at version `0.2.1`, and from `0.2.0` the `pageChanged`
Trigger. It requires `dex-connectors-sdk>=0.12.0` and a Python Dex SDK at least
`1.28.0`. Its [read-page example](python/examples/read_page/README.md) uses the
static `confluence-pages` connection and its
[page-changed example](python/examples/page_changed/README.md) the
`confluence-page-watcher` connection; both have real Dex Worker and Client
integration tests against a local Confluence stand-in. The Python port's provider scenarios
replay the Go connector's requests, branches, retries, output values, and
checkpoint behavior. Live Atlassian authorization, scope consent, site
selection, token refresh, and API behavior have not been verified.

| Operation | Kind | Durability | Happy branch | Other branches |
| --- | --- | --- | --- | --- |
| `searchPages` | Query | async | `searched` | `providerRejected`, `invalidResponse`, `defect` |
| `getPage` | Query | async | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `createPage` | Mutation | sync | `created` | `titleConflict`, `notFound`, `providerRejected`, `defect` |
| `updatePage` | Mutation | async | `updated` | `versionConflict`, `notFound`, `providerRejected`, `defect` |
| `addComment` | Mutation | sync | `added` | `notFound`, `providerRejected`, `uncertain`, `defect` |

Results, receipts, failures, and logs never contain Confluence's error text or
any token. A rejection names only the HTTP status, such as `Confluence rejected
the page with HTTP 400`. Page bodies are returned only as converted Markdown or
plain text, cut at a caller-chosen character limit.

The Go module also exposes one Trigger, which the Python and TypeScript
packages implement from 0.2.0, sharing the Go cursor documents byte for byte:

- `pageChanged` delivers each page created or updated in one space, or in every
  space the connection can view, by polling CQL search. See
  [pageChanged Trigger](#pagechanged-trigger).

| Capability | Go | Python | TypeScript |
| --- | --- | --- | --- |
| `searchPages`, `getPage`, `createPage`, `updatePage`, `addComment` | yes | yes | yes |
| `pageChanged` Trigger | yes | yes, from 0.2.0 | yes, from 0.2.0 |

Confluence Cloud webhooks are registered in an Atlassian Connect app descriptor
or a Forge app, and neither the v1 nor the v2 REST API has a webhook endpoint an
OAuth 2.0 (3LO) connection could call, so the Trigger polls.

## Mocks

The generated [`confluencemock`](go/confluencemock) package models a Remote work
policy in OPS across search, create, read, update, and comment operations.
Its search default has three cursor pages. Other cases cover missing pages,
title and version conflicts, and permission denials. The [runnable integration test](go/examples/publish-policy/flow/workflow_mock_integration_test.go)
uses the example Flow:

```go
	mock := confluencemock.New(t, ConnectionName)
	flow, harness := newConfluenceIntegrationHarnessWithConnection(t, mock.Connection())
```

Script a case for a different title or edit and inspect `Calls()` to verify
each operation input and call count. Mock answers make no Atlassian requests.

## Atlassian setup

Create one OAuth 2.0 (3LO) app at
<https://developer.atlassian.com/console/myapps/>:

1. **Create > OAuth 2.0 integration**, name the app, and accept the terms.
2. **Permissions > Confluence API > Add**, then **Configure**:
   - under **Classic scopes**, add `search:confluence`, which the v1 CQL search
     and the `pageChanged` Trigger's polls require;
   - under **Granular scopes**, add `read:page:confluence`,
     `write:page:confluence`, `read:space:confluence`,
     `read:comment:confluence`, and `write:comment:confluence`, which the v2
     endpoints require.

   The connection also requests `offline_access`, which makes Atlassian issue
   a rotating refresh token.
3. **Authorization > OAuth 2.0 (3LO) > Configure**: paste the Redirect URI
   Dex Web shows into **Callback URL** and save.
4. **Settings**: copy **Client ID** and **Secret** into the Dex Web form.
5. Choose **Connect**, pick the Confluence site on the consent screen, and
   accept. The app is private to its owner until **Distribution > Enable
   sharing** is on.

Dex requests `audience=api.atlassian.com` and `prompt=consent` and does not
use PKCE, which Atlassian's 3LO flow does not document. `CredentialRefreshDriver`
refreshes the access token five minutes before the `expires_in` Atlassian
reports, through `sdkgo/oauthtoken` with a JSON body, the client presented by
`client_secret_post`, and a response without `token_type` accepted. Atlassian
disables every refresh token when it issues the next one, so the driver always
stores the replacement. Atlassian answers an invalid or expired refresh token
with HTTP 403 and `invalid_grant`, and the driver then reports
reauthorization; a refresh token unused for 90 days expires. A refresh whose
`scope` lacks any requested Confluence scope also requires reauthorization.

### Choosing the site

Every operation works on one site, named by the non-secret `cloudId`
configuration (a UUID). The manifest renders the field with the `sitePicker`
unit, which lists the authorization's sites through the read-only
`listAccessibleSites` command
(`GET https://api.atlassian.com/oauth/token/accessible-resources`).

When `cloudId` is blank, the connector calls the same endpoint before its first
operation and uses the only site whose scopes include a Confluence scope. It
selects `defect` when the grant covers no Confluence site or several. The
resolved site is cached until the application restarts.

Two Dex Web gaps, which the Jira connector documents for `cli-v1.1.0` and
which were not re-checked with later releases, affect the picker, so the
unit always offers manual entry of the `cloudId` found at
`https://<your-site>.atlassian.net/_edge/tenant_info`:

- Dex Web renders a connection field's `studioUnit` as a plain text field, so
  the connection form shows `cloudId` as text.
- Dex Web accepts only a JSON object from a Studio command, and Atlassian
  answers `accessible-resources` with a top-level array, so the command fails
  with `CONNECTOR_PROVIDER_COMMAND_FAILED`.

### Choosing a space

The `spacePicker` unit lists current spaces through the read-only `listSpaces`
command (`GET https://api.atlassian.com/ex/confluence/{cloudId}/wiki/api/v2/spaces`,
sorted by name, 100 a page). Confluence answers with a JSON object, so the
command fits Dex Web's limits. The host stays fixed; only the `cloudId` path
segment and the `cursor` query parameter are declared, and the unit follows
the cursor in the `_links.next` URL. It stores `spaceId`, `spaceKey`, and
`spaceName`, and always accepts a typed space key. When the host reports no
connection `cloudId`, the unit asks for one used only for listing. Studio
commands send the stored access token, which Dex Web does not refresh; the
Worker's next Confluence call refreshes and persists it, and otherwise
**Reconnect** issues a new one.

## Project configuration

Dex Web or Superverse Studio saves the connection's settings and credentials in
the project configuration. The application loads that configuration once and
opens the connection by the name it declares, as
[`examples/publish-policy/main.go`](go/examples/publish-policy/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := confluence.NewProjectConnection(project, publishpolicy.ConnectionName)
if err != nil {
	return err
}
```

`LoadFromEnvironment` reads the `DEX_PROJECT_*` environment described in
[project configuration](../../../sdkgo/projectconfig/README.md). Credentials
stay in project storage, are read for every provider call, and are refreshed
first when the access token is missing, has no recorded expiry, or expires
within five minutes; `cloudId`, `endpoint`, `maxResponseBytes`, and
`pollInterval` are startup configuration.

## Operations

Every operation bounds its requests by 25 seconds in total and each request by
20 seconds, below the 30-second Execute timeout. Redirects are never followed.
After a 401, the connector asks once for a refresh. Project storage refreshes
only when the recorded expiry has passed, and the connector then resends once,
because Confluence rejects an unauthenticated request before acting on it;
otherwise the 401 selects `providerRejected`. A response that contains the
access token is never returned. 408, 429, 5xx, and
transport failures of reads retry, honoring `Retry-After`.

### searchPages

`PageSearchFilter` turns typed values into escaped CQL that always starts with
`type = page`, so no caller text can change the query. The example searches its
space for the policy title:

```go
func MapToSearchPagesInput(request PublicationRequest) confluence.SearchPagesInput {
	return confluence.SearchPagesInput{
		Filter:   confluence.PageSearchFilter{SpaceKeys: []string{request.SpaceKey}, TitlePhrase: request.Title},
		PageSize: maximumRelatedPolicies,
	}
}
```

It sends `type = page AND space in ("OPS") AND title ~ "\"Remote work policy\""
ORDER BY lastmodified DESC`. Every set field adds one clause:

- `SpaceKeys`: `space in (...)`, such as `OPS` or a personal `~...` key.
- `TitlePhrase`: `title ~` with the phrase quoted once for text search and
  once for CQL. Text search ignores case and punctuation.
- `Labels`: `label in (...)`, pages with at least one of the labels.
- `ModifiedSince`: CQL compares `lastmodified` dates in the authorizing user's
  Confluence time zone, so the connector sends the date half a day earlier and
  removes pages modified before the exact instant from each result page. A page
  can therefore hold fewer results than `PageSize`.
- `AdditionalCQL`: one caller-built clause ANDed in parentheses, at most 4096
  characters. Its parentheses and quotes must balance outside string literals
  and it cannot contain `ORDER BY`, so it cannot widen the query beyond pages
  or the typed clauses. Quote outside values with `confluence.QuoteCQLString`.
- `Order`: `lastModifiedDescending` (the default), `createdDescending`, or
  `titleAscending`.

`PageSize` is 1 to 100 (zero requests 25), and `NextCursor` continues the same
filter from the cursor in Confluence's `_links.next`. Results carry the page ID,
title, status, space ID and key, version number, last-modified time, and web
URL, never the body. Search is eventually consistent: a page created or changed
seconds ago can be missing, so never use search to decide whether a write
happened.

### getPage

`GetPageInput` names a numeric `PageID` and reads `GET /pages/{id}` with the
`storage` body (the default) or `atlas_doc_format`. The Value carries the title,
status, space, parent, author, creation time, the current `Version.Number`, and
`Body` converted to Markdown (the default) or plain text, cut at
`MaxBodyCharacters` (1 to 131072, zero keeps 32768) with `IsBodyTruncated`.

The storage reader keeps headings, paragraphs and line breaks, bold, italic,
strikethrough, code, links, lists, task lists, block quotes, tables, rules, the
`code` and `noformat` macros as fenced code, the `info`, `note`, `warning`,
`tip`, and `panel` macros as block quotes, other macros' rich-text bodies, page
links by their text or title, and the status macro's title. Images, mentions,
and macros without a readable body are dropped. The Atlassian Document Format
reader keeps the same structure, mentions, emoji, dates, and cards.

### Writing text

`createPage`, `updatePage`, and `addComment` take a `Body` of at most 262144
characters and a `BodyFormat`:

- `markdown` (the default) is a subset: ATX headings, paragraphs, bullet,
  ordered, and task lists with nesting, block quotes, fenced code, pipe
  tables, rules, and bold, italic, strikethrough, code, and link spans. A
  single line break inside a paragraph is kept as a line break, unlike
  CommonMark. Only `http`, `https`, and `mailto` links become links. Fenced
  code becomes a `<pre>` block, which keeps no language.
- `plainText` splits paragraphs on blank lines and keeps other line breaks;
  nothing is markup.

The connector writes Confluence storage format itself and escapes every text
value, so caller text can never become an element or a macro. Markdown that
`getPage` returns for content in this subset, other than a fence language,
parses back to the same structure.

### createPage

`CreatePageInput` names exactly one of `SpaceID` (as the space picker stores
it) and `SpaceKey`, which the connector looks up first; an optional
`ParentPageID`, where blank uses the space homepage; a one-line `Title` of at
most 255 characters; and the body.

Confluence has no idempotency key, but it keeps one page per title in a space:
[CONFCLOUD-45279](https://jira.atlassian.com/browse/CONFCLOUD-45279), "Allow
creation of page with the same name within the same space", is gathering
interest, and [CONFCLOUD-2524](https://jira.atlassian.com/browse/CONFCLOUD-2524)
was closed Won't Fix. The operation relies on that rule:

| Outcome | Result |
| --- | --- |
| 200 with a valid page | `created` |
| 400, and a page with the title exists | `titleConflict` with that page's ID and version, or `created` when it is this Step's page |
| 400, and the title lookup is unavailable or unreadable | Retry after at least five seconds |
| 400 without such a page or with the lookup refused; 401, 403, 411, 413, 414, 415, or 422 | `providerRejected` |
| 404, or an unknown space key | `notFound` |
| 429 or 503 | Retry after `Retry-After` |
| DNS, connect, or TLS failure before any connection opened | Retry |
| Timeout, dropped connection, 3xx, 408, 409, another 4xx, another 5xx, or an unusable 2xx body | look the title up now: this Step's page selects `created`, another page `titleConflict`; otherwise Retry after at least five seconds |

The operation declares `repeatOnUnknown: safe`, because the one-page-per-title
rule makes a repeated create harmless; the send cap does not apply to it.

A page found by title is this Step's page only when it was created no earlier
than a minute before the Step's first attempt, sits below the requested parent,
and has the requested content, compared as text without markup. Otherwise the
result is `titleConflict`, and an application that publishes a page by title
updates the page it names, as the example does. `IsConfirmedByTitleLookup`
reports a `created` found this way.

Before sending, the operation records a Dex heartbeat checkpoint with the send
time. A later attempt of the same Step execution, such as the retry after a
lost Worker, finds it and looks the title up first: it reports the page it
finds and sends again only when no page has the title, which Confluence then
refuses to duplicate. A 429, a 503, or a provably unsent request clears the
checkpoint. Dex sends the heartbeat without waiting for it to persist; when a
checkpoint is lost that way, the retry's create fails on the title and the
lookup reports the page as `created`, or as `titleConflict` when it cannot
attribute it, never a second page.

### updatePage

`UpdatePageInput` names the `PageID`, the `Title` after the update, the
complete new body, and `NextVersionNumber`, which Confluence requires: the
version number `getPage` returned plus one. An optional one-line
`VersionMessage` of at most 200 characters is shown in page history. The
connector appends a marker derived from the Step execution's call ID, such as
`[dex:3f9a2c1b7e04d5a6]`, and uses it to recognize its own version.

Confluence accepts each version number once, so a repeated update cannot apply
twice; it is refused. The v2 API documents 409 only for spaces that require
approval before publishing, so the connector reads the page after any 400
instead of trusting the status; a 409 is an unknown outcome, read back the same
way except that an unchanged page retries:

| Page after the refusal | Result |
| --- | --- |
| At `NextVersionNumber` with this Step's marker, or later with that version carrying the marker | `updated`, `IsConfirmedByReadBack` |
| At `NextVersionNumber - 1` | `providerRejected`: Confluence refused the content itself |
| At any other version | `versionConflict`, whose `VersionNumber` is the current version |

After a timeout, dropped connection, 408, a 5xx other than 503, or unusable 2xx
body, the same read decides; an unchanged page retries after at least five
seconds, because sending the same version again is safe, so the operation
declares `repeatOnUnknown: safe`. A 429 or 503 retries without reading back.
404 selects `notFound`; 401, 403, 413, and 422 select `providerRejected`; any
other status leaves a write's outcome unknown and is read back before a retry.
A refusal status whose body broke or exceeds 64 KiB is unknown as well, in
every write operation.

Every operation retries a temporarily unavailable credential store or broker
with nothing sent; a missing, invalid, or reauthorization-required credential
selects `defect`, or `uncertain` for `addComment` after an earlier possible
POST.

### addComment

`AddCommentInput` names the `PageID` and the body and sends one footer comment
with `POST /footer-comments`. Confluence has no idempotency key and allows any
number of identical comments, so the operation is a `limited` Mutation with
the default send cap of 3 possibly effective POSTs per Call ID:

1. It runs with sync durability.
2. Before sending, the shared single-dispatch fence records a Dex heartbeat
   claim that counts the send. If Dex does not record it, nothing is sent and
   the attempt retries. An unreadable or untrusted checkpoint retries without
   sending.
3. A 429, a 503, or a connection that never opened records that nothing was
   sent and retries.
4. A timeout, dropped connection, 3xx, 408, 409, another 4xx, or a 5xx other
   than 503 keeps the claim and retries after at least five seconds. Every
   attempt after a possible POST, including one after a resend that got a 429,
   first reads the page's 25 newest footer comments and selects `added` with
   `IsConfirmedByReadBack` when one created since a minute before the first
   attempt has the same text. Otherwise it sends again while another POST stays
   within the cap, and selects `uncertain` at the cap. A missing checkpoint
   counts each earlier attempt as a possible POST. A 404 on that read selects
   `uncertain`, because the earlier POST may have added the comment.
5. A 2xx whose body breaks, overflows the size limit, is cut off by the write
   deadline, or lacks a usable comment is never resent: the attempt reads the page's comments at once, and selects
   `added` when the comment is there and `uncertain` otherwise.
6. On the first POST, 404 selects `notFound`, and 400, 401, 403, 411, 413, 414,
   415, and 422 select `providerRejected`; after an earlier possible POST they
   select `uncertain`, because that POST may have added the comment.

A resend may add a duplicate comment when read-back misses the earlier one; at
most the cap of them exist. Set the Step's `MaxSends` to 1 to forbid any
resend.

An application handles `uncertain` without adding the comment again
automatically; the example leaves that branch unwired, so the Flow fails.

## pageChanged Trigger

`pageChanged` polls Confluence's CQL
[content search](https://developer.atlassian.com/cloud/confluence/rest/v1/api-group-content/)
and delivers one `confluence.PageChangedEvent` per new page version. It is
built on the Connector SDK's durable poll Trigger kit
([`sdkgo/pollingtrigger`](../../../sdkgo/README.md#polling-triggers), sdkgo
v0.38.0) and uses only the `search:confluence` scope the connection already
requests.

- **Query.** Each scan sends
  `type = page [AND space = "<key>"] AND lastmodified >= "<yyyy-MM-dd HH:mm>" ORDER BY lastmodified DESC`
  with `limit=100` and `expand=space,version`, and follows the search cursor in
  `_links.next`. CQL
  [dates](https://developer.atlassian.com/cloud/confluence/cql-fields/) have
  minute precision and are read in the authorizing user's Confluence time
  zone, so the date bound is widened by twelve hours. The scan itself is
  bounded by each result's absolute `version.when`: it stops at the first page
  older than the window.
- **Window.** A scan covers every page modified since ten minutes before the
  previous scan began. The lookback covers clock skew and search index lag of
  up to ten minutes; an edit indexed later than that is missed.
- **Seen versions.** The cursor's keyed snapshot keeps each recently seen
  page's version number and time. A result whose version is not newer than
  the stored one, including an older version a lagging index still returns,
  is skipped. Entries older than the next window are dropped when a scan
  completes. At 10,000 entries the least recently seen are evicted, which can
  repeat a version but never lose one.
- **Baseline.** The first poll of a binding records every page modified in the
  lookback window as seen. No existing page is delivered.
- **Change kind.** `created` is version 1 and `updated` is any later version.
  A page edited several times between two polls arrives once, at the version
  current when the poll read it, so `created` can be missed for a page
  created and edited before the next poll.
- **Pagination.** A scan reads at most 10 search pages per poll and continues
  on the next poll. A search cursor Confluence rejects with HTTP 400 restarts
  the scan from its first page with the same window, so nothing is skipped.
  Because the search is ordered newest first, a page edited during a
  multi-page scan moves ahead of the cursor and is read by the next scan.
- **Invalid cursor.** A stored cursor that cannot be decoded, or that names
  another site or space, records a new baseline and logs a WARN
  `poll cursor invalid; reseeding` record. Changes since the last poll are not
  delivered.
- **Rate limits.** Confluence answers a
  [rate-limited](https://developer.atlassian.com/cloud/confluence/rate-limiting/)
  request with HTTP 429 and `Retry-After` in seconds. A 429, or a 503 with
  `Retry-After`, pauses every binding of the connection for that wait, or backs
  off exponentially without it; a 429 from the accessible-resources site lookup
  does the same. Other failures back off per binding up to 15 minutes. None of
  them moves the cursor.
- **Delivery.** Delivery is at least once. The Trigger event ID hashes the
  site, page ID, and version number, so a refetch yields the same ID and a
  Flow target keyed by it starts one Flow per version.
- **Poll interval.** The connection's `pollInterval` setting is the delay
  between polls, at least 10 seconds. Each poll costs one search request when
  nothing changed.

`confluence.NewProjectPageTriggerRunner` is the durable path. It loads each
binding's saved space, records every change in the binding's project Trigger
inbox, and commits the scan position in the binding's project poll cursor only
after that, so a restarted or replaced replica neither misses nor repeats a
version. From
[`examples/page-changed/main.go`](go/examples/page-changed/main.go):

```go
triggerRunner, err := confluence.NewProjectPageTriggerRunner(project, pagechanged.ConnectionName, confluence.ProjectPageTriggerRunnerConfig{
	PageChangedRoutes: []confluence.ProjectPageChangedTriggerRoute{{
		BindingName: pagechanged.PageChangedTriggerBinding,
		Target: sdkgo.NewDexFlowTriggerTarget(client, flow, pagechanged.AcceptEveryPageChange, pagechanged.ResolveFlowID,
			pagechanged.MapToFlowInput, sdkgo.WithTriggerLogger(logger)),
	}},
}, confluence.WithLogger(logger))
```

`confluence.NewPageTriggerRunner` takes the targets and cursor stores directly.
A route without a cursor store keeps its position in memory. The generated
`confluence.NewPageChangedTrigger` factory always does, because it receives no
project storage. Such a binding records a new baseline on every process start,
so changes made while the process is stopped are lost. Use them only for tests
and demonstrations. Under `dexcli dev`, the poll cursor also stays in process
memory; hosted project storage keeps it.

The binding configuration is `confluence.PageChangedTriggerConfiguration`: the
`spacePicker` unit saves `spaceId`, `spaceKey`, and `spaceName`, and the
Trigger filters by `spaceKey`. A blank or unsaved binding watches every space
the account can view. Changing the space of a binding that already polled
records a new baseline. Restart the Worker after saving.

[`examples/page-changed`](go/examples/page-changed) is a runnable Trigger
example: the `pageChanged` binding starts one `ConfluencePageChange` Flow per
page version, which reads the page back as Markdown with
`confluence.NewGetPageStep` and records it.

## Duplicate dispatch

Both durability modes use the same attempts and retry rules. Sync persists a
result before the Flow advances; async may replay one lost before its batched
commit. `createPage` and `addComment` stay sync to reduce replay risk for writes
without a provider idempotency key. Their integration tests check one request
and one stored effect, while timeout tests check read-back and uncertainty.

`updatePage` keeps the async default. In the lost-Worker integration test,
Confluence saves version 3 before the Worker disappears. The replacement
attempt repeats that version, receives a conflict, and confirms it by read-back.
The page gains one version despite two update requests.

## Not in this release

- Push Triggers, because Confluence webhooks are app-level (see above), and a
  Trigger for comments, blog posts, or deleted pages.
- API-token (HTTP Basic) authentication, which Studio setup commands cannot
  send.
- Blog posts, inline comments, comment replies, drafts, labels and properties
  as writes, attachments, moves, and deletes.
- Writing raw storage format or Atlassian Document Format.

## Verification

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
```

With the latest Dex development server running, the examples own their real
Worker, retry, RPC, persistence, transition, and Trigger delivery coverage:

```bash
GOWORK=off go test -tags=integration ./... -count=1 -v
```

From the repository root, check the manifest, generated code, and UI:

```bash
go run ./cmd/connectorctl validate connectors/atlassian/confluence/connector.yaml
go run ./cmd/connectorctl generate --check connectors/atlassian/confluence/connector.yaml
(cd connectors/atlassian/confluence/ui && npm ci && npm test && npm run build)
```

The deterministic fakes cover every branch above, CQL escaping and injection
attempts, Markdown and plain-text conversion to storage, storage and Atlassian
Document Format conversion to Markdown and plain text, hostile and malformed
bodies, one refresh after a 401, a second 401, rate limits with `Retry-After`,
redirects, oversized responses, token reflection, site resolution, title
reconciliation, version markers, comment read-back, and the refresh driver's
JSON grant, rotation, 403 `invalid_grant`, outage, and scope checks. For
`pageChanged`, they cover the baseline, one delivery per version, stale-version
skipping, search cursor pagination and restart after HTTP 400, snapshot
expiry, 429 with `Retry-After`, and a cursor for another space. The
[`examples/page-changed`](go/examples/page-changed) integration tests run the
Trigger on a real Dex Worker and Client against an in-process Confluence site:
no baseline delivery, one Flow per version, versions saved while the Trigger
process is stopped delivered after a restart whose first search answers 429,
and a changed space recorded as a new baseline.

No live Atlassian credentials were used. The following live behavior is
unverified: Dex Web's form-encoded authorization-code exchange against
Atlassian's token endpoint, which documents JSON only; whether the returned
`scope` lists every requested scope, including `offline_access`, which Dex Web
requires; mixing classic and granular scopes in one grant; a
`http://127.0.0.1` Redirect URI in the developer console; the refresh exchange
and 403 `invalid_grant` shape; real response shapes of content search, pages,
page lookup by title, page versions, spaces, and footer comments; whether
`GET /pages?title=` matches titles exactly and immediately after a create;
whether Confluence enforces one page per title atomically and case-sensitively;
the status Confluence returns for a stale version number; the `Atl-Traceid`
response header; how Confluence rewrites written storage, which reconciliation
compares as text; CQL `lastmodified` time zone handling and `expand=space,version`
on content search; 429 and 5xx behavior under load; the `accessible-resources`
and `spaces` commands through Dex Web; the developer-console paths in the
setup guidance; and, for `pageChanged`, whether `ORDER BY lastmodified DESC`
orders by the same time as `version.when`, how far the search index lags
behind edits, whether an expired search cursor answers HTTP 400, and the
response to a deleted space key.
