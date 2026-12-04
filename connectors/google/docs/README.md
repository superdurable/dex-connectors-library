# Google Docs Connector

Moved from `github.com/superdurable/dex-connectors-library/connectors/google/docs`.

> **Verification status: Dex-integrated, not live.** Ran on a real Dex stack against a local stand-in for Google Docs; no live Google account was used. See
> [verification status](../../../docs/verification-status.md) for what is and
> is not verified.

The Google Docs Connector reads a document as bounded Markdown or plain text
together with its revision ID, creates documents in a Drive folder with a
single-dispatch fence and read-back, and writes text only at the revision a
Flow read. It exposes operation-specific Dex Step factories:

- `docs.NewGetDocumentTextStep` renders the first tab of one document, without
  pending suggestions, as Markdown or plain text with its title and revision ID.
- `docs.NewCreateDocumentStep` creates one Google Doc from a title and optional
  plain-text or Markdown text in an optional Drive folder.
- `docs.NewReplaceDocumentTextStep` replaces the whole body or named text
  placeholders such as `{{effectiveDate}}` in one batch guarded by a revision.
- `docs.NewAppendTextStep` appends plain paragraphs to the end of the body in
  one batch guarded by a revision.

The connector never deletes, shares, or moves documents, and this release has
no Triggers.

## Rust

The Rust package implements `getDocumentText`, `createDocument`, `appendText`, and `replaceDocumentText`. The [document read Flow](rust/examples/get_document_text.rs)
uses the `google-docs-policies` connection and returns the first tab as Markdown
or plain text. With the Dex project environment configured, run
`cargo run --example get_document_text` from `rust/` and start
`RustGoogleDocsGetDocumentText` with a `documentId` and optional `format`.
The [append Flow](rust/examples/append_text.rs) adds paragraphs. The
[replace Flow](rust/examples/replace_document_text.rs) replaces the body or named
placeholders. Both accept the revision ID returned by the read operation.
The [create Flow](rust/examples/create_document.rs) accepts a title and optional initial text.
Run `cargo run --example create_document` and start `RustGoogleDocsCreateDocument`.
Its Worker test recovers an accepted document by ID after an incomplete Drive response.

## Java

The [Java read example](java/examples/io/superdurable/dexconnectors/googledocs/GetDocumentTextFlow.java)
uses `DocsSteps.newGetDocumentTextStep` to return the first tab of a document.
Configure the `google-docs-policies` connection in Dex Web. From `java/`, run
`./gradlew --include-build ../../../../sdkjava docsWorker` with the Dex project
environment configured. Start `JavaGoogleDocsGetDocumentText` with a
`documentId` and an optional `format` of `markdown` or `plainText`.
The [creation Flow](java/examples/io/superdurable/dexconnectors/googledocs/CreateDocumentFlow.java),
`JavaGoogleDocsCreateDocument`, accepts a title, optional Drive folder ID, and
initial plain text or Markdown. It looks up the stable call ID in Drive before
creating a file and reads back accepted writes when the reply is incomplete.
The same Worker serves `JavaGoogleDocsAppendText` and
`JavaGoogleDocsReplaceDocumentText`. Both take a document ID and the required
revision from the read result. The [append Flow](java/examples/io/superdurable/dexconnectors/googledocs/AppendTextFlow.java)
adds paragraphs. The [replace Flow](java/examples/io/superdurable/dexconnectors/googledocs/ReplaceDocumentTextFlow.java)
replaces the body or named placeholders. A retry reads the current document
before issuing a write. Worker verification uses a local Google HTTP stand-in.

## TypeScript

The TypeScript package is
[`@superdurable/connector-google-docs`](typescript/README.md) at `v0.1.1`.
It implements the same four operations and uses generated manifest OAuth and
Workspace delegation refresh wiring from Connector SDK `0.12.0`. Its
[`policy-documents` example](typescript/examples/policy-documents/README.md)
runs each operation through a real Dex Worker with the static `policy-docs`
connection. Go-recorded conformance scenarios replay provider requests and
outcomes across the TypeScript package. The TypeScript example was verified
against a local Google HTTP stand-in; live Google provider authorization and
calls remain unverified.

