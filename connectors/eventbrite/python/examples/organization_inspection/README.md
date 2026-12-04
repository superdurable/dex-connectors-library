# Eventbrite Python organization inspection

This runnable Flow calls `listOrganizations` using the static `eventbrite` connection, stores the page in an Attribute, and completes with the typed result. Create an Eventbrite Private Token through Account Settings > Developer Links > API Keys, then configure the secret in Dex Web Connections. Leave the API root blank for the displayed default.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from `connectors/eventbrite/python`:

```bash
uv run python -m examples.organization_inspection.worker
```

Start Flow type `EventbriteOrganizationInspection` with a unique Flow ID and input `{"page":1}`. The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected.

The Worker also registers the Flows in [operations.py](operations.py). Start `EventbriteGetEventPython` in Dex Web with an event ID from your organization, or start `EventbriteListTicketClassesPython` with an event ID and a page. A sample input is `{"eventId":"67890","page":1}`. Write Flows use the same connection and require permission for the target event.
