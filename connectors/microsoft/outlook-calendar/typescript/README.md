# Microsoft Outlook Calendar connector for TypeScript

This package implements all eleven [Outlook Calendar operations](../README.md) for Dex. It pins `@superdurable/connectors-sdk` to `0.12.0` and uses the manifest-generated grant for delegated Microsoft OAuth or app-only token renewal. Configure the connection through Dex Web Connections, following the [authorization guide](../README.md#authorization). Never put tokens in Flow inputs.

In 0.3.0, custom connection bindings must supply the six added calendar management and event deletion operations. The standard connection factories supply them automatically.

The [runnable read-event Flow](examples/read-event) binds the static connection name `outlook-calendar-scheduler`. It exports a Worker entrypoint, a real Dex integration test with controlled Graph responses, and FDG 2.0 annotations. Run `npm ci`, `npm run check`, and `npm run test:integration` with `dexcli dev` on ports 40722 and 40723. Live Microsoft authorization has not been verified.

`updateEvent` leaves attendees unchanged when `attendees` is `null`; an empty array removes them. Empty optional fields are omitted from returned events, and all-day boundaries at an ambiguous local midnight are rejected before a provider call.


The same Worker registers the six Flows in [operations.ts](examples/read-event/operations.ts). Start `OutlookCalendarListCalendarsTypeScript` with input `{"pageSize":20}` to inspect one page of the connected mailbox. The local integration tests use Go-recorded responses and verify that a calendar POST receiving HTTP 503 retries with the same name. Graph may notify existing attendees when an event is deleted.
