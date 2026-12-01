# Google Calendar Connector for Java

`io.superdurable:dex-connector-google-calendar:0.1.0` provides Dex Steps for five Google Calendar v3 operations. It supports interactive Google OAuth and Workspace domain-wide delegation with project-managed credential refresh. [Google Calendar authorization setup](../README.md#authorization)

| Step factory | Runnable Flow | Behavior |
| --- | --- | --- |
| `CalendarSteps.newListEventsStep` | [ListEventsFlow](examples/io/superdurable/dexconnectors/googlecalendar/ListEventsFlow.java) | Lists one page of events overlapping a bounded window. |
| `CalendarSteps.newGetEventStep` | [GetEventFlow](examples/io/superdurable/dexconnectors/googlecalendar/GetEventFlow.java) | Reads one Calendar event by ID. |
| `CalendarSteps.newQueryFreeBusyStep` | [QueryFreeBusyFlow](examples/io/superdurable/dexconnectors/googlecalendar/QueryFreeBusyFlow.java) | Checks busy intervals across up to 50 calendars. |
| `CalendarSteps.newCreateEventStep` | [CreateEventFlow](examples/io/superdurable/dexconnectors/googlecalendar/CreateEventFlow.java) | Creates a timed or all-day event under a stable ID. |
| `CalendarSteps.newUpdateEventStep` | [UpdateEventFlow](examples/io/superdurable/dexconnectors/googlecalendar/UpdateEventFlow.java) | Reads current values and patches selected fields using the event's ETag. |

Create the `google-calendar-scheduler` connection in the project's Dex Web **Connections** page. The example Worker loads the project's pinned configuration from its `DEX_PROJECT_*` environment and uses project storage for credentials. Set `DEX_FLOW_SERVICE_ADDRESS` when the Dex service differs from `127.0.0.1:8801`. Start it from this directory with `./gradlew calendarWorker`. [Java project configuration](../../../../sdkjava/README.md)

Use calendar IDs from the calendar picker, or `primary` for the authorized account. Writes require a writable calendar. A timed event needs RFC 3339 start and end timestamps with offsets and IANA time zones. An all-day event needs YYYY-MM-DD start and exclusive end dates. Omit an event ID during creation to derive it from the Dex Call ID. An explicit ID must use 5 to 1024 lowercase base32hex characters. An update uses a Google event ID and leaves omitted fields as they are. An empty description or guest list clears the field. Blank `sendUpdates` sends no guest notifications. [Calendar operations and inputs](../README.md)

Generate a Flow Definition Graph with `dexcli visualize examples/io/superdurable/dexconnectors/googlecalendar/ListEventsFlow.java --open=false --json --out -`. Substitute another Flow file to generate its graph.

## Verify locally

Use `./gradlew --include-build ../../../../sdkjava test` to replay the Go provider exchanges and authorization cases against the SDK in this checkout. With `dexcli dev -open=false` running, use `./gradlew --include-build ../../../../sdkjava dexDevTest` to run all five Flows on a real Dex Worker using a loopback Calendar API. Set `DEX_FLOW_SERVICE_ADDRESS` to the dev server address when needed. Live Google OAuth consent, Workspace token minting against Google, and Calendar API calls remain unverified.
