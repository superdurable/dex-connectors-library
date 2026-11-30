# Lingxing ERP for Dex Rust

The [store listing Worker](examples/list_stores.rs) registers `RustLingxingListStores` on the static `lingxing` connection. Configure the AppID, AppSecret and outbound IP allowlist using the [connection guide](../README.md). Start the Flow with an empty JSON object. Each result contains up to 200 stores in provider order, with the store ID, name, region, country and synchronization status. A true `truncated` flag means additional stores were omitted. The client obtains an access token on demand and reuses it until 30 seconds before expiry or a credential change.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example list_stores
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/list_stores.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/lingxing-rust-flow
```
