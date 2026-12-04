# Freshdesk for Java

Use a Dex project connection named `freshdesk` with the helpdesk subdomain
and an agent API key. The [Freshdesk connector guide](../README.md) describes
where to find those values and how to configure the response size limit.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Read a ticket](examples/io/superdurable/dexconnectors/freshdesk/GetTicketFlow.java) | Ticket ID and optional conversation limit | Full ticket, requester, and first conversations in chronological order |
| [Search tickets](examples/io/superdurable/dexconnectors/freshdesk/SearchTicketsFlow.java) | Status, priority, tag, or update date, with optional requester email and page | Matching tickets, provider match count, and next page when available |
| [Create a ticket](examples/io/superdurable/dexconnectors/freshdesk/CreateTicketFlow.java) | Subject, plain-text description, requester, and optional fields | Created ticket |
| [Update a ticket](examples/io/superdurable/dexconnectors/freshdesk/UpdateTicketFlow.java) | Ticket ID and new assignments or tag changes | Updated ticket and whether changes were already applied |
| [Add a note or reply](examples/io/superdurable/dexconnectors/freshdesk/AddNoteFlow.java) | Ticket ID, plain-text body, and whether to send a public reply | Added conversation |
| [Receive ticket changes](examples/io/superdurable/dexconnectors/freshdesk/TicketChangedFlow.java) | Project binding `support-ticket-changed` with optional change kinds | An event for each observed ticket version |

An update reads the ticket first and writes only changed fields. Creation and
notes use a durable checkpoint to cap possible sends. A saved ID lets a later
attempt read back an accepted write. The `uncertain` branch indicates that
Freshdesk may have applied the write.

The trigger seeds a baseline without emitting existing tickets. The project
binding persists its cursor and delivery inbox across restarts. Leave
`changeKinds` empty to receive both creations and updates, or select one kind.
Filtered changes still advance the cursor. The connection's `pollInterval`
controls the polling interval, with a minimum of ten seconds.

Run the Worker from this directory with the project connection environment
configured. The checkout currently supplies the Java connector SDK.

```sh
./gradlew --include-build ../../../../sdkjava freshdeskWorker
```

With the `support-ticket-changed` binding configured, run the trigger Worker.

```sh
./gradlew --include-build ../../../../sdkjava freshdeskTicketChangedWorker
```

Point `DEX_FLOW_SERVICE_ADDRESS` at a development service to verify the runnable
Flows.

```sh
./gradlew --include-build ../../../../sdkjava test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/freshdesk/GetTicketFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/freshdesk-java-get-ticket
```

The Worker test uses a loopback Freshdesk fixture to verify retry and compare
complete results with Go recordings. It also verifies that accepted creates
and notes recover from a 503 during read-back without a second POST, and that
a ticket update already applied by an earlier attempt sends no second PUT.
The trigger test covers the provider clock baseline, Go cursor compatibility,
reseed, filtering and overlap deduplication with a real Dex Flow. The visualizer warns about external input
and SDK Step types and reports the completion Step as unreachable. The Worker
test exercises the completion branch. Live Freshdesk authorization, API calls,
and Dex Web connection setup remain unverified.
