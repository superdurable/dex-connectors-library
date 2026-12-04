# Yunda for Rust

The [waybill balance Worker](examples/get_waybill_balance.rs) runs `RustYundaGetWaybillBalance` on the static `yunda` connection. Configure the Yunda application key, application secret, Baima partner ID and Baima secret using the [authorization guide](../README.md). Start the Flow with an empty object. Its result contains the remaining free and paid ordinary waybill counts.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example get_waybill_balance
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/get_waybill_balance.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/yunda-rust-flow
```
