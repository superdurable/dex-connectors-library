# Freshdesk for Java

Use a Dex project connection named `freshdesk` with the helpdesk subdomain
and an agent API key. The [Freshdesk connector guide](../README.md) describes
where to find those values and how to configure the response size limit.

| Runnable Flow | Input | Result |
| --- | --- | --- |
| [Read a ticket](examples/io/superdurable/dexconnectors/freshdesk/GetTicketFlow.java) | Ticket ID and optional conversation limit | Full ticket, requester, and first conversations in chronological order |
| [Search tickets](examples/io/superdurable/dexconnectors/freshdesk/SearchTicketsFlow.java) | Status, priority, tag, or update date, with optional requester email and page | Matching tickets, provider match count, and next page when available |

Run the Worker from this directory with the project connection environment
configured. The checkout currently supplies the Java connector SDK.

```sh
./gradlew --include-build ../../../../sdkjava freshdeskWorker
```

Point `DEX_FLOW_SERVICE_ADDRESS` at a development service to verify the runnable
Flows.

```sh
./gradlew --include-build ../../../../sdkjava test dexDevTest
dexcli visualize examples/io/superdurable/dexconnectors/freshdesk/GetTicketFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/freshdesk-java-get-ticket
```

The Worker test uses a loopback Freshdesk fixture to verify retry and compare
complete results with Go recordings. The visualizer warns about external input
and SDK Step types and reports the completion Step as unreachable. The Worker
test exercises the completion branch. Live Freshdesk authorization, API calls,
and Dex Web connection setup remain unverified.