## Python package

The Python package implements the same four operations through operation-specific
Step factories and the generated Google OAuth and Workspace domain delegation
credential wiring. Install `dex-connector-google-docs==0.1.1` with Connector
SDK `0.12.0` or later. The checked-in [policy read example](python/examples/policy_read/README.md)
runs a Google Docs Query through a real Dex Worker and Client. Its local
integration test uses an inert credential and a fake Google HTTP boundary;
live Google OAuth consent, refresh, domain delegation, and provider calls are
unverified for this Python package.

## Scopes

Both authorization methods request exactly these canonical scopes:

| Scope | Why |
| --- | --- |
| `https://www.googleapis.com/auth/documents` | `getDocumentText`, `replaceDocumentText`, and `appendText` on every document the account can open, including templates people wrote in Google Docs. |
| `https://www.googleapis.com/auth/drive.file` | `createDocument` and its duplicate lookup. Only the Drive API can create a document inside a folder and tag it with a private app property; Drive's `files.create` accepts `drive`, `drive.appdata`, or `drive.file`. |
| `https://www.googleapis.com/auth/drive.metadata.readonly` | The Studio document and folder pickers list files the account did not create through this client. |

These are the narrowest scopes that cover the operations. `drive.file` alone
would make `documents.get` and `documents.batchUpdate` see only documents this
client created or a user opened with the Google Picker API, which the Studio
picker is not, so a human-written template would be invisible.
`documents.readonly` cannot write, and `documents.create` cannot place a
document in a folder or accept `drive.file`. `drive.metadata.readonly` lets
the pickers list names and IDs without reading or changing any content, where
`drive.readonly` would also allow downloading every file and `drive` would
allow changing and deleting them. Google classifies `documents` as sensitive,
`drive.file` as non-sensitive, and `drive.metadata.readonly` as restricted: an
External app stays in Testing with listed test users, uses an Internal
Workspace audience, or completes Google's restricted-scope verification before
it is published.

Google reports alias grants under their canonical URIs and Dex Web compares
granted scopes literally, so the manifest names each scope by its full URI.

## Authorization

- `google-oauth` is recommended for personal Google accounts and ordinary
  Workspace users. Dex requests offline access and refreshes the access token
  before it expires.
- `workspace-domain-delegation` is an administrator-only option. It signs an
  RS256 service-account assertion for the configured Workspace user and mints a
  delegated access token. The administrator authorizes the service account
  client ID for the same three scopes.

`CredentialRefreshDriver` delegates both token exchanges to
`sdkgo/oauthtoken`: the refresh-token grant with `ClientSecretPost`, and the
JWT-bearer grant with `SignJWTBearerAssertion`. Google access tokens always
expire, so a token without a recorded expiry is refreshed
(`RefreshWhenExpiryMissing`). `invalid_grant`, `invalid_client`,
`unauthorized_client`, missing refresh material, an invalid service-account
key or delegated user, and a returned scope list without all three scopes
require reauthorization. A Google 5xx is always retryable. If Google omits a
new refresh token, the prior value is kept. After a 401 the connector asks once
for a refresh, which the project connection performs only when the stored
expiry has passed, and then resends once; otherwise the 401 selects
`providerRejected`. There is never a refresh loop.

The driver never owns persistence. The project connection that
`NewProjectConnection` opens admits one refresh per credential generation
across application replicas and stores the complete replacement before the call
uses it. Refresh tokens, client secrets, and service-account keys stay in
encrypted project storage and never enter a Flow.

Load the project configuration once at application startup and open the
connection by the name its operations use, as
[`examples/policy-publish/main.go`](go/examples/policy-publish/main.go) does:

```go
project, err := projectconfig.LoadFromEnvironment(ctx)
if err != nil {
	return err
}
connection, err := docs.NewProjectConnection(project, policypublish.ConnectionName)
```

