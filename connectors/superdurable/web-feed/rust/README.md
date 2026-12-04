# Web Feeds for Rust

Use the five operation-specific Query Step factories to read public feeds, sitemap entries, advertised feed links, page metadata and readable page text. `Client::from_project` loads the named connection from Dex Web. `Client::new` binds an explicit `Config`. The built-in transport checks every DNS answer before connecting over HTTPS. It follows at most five redirects and applies the configured response limits.

The [runnable Worker](examples/read_feed.rs) registers `RustReadPublicFeed` with the static `web-feed-public` connection. Create this Web Feeds connection in Dex Web using the default settings, configure the project environment and start the Worker with `cargo run --example read_feed`. Start the Flow with `{"url":"https://go.dev/blog/feed.atom","limit":2}`.

To test this checkout with its local connector SDK, run the following commands from this directory. The example test needs a running `dexcli dev -open=false`.

```sh
cargo test --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' --locked --lib --tests
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 cargo test --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' --locked --example read_feed
dexcli visualize examples/read_feed.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/web-feed-rust
```

The conformance suite compares each request and typed result with the Go recordings. The integration test serves a 503 followed by an RSS document and verifies the returned entry through a real Dex Worker and Client.
