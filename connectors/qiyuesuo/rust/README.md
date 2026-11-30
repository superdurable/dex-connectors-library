# Qiyuesuo for Rust

The [contract directory Worker](examples/list_contracts.rs) runs `RustQiyuesuoListContracts` on the static `qiyuesuo` connection. Configure the application token and signing key using the [connection guide](../README.md). The Flow accepts `offset` and `limit`. Zero selects the first contract and a limit of twenty. Results contain contract IDs and statuses, the total count and the next offset.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example list_contracts
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/list_contracts.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/qiyuesuo-rust-flow
```
