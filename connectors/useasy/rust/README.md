# Useasy for Rust

The [agent directory Worker](examples/list_agents.rs) runs `RustUseasyListAgents` on the static `useasy` connection. Configure the application ID and signing key using the [connection guide](../README.md). The Flow accepts `page` and `pageSize`. Zero selects the first page and a size of twenty. Each result contains agent IDs, work numbers, enabled states and pagination totals.

With Dex running and the project connection configured, start the Worker from this directory.

```sh
cargo run --locked --example list_agents
```

Use the following commands to replay the Go fixtures, test the Flow across a real Worker and inspect its definition. Set `DEX_FLOW_SERVICE_ADDRESS` for a server outside the default address of `127.0.0.1:8801`.

```sh
cargo test --locked --all-targets
dexcli visualize examples/list_agents.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/useasy-rust-flow
```
