# DataEyes Rust connector

Read a public HTTPS page as Markdown. The result contains its title and up to 100000 UTF-8 bytes of Markdown. Each read may consume reading quota. Use the search/reading Key for the fixed DataEyes Reader endpoint.

The [example Flow](examples/read_web_page.rs) uses the `dataeyes` connection, completes on `found` and leaves the other branches unwired. Follow the [connection guide](../README.md#configure-the-java-and-rust-examples-in-dex-web) to save the provider credentials. The Worker resolves them on each attempt. Supply the hosted project environment or set `DEX_CONNECTOR_CONFIG_FILE` to the local project file shown by Dex Web.

With Dex running and `DEX_FLOW_SERVICE_ADDRESS` set, start the Worker from this directory.

```sh
cargo run --example read_web_page
```

Start `RustDataEyesReadWebPage` with `{"url":"https://example.com"}`. Generate its FDG 2.0 graph and run the provider and Worker tests from this checkout.

```sh
dexcli visualize examples/read_web_page.rs --language rust --schema-version 2.0 --lint app --open=false --json --out /tmp/dataeyes-rust-flow
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

The tests check Go-recorded requests and outcomes. The Worker example completes against a local provider after a retry on a real Dex service. Live authorization and billing are unverified.