`projectconfig.LoadFromEnvironment` reads the `DEX_PROJECT_*` configuration
that Dex Web or Superverse Studio writes; see
[`sdkgo/projectconfig`](../../../sdkgo/projectconfig/README.md#application-loading).
Set the same `ConnectionName` beside the typed `Connection` in each operation:
a Step whose `ConnectionName` is empty or differs from its connection's name
panics at construction.

## Reading text

`getDocumentText` sends one `documents.get` with `includeTabsContent=true`,
`suggestionsViewMode=PREVIEW_WITHOUT_SUGGESTIONS`, and a field mask, so the
text and the revision ID come from the same response and pending suggestions,
which are not yet in force, are excluded. It renders the first tab's body:

| Docs content | `markdown` (default) | `plainText` |
| --- | --- | --- |
| Title, subtitle, Heading 1-6 | `#`, `##`, then one `#` per level | the heading text |
| Bulleted and numbered lists | `- ` or `1. ` with four spaces per nesting level; numbering continues per list | `- ` or `1. ` with two spaces per level |
| Tables | pipe table with the first row as header, `\|` escaped, cell paragraphs joined by spaces | cells separated by tabs, one row per line |
| Person, date, and rich-link chips | display text; a rich link becomes `[title](uri)` | display text |
| Footnote references, horizontal rules | `[^1]`, `---` | `[1]`, an empty line |
| Soft line breaks | a line break | a line break |

An ordinary paragraph that starts like Markdown structure, such as `# ` or
`1. `, is escaped. Inline styling, text-run links, images, equations, headers,
footers, footnote text, and tables of contents are omitted, so Markdown is a
reading rendering, not a lossless copy. `hasOtherTabs` reports tabs after the
first, which this release does not read.

`revisionId` is opaque. Google returns it only to a connection with edit
access and guarantees it for 24 hours; it is empty for a viewer. A document
whose JSON exceeds `maxResponseBytes`, or whose rendering exceeds
`maxTextBytes`, selects `tooLarge`, which still reports the title and revision
when they were read.

## Creating documents

Google documents no idempotency key for creating a Doc, and Drive's
pre-generated file IDs are not supported for Google Workspace types or
conversions. `createDocument` uses Drive's `files.create`: metadata-only for an
empty document, or one multipart upload that Drive converts into a Google Doc.
The metadata carries a private `dexIdempotencyKey` app property derived from
the stable Dex Call ID. [Drive file search](https://developers.google.com/workspace/drive/api/guides/search-files)
supports queries on that property.

The shared single-dispatch fence reads the previous Dex heartbeat before
credentials or Drive lookup. Sync durability commits that heartbeat promptly.
**Keep the Step sync:** a replay after a lost Worker must read the checkpoint
before deciding whether a create can be sent. Every attempt first searches for a tagged file; if found, it
returns that document without another create. The fence counts possible sends
against the send cap (`maxSends`, default 3). A 429, a 503, a proven
pre-send connection failure, or a refreshed 401 credential records that
nothing was created, so the next attempt searches again and resends. After a
429 or 503, the connector also searches once for the tagged file in the same
attempt.

An unknown outcome, such as a timeout, a lost connection, a 5xx, or a 409, is
searched by app property. A found file completes `created`. Otherwise the
attempt retries while the cap allows another send, and the next attempt
searches again before resending, also after a resend that Google rate
limited. A 2xx whose body is unusable, oversized, or breaks while read, and a
response of any other status whose body names a file ID, means Drive created
the document, so it is never resent: before any search the attempt saves the
file ID the body carries, or without an ID the acceptance itself, so an attempt
that ends during the search can never resend. It then searches once, saves the
found ID, and otherwise retries: a saved ID is read back on the next attempt,
and a saved acceptance makes later attempts search again without sending until
the cap, where `uncertain` is selected. A saved document ID is always read back
instead of resent. The search is bounded by the attempt deadline. A definite
refusal (400, 401, 403, 404, 411, 413, 414, 415, or 422) whose body was read in
full selects
`providerRejected` on the first send and is never resent; after an earlier
unconfirmed send it selects `uncertain`. A refusal body over the error limit
might hide a file ID, so it is an unknown outcome. Below the
cap, a rejected or invalid search after an earlier possible send, and an empty
search after a saved document ID, retry the search without sending; an
incomplete search retries even at the cap. Temporarily unavailable credentials
and a transient refresh failure after a 401 also retry. A connection that must
be reauthorized selects `defect` before any send and `uncertain` after an
earlier unconfirmed send. `uncertain` is otherwise selected only when the cap is reached and the
search still cannot confirm the create, and the example leaves that branch
unwired for manual reconciliation. HTTP writes use a bounded fraction of the
Step deadline and disable Go's transparent request replay.

When upgrading from v0.22.1, an in-flight `createDocument` Step can carry a
legacy `googleDocsDispatchedCallId` heartbeat, and any unreadable checkpoint
fails closed: the attempt searches Drive by `dexIdempotencyKey` without
sending a create. A found document completes `created`; otherwise the attempt
retries and never selects a terminal branch.

[Google's Drive error guide](https://developers.google.com/workspace/drive/api/guides/handle-errors)
recommends backoff for 429 and 503. It describes a 503 as an error during
processing, so whether a 503 always precedes file creation is **unverified**.
Drive also does not promise immediate search visibility for new app properties;
a 503 followed by a negative lookup may still risk a duplicate on resend.
The fake-provider and real-Dex integration tests exercise this policy, but no
live Google account verified the 503 or indexing behavior.

App properties are private to the OAuth client or service account that wrote
them, so the lookup finds only documents created through the same
connection. Drive lists Markdown among the formats it converts into Google
Docs; the import media type `text/markdown` matches Drive's documented export
type for Markdown but has not been checked against a live account's
`about.importFormats`. Whether `drive.file` may create a document inside an
existing folder this client did not create is also not verified live; if
Google refuses, the refusal selects `providerRejected` and nothing is created.

## Writing at a revision

`replaceDocumentText` and `appendText` take a `requiredRevisionId`, normally
the `revisionId` of a `getDocumentText` Step, and send one
`documents.batchUpdate` with `writeControl.requiredRevisionId`. Google applies
the batch atomically and only if the document is still at that revision;
otherwise it answers 400 and applies nothing. Because the revision is part of
the Step input, every replay of one Step execution carries the same revision.
Once one batch is applied the revision has moved, so
no second batch with that revision can apply. The operations therefore declare
`repeatOnUnknown: safe`, keep async durability, and retry every unconfirmed
outcome: a transport failure, a 5xx, a 409, any status outside 400, 401, 403,
404, 411, 413, 414, 415, and 422, or an unreadable 2xx is retried, and the
retry recognizes its own write.

Each attempt reads the first tab with suggestions inline, the view Google
requires for edit indexes, and then:

- at the required revision, builds and sends the batch;
- at another revision, or after a 400 that a fresh read shows moved the
  revision, writes nothing and selects the happy branch with
  `wasAlreadyApplied: true` when the document already holds the requested
  text, or `revisionChanged` with the current revision otherwise. A 400 at an
  unchanged revision selects `providerRejected`.

"Holds the requested text" means: for `wholeBody`, the body equals the text;
for `placeholders`, no requested placeholder remains and every non-blank
replacement occurs; for `appendText`, the body's last paragraphs are exactly
the appended text. A collaborator change after the required revision that
happens to produce the same state is reported as already applied. Placeholder
input is rejected when one placeholder contains another or a replacement
contains a placeholder, so this check is unambiguous for the connector's own
writes.

`replaceDocumentText` targets:

- `placeholders` replaces every case-sensitive occurrence of each placeholder
  with `replaceAllText` limited to the first tab, keeping the surrounding
  formatting. Every placeholder must occur in the body at the required
  revision; otherwise the operation selects `placeholderNotFound` with the
  missing ones and writes nothing. `replacements` reports Google's
  `occurrencesChanged` per placeholder.
- `wholeBody` deletes everything but the body's final newline and inserts the
  text as normal-style paragraphs without bullets or text styling.

`appendText` inserts the text before the body's final newline as new
normal-style paragraphs, or as the only paragraphs of an empty document.

Text Google would strip on insertion, such as control characters other than
tab and line feed, `\r`, and private-use characters, selects `defect`, so a
written document compares exactly with the request. Every write returns the
revision after the write from Google's write control, which chains into the
next guarded write without another read.

## Branches

Every operation uses `defect` for invalid local input, connection
configuration, or connector contract violations, before any request. A guarded
write whose connection must be reauthorized selects `defect` only on its first
attempt; a later attempt may follow a write that applied, so it returns Retry.
Temporarily unavailable credentials always return Retry.
`providerRejected` is a conclusive Google refusal, such as a revoked grant,
missing permission, or a connection without edit access. `notFound` is a
document the connection cannot see. `invalidResponse` is a malformed or
oversized response that a retry cannot fix. 429, 408, 5xx, and 403 rate-limit
reasons on reads return Retry, honoring `Retry-After` up to one hour. Error
responses are read with their own 64 KiB bound and classified by status.
Failures carry only a safe message and kind, never provider error text,
document content, or credentials. Only each operation's happy-path branch is
required; every other branch is optional and fails the Flow when unwired.

## Studio pickers

The manifest declares two read-only Studio commands that list non-trashed
Drive files with the connection's access token injected by Dex Web, across My
Drive, shared files, and shared drives:

- `listDocuments` filters to the Google Docs MIME type, most recently modified
  first, for the `documentPicker` unit with the `documentId` and
  `documentTitle` outputs;
- `listFolders` lists folders by name for the `folderPicker` unit with the
  `folderId` and `folderName` outputs.

Each unit pages through at most 20 pages, reports a truncated list, and accepts
a pasted ID or `docs.google.com/document` or `drive.google.com/drive/folders`
link for a file that is not listed; a pasted value saves a blank display name.
A Flow composes the units in a Step's `ConfigurationUI` and decides what blank
means there.

The `ui/` package builds the credential-safe Studio bundle published as
`connector-ui.tgz` with the Connector release. The repository requires a UI
artifact for any manifest that declares Studio commands or units, so the bundle
exists only to render the connection status and these pickers from the shared
`@superdurable/dex-connectors-react` components.

## Example

[`examples/policy-publish`](go/examples/policy-publish) is a runnable Dex Web
**Start Flow** example that reads a policy template, creates a document from
it, fills its placeholders at the revision it read, appends a publication
stamp, and reads the published text back.

## Mocks

The generated `docsmock` package supplies one happy-path answer for each
operation and branch cases for missing documents, size limits, revision
conflicts, rejected writes, and invalid responses. Defaults describe a policy
template, its draft in `fld_policies`, its placeholder fill, and its stamp.
Script read-back answers to match the Flow's document lifecycle. The runnable
real-Dex test uses the mock connection this way:

```go
mock := docsmock.New(t, ConnectionName)
mock.GetDocumentText().Respond(
	docsmock.GetDocumentTextDefault(),
	docsmock.GetDocumentTextRead(docs.GetDocumentTextOutput{
		DocumentID: "policyDraft1", Title: "Acme Refund Policy", RevisionID: "rev-draft-1",
		Format: docs.TextFormatPlainText, Text: "Refund Policy\nEffective {{effectiveDate}} for {{companyName}} customers.\n",
	}, nil),
	docsmock.GetDocumentTextRead(docs.GetDocumentTextOutput{
		DocumentID: "policyDraft1", Title: "Acme Refund Policy", RevisionID: "rev-draft-3",
		Format: docs.TextFormatMarkdown, Text: "# Refund Policy\n\nEffective 2026-10-01 for Acme customers.\nPublished by Dex.\n",
	}, nil),
).Strict()
```

Install the v0.23.0 connector with
`go get github.com/superdurable/dex-connectors-library/connectors/google/docs/go@v0.24.1`
after this release is published.

## Verification

```bash
GOWORK=off go test -race ./...
GOWORK=off go vet ./...
npm ci --prefix ui
npm test --prefix ui
npm run build --prefix ui
```

With the latest Dex development server running, the example owns its real
Worker, retry, duplicate-dispatch, persistence, and transition coverage:

```bash
GOWORK=off go test -tags=integration ./... -count=1 -v
```
