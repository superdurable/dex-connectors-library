# Freshdesk for Rust

Use a Dex project connection named `freshdesk` with the helpdesk subdomain
and an agent API key. Follow the [Freshdesk connector guide](../README.md) to
find the domain and API key and set the response size limit.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Read a ticket](examples/get_ticket.rs) | Ticket ID and optional conversation limit | Full ticket, requester, and the first conversations ordered oldest first |
| [Search tickets](examples/search_tickets.rs) | Status, priority, tag, or update date, with optional requester email and page | Matching tickets, provider match count, and next page when available |

With a configured project connection and Dex service, run the Worker from
this directory. The checkout currently supplies the Rust connector SDK.

```sh
cargo run --example get_ticket --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the development service to run all the tests.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
dexcli visualize examples/get_ticket.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/freshdesk-rust-get-ticket
```

Both Worker tests use a loopback HTTP fixture. They verify a 503 is retried
and that the returned results match the Go recordings. The static visualizer
warns about SDK Step type resolution. Live Freshdesk authorization, API calls,
and the Dex Web connection setup remain unverified.
