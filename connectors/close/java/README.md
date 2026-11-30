# Close Java connector

The client reads leads, contacts, opportunities, tasks and activities from Close. Configure the secret API key on the [named Close connection](../README.md#connection). Each Step resolves the current key at execution time.

| Resource | List example | Detail example | Maximum page size |
| --- | --- | --- | ---: |
| Lead | [`listLeads`](examples/io/superdurable/dexconnectors/close/ListLeadsFlow.java) | [`getLead`](examples/io/superdurable/dexconnectors/close/GetLeadFlow.java) | 100 |
| Contact | [`listContacts`](examples/io/superdurable/dexconnectors/close/ListContactsFlow.java) | [`getContact`](examples/io/superdurable/dexconnectors/close/GetContactFlow.java) | 100 |
| Opportunity | [`listOpportunities`](examples/io/superdurable/dexconnectors/close/ListOpportunitiesFlow.java) | [`getOpportunity`](examples/io/superdurable/dexconnectors/close/GetOpportunityFlow.java) | 250 |
| Task | [`listTasks`](examples/io/superdurable/dexconnectors/close/ListTasksFlow.java) | [`getTask`](examples/io/superdurable/dexconnectors/close/GetTaskFlow.java) | 1000 |
| Note | [`listNotes`](examples/io/superdurable/dexconnectors/close/ListNotesFlow.java) | [`getNote`](examples/io/superdurable/dexconnectors/close/GetNoteFlow.java) | 100 |
| Call | [`listCalls`](examples/io/superdurable/dexconnectors/close/ListCallsFlow.java) | [`getCall`](examples/io/superdurable/dexconnectors/close/GetCallFlow.java) | 100 |
| Email | [`listEmails`](examples/io/superdurable/dexconnectors/close/ListEmailsFlow.java) | [`getEmail`](examples/io/superdurable/dexconnectors/close/GetEmailFlow.java) | 100 |
| SMS | [`listSMS`](examples/io/superdurable/dexconnectors/close/ListSMSFlow.java) | [`getSMS`](examples/io/superdurable/dexconnectors/close/GetSMSFlow.java) | 100 |
| Meeting | [`listMeetings`](examples/io/superdurable/dexconnectors/close/ListMeetingsFlow.java) | [`getMeeting`](examples/io/superdurable/dexconnectors/close/GetMeetingFlow.java) | 100 |

List leads with an empty object. For a related list, provide `leadId`. All lists accept a nonnegative `skip` and `limit`. A zero or omitted limit requests 100 records. The result preserves provider order and reports `hasMore`. Pass the ID of a returned record to its detail query. A missing detail selects the optional `notFound` branch.

## Run a Flow

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. Set the [hosted project environment](../../../sdkjava/README.md). The Worker registers all 18 Flows. From this directory, run

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava closeWorker
```

For example, start `JavaCloseListContacts` in Dex Web with a unique Flow ID and a lead ID from your workspace. To render its FDG 2.0, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/close/ListContactsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/close-java-contacts
```

The static graph reports an unresolved SDK Query Step and an unreachable completion Step. The integration tests run all 18 example Flows on Dex using a local Close HTTP fixture. They check each request, a retry after HTTP 503, and the typed result. Live authorization and CRM data have not been verified.
