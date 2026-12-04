# Greenhouse connector for Rust

The [candidate lookup](examples/get_candidate.rs) and [paginated list](examples/list_candidates.rs) Workers bind the project's `greenhouse` connection using `Client::from_project`. Candidate IDs are signed 64-bit integers. A page contains only IDs, names and the opaque next cursor.

Configure client credentials using the [connector guide](../README.md). The project provider exchanges them for short-lived tokens and persists the expiry. If a rejected token expires, the connector can repeat one read with the replacement.

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. From this directory run the following command to replay provider scenarios and exercise both Workers.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --all-targets --locked
```

With a configured Dex project, replace `test --all-targets --locked` with `run --example get_candidate` or `run --example list_candidates` to serve the corresponding Flow. Generate and lint the FDG 2.0 definitions with:

```sh
dexcli visualize examples/get_candidate.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/greenhouse-rust-get --open=false
dexcli visualize examples/list_candidates.rs --language rust --schema-version 2.0 --lint app --json --out /tmp/greenhouse-rust-list --open=false
```
