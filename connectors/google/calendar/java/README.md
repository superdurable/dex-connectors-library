# Google Calendar Connector for Java

`io.superdurable:dex-connector-google-calendar:0.1.0` provides Dex Steps for five Google Calendar v3 operations and the `eventChanged` polling Trigger. It supports interactive Google OAuth and Workspace domain-wide delegation with project-managed credential refresh. [Google Calendar authorization setup](../README.md#authorization)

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

## Watch calendar changes

[EventChangedFlow](examples/io/superdurable/dexconnectors/googlecalendar/EventChangedFlow.java) starts one Flow per created, updated, or cancelled event. It uses the `calendar-event-changes` binding on the `google-calendar-watcher` connection. Generate the Flow graph and add the binding to it using the Google Calendar release that supplies the Studio picker.

```sh
mkdir -p build/flows
dexcli visualize examples/io/superdurable/dexconnectors/googlecalendar/EventChangedFlow.java --open=false --json --out - > build/event-changed-base.json
./gradlew eventChangedWorker --args='--add-trigger-binding build/event-changed-base.json v0.25.1 build/flows/event-changed.json'
```

Load `build/flows` into Dex Web and open **Watched calendar** for the named Trigger binding under **Connections**. Select a readable calendar. The picker saves its ID and display name. Leave the picker blank to watch the authorized account's primary calendar. The optional connection poll interval must be at least five seconds. Start the example Worker with `./gradlew eventChangedWorker` and restart it after changing the selected calendar.

The first full sync records the baseline without starting Flows. Later polls store changes in the project inbox before advancing the cursor. On restart the Worker replays pending deliveries and resumes the saved cursor. The event IDs and cursor format match Go. An expired sync token or a new calendar selection records a new baseline. [Trigger and rate-limit behavior](../README.md#eventchanged-trigger)

## Verify locally

Use `./gradlew --include-build ../../../../sdkjava test` to replay the Go provider exchanges and authorization cases against the SDK in this checkout. With `dexcli dev -open=false` running, use `./gradlew --include-build ../../../../sdkjava dexDevTest` to run all five operations and the Trigger on real Dex Workers using a loopback Calendar API. Set `DEX_FLOW_SERVICE_ADDRESS` to the dev server address when needed. Live Google OAuth consent, Workspace token minting against Google, and Calendar API calls remain unverified.
