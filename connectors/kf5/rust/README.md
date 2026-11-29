# KF5 connector for Rust

Find the [ticket Flow](examples/get_ticket.rs) and its operation-specific Step factory in this package. Supply a positive signed 64-bit `ticketID`. The result contains the ticket ID, status, priority, type, and create/update timestamps. A missing ticket selects `noData`. HTTP 408, 429 and 5xx responses retry under the Step policy. Responses default to 256 KiB and requests time out after 10 seconds.

Configure the `kf5` project connection using the [connector guide](../README.md). The Worker resolves the tenant label, agent email and API token on each attempt.

## Run the example

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the replay suite and the Worker integration test.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
```

With the project connection configured, run `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example get_ticket`. Generate the FDG 2.0 file from the same directory.

```sh
dexcli visualize examples/get_ticket.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/kf5-rust
```
