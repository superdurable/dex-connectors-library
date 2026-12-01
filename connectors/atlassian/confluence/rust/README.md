# Confluence Cloud connector for Rust

The `dex-connector-atlassian-confluence` package implements
[`searchPages`](examples/search_pages.rs). The Flow returns metadata for the
matching pages and the `nextCursor` for another request with the same filter.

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
```

To verify the Go recordings and the runnable Flow against the workspace SDK,
point `DEX_FLOW_SERVICE_ADDRESS` at a local Dex development server.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

The local Dex integration uses a saved OAuth connection and a loopback Confluence
service to verify site selection and a search retry after HTTP 503. The OAuth
tests use a fixture token endpoint to verify that the project stores a rotated
token pair after expiry and preserves the saved pair when a 401 does not prove
expiry. Live Atlassian consent, the Dex Web
site picker, and real search responses remain unverified.
