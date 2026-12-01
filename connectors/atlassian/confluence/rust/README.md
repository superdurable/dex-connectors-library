# Confluence Cloud connector for Rust

| Flow | Result |
| --- | --- |
| [Search pages](examples/search_pages.rs) | Matching page metadata and the `nextCursor` for another request with the same filter |
| [Read a page](examples/get_page.rs) | Page metadata, version, and converted body |
| [Create a page](examples/create_page.rs) | Published page ID, version, and URL |
| [Update a page](examples/update_page.rs) | Saved page version and whether page history confirmed the update |
| [Add a footer comment](examples/add_comment.rs) | Comment ID, creation time, and whether reading the page confirmed the write |
| [Watch page changes](examples/page_changed.rs) | One Flow per observed page version after the initial baseline |

`getPage` reads storage XHTML or Atlassian Document Format and returns Markdown
or plain text. The default output limit is 32,768 Unicode characters. Set
`maxBodyCharacters` from 1 through 131,072 to change it. `isBodyTruncated`
indicates that the limit cut the body.

`createPage` publishes Markdown or plain text in a space selected by ID or
key. Supply a parent page ID to publish below that page. After an ambiguous
response and before a retry sends another create, the Step looks up the
exact title in the same space. A matching recent page with the requested
parent and body confirms creation. Other pages with the title select
`titleConflict` and return the existing page and version.

`updatePage` replaces the page title and body. Set `nextVersionNumber` to
the version returned by `getPage` plus one. If the write is unconfirmed, the
Step reads the current or historical version message for its own marker. If
another writer saved the requested version, the Step returns `versionConflict`
with the current version.

`addComment` accepts Markdown or plain text and requires the connection to have
permission to add comments. After an ambiguous write, the Step reads the
page's newest footer comments for recently created matching text before using
another send.

In Dex Web, create the `confluence` connection using the [Atlassian
authorization guide](../README.md). Choose the Confluence site after Connect.
If the grant covers exactly one Confluence site, leave `cloudId` blank to use
that site. The Flow uses typed CQL filters for spaces, labels, a title phrase,
and a modification date. Use `quote_cql_string` for external values in a
caller-built clause.

For the page change Flow, set **Watched space** in Dex Web or leave it blank
to watch every visible space. The picker stores the ID, key, and display name.
Polling uses the space key and the connection's configured interval, and keeps
a ten-minute lookback over recently modified pages. The first poll records a
baseline. A restarted Worker uses the saved project cursor and replays pending
deliveries. A changed site or space records a new baseline. A page edited
multiple times between polls is delivered at the most recent version returned
by search.

Run the Worker with your Dex project and server configured in the environment.
The checkout supplies the Connector SDK during development.

```sh
cargo run --example search_pages
cargo run --example get_page
cargo run --example create_page
cargo run --example update_page
cargo run --example add_comment
cargo run --example page_changed
```

To verify the Go recordings and the runnable Flow against the workspace SDK,
point `DEX_FLOW_SERVICE_ADDRESS` at a local Dex development server.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

The local Dex integration uses a saved OAuth connection and a loopback Confluence
service to verify site selection and recovery after HTTP 503 for searches and
both page body representations. The create Flow verifies space-key lookup
and one POST when an ambiguous write becomes visible by title during a Dex
retry. The update Flow verifies the version marker stays stable across retries
and confirms the edit in page history after a later edit. The comment Flow recovers from an ambiguous
HTTP 500 through a single read-back and verifies that it sends just one POST.
The page change Flow verifies baseline suppression, durable cursor reuse
after restart, HTTP 429 backoff, expired continuation recovery, and the
delivery of newer versions without repeating stale versions.
The OAuth tests verify token rotation after expiry and preservation of the
saved pair after an unexpired 401. Live Atlassian consent, Dex Web picker
behavior against a connected site, and page, comment, and Trigger responses
from a real Confluence site remain unverified.
