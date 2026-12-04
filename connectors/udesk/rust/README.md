# Udesk connector for Rust

The [ticket status Flow](examples/list_ticket_statuses.rs) reads the statuses configured for one Udesk account. It signs each read using the administrator email and API token stored in the project connection named `udesk`. Configure the account origin and credentials using the [connection guide](../README.md).

Start a Dex dev server with `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS` to its service address, and load the connection configuration using the [Rust SDK project settings](../../../sdkrust/README.md). Run the Worker from this directory.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_ticket_statuses
```

Start `RustUdeskListTicketStatuses` with `{}` for all statuses, `{"enabledOnly":true}` for enabled statuses, or `{"enabledOnly":false}` for disabled statuses. The result preserves provider order, numeric status IDs, names, enabled flags, and colors. The integration test runs a Dex Worker against a local Udesk HTTP server and verifies a fresh signature on retry.

Generate the Flow Definition Graph from this directory.

```sh
dexcli visualize examples/list_ticket_statuses.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/udesk-rust
```

The source graph exposes `enabledOnly` as an optional Boolean in Dex Web. Dex CLI reports an unresolved SDK `QueryStep` and an unreachable completion Step. The Worker integration test exercises that transition. The [Go example](../go/examples/ticket-status-list/) renders the connector binding.
