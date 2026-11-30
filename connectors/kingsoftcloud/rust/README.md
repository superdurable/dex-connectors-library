# Kingsoft Cloud IAM for Rust

The [IAM user directory Worker](examples/list_users.rs) runs `RustKingsoftCloudListUsers` on the static `kingsoftcloud` connection. Configure the static `kingsoftcloud` connection with your access key ID and secret access key using the [connection guide](../README.md). Leave `marker` empty for the first page. Set `maxItems` to 1–100, or use zero for the default of 100. Each page returns user IDs and names. When `hasMore` is true, pass `nextMarker` as the next input marker.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example list_users
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/list_users.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/kingsoftcloud-rust-flow
```
