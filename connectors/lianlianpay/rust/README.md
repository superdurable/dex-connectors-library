# LianLianPay for Rust

The [payment status Worker](examples/query_payment_status.rs) runs `RustLianLianPayQueryPaymentStatus` on the static `lianlianpay` connection. Configure the merchant ID and RSA private key using the [connection guide](../README.md). Start the Flow with a `merchantOrderId`. It returns the matching order ID and its processing status. Building the Rust package requires OpenSSL development libraries.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example query_payment_status
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/query_payment_status.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/lianlianpay-rust-flow
```
