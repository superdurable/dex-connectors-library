# Confluence Cloud connector for Rust

| Flow | Result |
| --- | --- |
| [Search pages](examples/search_pages.rs) | Matching page metadata and the `nextCursor` for another request with the same filter |
| [Read a page](examples/get_page.rs) | Page metadata, version, and converted body |
| [Add a footer comment](examples/add_comment.rs) | Comment ID, creation time, and whether reading the page confirmed the write |

`getPage` reads storage XHTML or Atlassian Document Format and returns Markdown
or plain text. The default output limit is 32,768 Unicode characters. Set
`maxBodyCharacters` from 1 through 131,072 to change it. `isBodyTruncated`
indicates that the limit cut the body.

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

Run the Worker with your Dex project and server configured in the environment.
The checkout supplies the Connector SDK during development.

```sh
cargo run --example search_pages
cargo run --example get_page
cargo run --example add_comment
```

To verify the Go recordings and the runnable Flow against the workspace SDK,
point `DEX_FLOW_SERVICE_ADDRESS` at a local Dex development server.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

The local Dex integration uses a saved OAuth connection and a loopback Confluence
service to verify site selection and recovery after HTTP 503 for searches and
both page body representations. The comment Flow recovers from an ambiguous
HTTP 500 through a single read-back and verifies that it sends just one POST.
The OAuth tests use a fixture token endpoint to
verify that the project stores a rotated token pair after expiry and preserves
the saved pair when a 401 does not prove expiry. Live Atlassian consent, the Dex Web site picker, and real search, page, and comment responses remain unverified.
