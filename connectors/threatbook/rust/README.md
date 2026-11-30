# ThreatBook for Rust

The [IP reputation Worker](examples/check_ip_reputation.rs) runs the `RustThreatBookCheckIPReputation` Flow. Configure the static `threatbook` connection with a Cloud API key using the [connection guide](../README.md). Supply one inbound IPv4 or IPv6 literal in `ipAddress`. The Flow returns the verdict, confidence, severity and up to twenty threat labels.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example check_ip_reputation
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/check_ip_reputation.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/threatbook-rust-flow
```
