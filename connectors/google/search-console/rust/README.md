# Google Search Console for Dex Rust

The Rust crate provides six read-only queries. The example Workers load the static `google-search-console` connection from the Dex project. Configure the Google OAuth application and authorize the connected account using the [connector setup guide](../README.md).

| Example | Input | Result |
| --- | --- | --- |
| [list_sites](examples/list_sites.rs) | Empty object | Accessible property URLs and permissions |
| [get_site](examples/get_site.rs) | Property URL or domain property identifier | Permission level for the property |
| [query_search_analytics](examples/query_search_analytics.rs) | Property, inclusive dates, optional dimensions, search type and pagination | Grouped search performance metrics |
| [list_sitemaps](examples/list_sitemaps.rs) | Property and optional sitemap index | Submitted sitemaps with processing metadata |
| [get_sitemap](examples/get_sitemap.rs) | Property and full sitemap URL | Submission status and integer warning and error counts |
| [inspect_url](examples/inspect_url.rs) | Property, page URL and optional language | Index status returned by the URL Inspection API |

With the connection configured and Dex running, start a Worker with `cargo run --locked --example get_site`. Select another example name from the table to run its Worker. Each Query uses the connection’s current OAuth credential and the manifest retry policy.

Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex service and run `cargo test --locked --all-targets`. For a checkout containing the unreleased Rust Connector SDK, run from this crate with `cargo test --locked --all-targets --config "patch.crates-io.dex-connectors-sdk.path='$(cd ../../../../sdkrust && pwd)'"`. The provider tests replay the Go recordings and OAuth cases. Each example also exercises a 503 retry and a successful read through a real Worker using a loopback HTTP fixture.

Generate a strict FDG 2.0 for any example by substituting its source path in this command.

```sh
dexcli visualize examples/inspect_url.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/search-console-inspect-rust
```

Dex CLI 1.48.1 renders the imported Rust SDK `QueryStep` as an external Step and omits its outgoing edge. The Worker tests exercise each query’s successful transition to its completion Step.
