# Weimob for Rust

The [store profile Worker](examples/get_store_basic.rs) runs `RustWeimobGetStoreBasic` on the static `weimob` connection. Configure the client ID, client secret and optional shop ID using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains the BOS ID, store name and any logo URL or description supplied by Weimob.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example get_store_basic
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/get_store_basic.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/weimob-rust-flow
```
