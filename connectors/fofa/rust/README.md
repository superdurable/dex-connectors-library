# FOFA for Rust

Configure the connection named `fofa` with the [FOFA authorization guide](../README.md#connection).
For local development, set `DEX_CONNECTOR_CONFIG_FILE` to the connections file
shown in Dex Web. For a hosted project, use the Rust SDK's `DEX_PROJECT_*`
environment contract. Set `DEX_FLOW_SERVICE_ADDRESS` to the Dex gRPC address.

Start Dex with `dexcli dev -open=false`, run `cargo run --example search_domain_assets` from this directory,
and start `RustFofaDomainAssets` with `{"domain":"example.com"}`. The output contains
the first page of matching assets and the total count.

Generate the [example Flow](examples/search_domain_assets.rs) definition with
`dexcli visualize examples/search_domain_assets.rs --language rust --flow RustFofaDomainAssets --schema-version 2.0 --lint app --open=false --json --out /tmp/fofa-rust`.

Run `cargo test --locked --all-targets -- --include-ignored` with a local Dex server running. The conformance
test replays the Go recordings. The Worker test sends a synthetic 503 from a
loopback provider, then verifies Dex retries and returns the recorded output.
