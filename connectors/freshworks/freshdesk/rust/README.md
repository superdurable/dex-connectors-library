# Freshdesk for Rust

Use a Dex project connection named `freshdesk` with the helpdesk subdomain
and an agent API key. Follow the [Freshdesk connector guide](../README.md) to
find the domain and API key and set the response size limit.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Read a ticket](examples/get_ticket.rs) | Ticket ID and optional conversation limit | Full ticket, requester, and the first conversations ordered oldest first |
| [Search tickets](examples/search_tickets.rs) | Status, priority, tag, or update date, with optional requester email and page | Matching tickets, provider match count, and next page when available |
| [Create a ticket](examples/create_ticket.rs) | Subject, plain-text description, requester, and optional fields | Created ticket |
| [Update a ticket](examples/update_ticket.rs) | Ticket ID and new assignments or tag changes | Updated ticket and whether changes were already applied |
| [Add a note or reply](examples/add_note.rs) | Ticket ID, plain-text body, and whether to send a public reply | Added conversation |
| [Receive ticket changes](examples/ticket_changed.rs) | Project binding `support-ticket-changed` with optional change kinds | One event for each new ticket version |

An update reads the ticket first and writes only changed fields. Creation and
notes use a durable checkpoint to cap possible sends. If Freshdesk returns an
ID but the response cannot be decoded, the Step reads back that record.
The `uncertain` branch indicates that Freshdesk may have applied the write.

The polling trigger's first run records a baseline without delivering existing
tickets. The project binding persists its cursor and delivery inbox across
restarts. Leave `changeKinds` empty to receive both creations and updates, or
choose either kind. Skipped changes still advance the cursor. The connection's
`pollInterval` controls polling frequency, with a minimum of ten seconds.

With a configured project connection and Dex service, run the Worker from
this directory. The checkout currently supplies the Rust connector SDK.

```sh
cargo run --example get_ticket --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
```

Set `DEX_FLOW_SERVICE_ADDRESS` to the development service to run all the tests.

```sh
cargo test --locked --all-targets --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"'
cargo test --locked --lib --config 'patch.crates-io.dex-connectors-sdk.path="../../../../sdkrust"' -- --ignored
dexcli visualize examples/get_ticket.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/freshdesk-rust-get-ticket
```

The Worker tests use a loopback HTTP fixture and compare results with Go
recordings. They cover 503 retry, recovery from a failed create read-back
without a second POST, and an update that sees an earlier PUT already applied.
The trigger test exercises persisted cursor recovery, reseeding, filtering,
and overlap deduplication with a real Dex Flow and simulated Freshdesk replies. The static visualizer
warns about SDK Step type resolution. Live Freshdesk authorization, API calls,
and the Dex Web connection setup remain unverified.
