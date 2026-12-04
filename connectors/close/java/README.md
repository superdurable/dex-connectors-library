# Close Java connector

The client reads, creates, updates and deletes leads, contacts, opportunities, tasks and activities from Close. Configure the secret API key on the [named Close connection](../README.md#connection). Each Step resolves the current key at execution time.

| Resource | List example | Detail example | Update example | Delete example | Maximum page size |
| --- | --- | --- | --- | --- | ---: |
| Lead | [`listLeads`](examples/io/superdurable/dexconnectors/close/ListLeadsFlow.java) | [`getLead`](examples/io/superdurable/dexconnectors/close/GetLeadFlow.java) | [`updateLead`](examples/io/superdurable/dexconnectors/close/UpdateLeadFlow.java) | [`deleteLead`](examples/io/superdurable/dexconnectors/close/DeleteLeadFlow.java) | 100 |
| Contact | [`listContacts`](examples/io/superdurable/dexconnectors/close/ListContactsFlow.java) | [`getContact`](examples/io/superdurable/dexconnectors/close/GetContactFlow.java) | [`updateContact`](examples/io/superdurable/dexconnectors/close/UpdateContactFlow.java) | [`deleteContact`](examples/io/superdurable/dexconnectors/close/DeleteContactFlow.java) | 100 |
| Opportunity | [`listOpportunities`](examples/io/superdurable/dexconnectors/close/ListOpportunitiesFlow.java) | [`getOpportunity`](examples/io/superdurable/dexconnectors/close/GetOpportunityFlow.java) | [`updateOpportunity`](examples/io/superdurable/dexconnectors/close/UpdateOpportunityFlow.java) | [`deleteOpportunity`](examples/io/superdurable/dexconnectors/close/DeleteOpportunityFlow.java) | 250 |
| Task | [`listTasks`](examples/io/superdurable/dexconnectors/close/ListTasksFlow.java) | [`getTask`](examples/io/superdurable/dexconnectors/close/GetTaskFlow.java) | [`updateTask`](examples/io/superdurable/dexconnectors/close/UpdateTaskFlow.java) | [`deleteTask`](examples/io/superdurable/dexconnectors/close/DeleteTaskFlow.java) | 1000 |
| Note | [`listNotes`](examples/io/superdurable/dexconnectors/close/ListNotesFlow.java) | [`getNote`](examples/io/superdurable/dexconnectors/close/GetNoteFlow.java) | [`updateNote`](examples/io/superdurable/dexconnectors/close/UpdateNoteFlow.java) | [`deleteNote`](examples/io/superdurable/dexconnectors/close/DeleteNoteFlow.java) | 100 |
| Call | [`listCalls`](examples/io/superdurable/dexconnectors/close/ListCallsFlow.java) | [`getCall`](examples/io/superdurable/dexconnectors/close/GetCallFlow.java) | [`updateCall`](examples/io/superdurable/dexconnectors/close/UpdateCallFlow.java) | [`deleteCall`](examples/io/superdurable/dexconnectors/close/DeleteCallFlow.java) | 100 |
| Email | [`listEmails`](examples/io/superdurable/dexconnectors/close/ListEmailsFlow.java) | [`getEmail`](examples/io/superdurable/dexconnectors/close/GetEmailFlow.java) | [`updateEmailDraft`](examples/io/superdurable/dexconnectors/close/UpdateEmailDraftFlow.java) | [`deleteEmail`](examples/io/superdurable/dexconnectors/close/DeleteEmailFlow.java) | 100 |
| SMS | [`listSMS`](examples/io/superdurable/dexconnectors/close/ListSMSFlow.java) | [`getSMS`](examples/io/superdurable/dexconnectors/close/GetSMSFlow.java) | [`updateSMSDraft`](examples/io/superdurable/dexconnectors/close/UpdateSMSDraftFlow.java) | [`deleteSMS`](examples/io/superdurable/dexconnectors/close/DeleteSMSFlow.java) | 100 |
| Meeting | [`listMeetings`](examples/io/superdurable/dexconnectors/close/ListMeetingsFlow.java) | [`getMeeting`](examples/io/superdurable/dexconnectors/close/GetMeetingFlow.java) | [`updateMeeting`](examples/io/superdurable/dexconnectors/close/UpdateMeetingFlow.java) | [`deleteMeeting`](examples/io/superdurable/dexconnectors/close/DeleteMeetingFlow.java) | 100 |

| Resource | Creation or logging example | Draft submission example |
| --- | --- | --- |
| Lead | [`createLead`](examples/io/superdurable/dexconnectors/close/CreateLeadFlow.java) | — |
| Contact | [`createContact`](examples/io/superdurable/dexconnectors/close/CreateContactFlow.java) | — |
| Opportunity | [`createOpportunity`](examples/io/superdurable/dexconnectors/close/CreateOpportunityFlow.java) | — |
| Task | [`createTask`](examples/io/superdurable/dexconnectors/close/CreateTaskFlow.java) | — |
| Note | [`createNote`](examples/io/superdurable/dexconnectors/close/CreateNoteFlow.java) | — |
| Call | [`logCall`](examples/io/superdurable/dexconnectors/close/LogCallFlow.java) | — |
| Email | [`createEmail`](examples/io/superdurable/dexconnectors/close/CreateEmailFlow.java) | [`sendEmailDraft`](examples/io/superdurable/dexconnectors/close/SendEmailDraftFlow.java) |
| SMS | [`createSMS`](examples/io/superdurable/dexconnectors/close/CreateSMSFlow.java) | [`sendSMSDraft`](examples/io/superdurable/dexconnectors/close/SendSMSDraftFlow.java) |

Create operations return the confirmed record on `created`. Logging a call returns `logged`. The Step checkpoints a returned provider ID and reads it back on retry. A draft submission reads the activity after an unknown outcome and selects `sent` when Close reports `outbox` or `sent`. Close does not deduplicate these requests. The default budget permits three possible writes. If the budget is exhausted without confirmation, the `uncertain` branch lets the application reconcile the result.

List leads with an empty object. For a related list, provide `leadId`. All lists accept a nonnegative `skip` and `limit`. A zero or omitted limit requests 100 records. The result preserves provider order and reports `hasMore`. Pass the ID of a returned record to its detail query. A missing detail selects the optional `notFound` branch.

Supply the record ID and at least one replacement field. Omitted fields retain their values. An explicit zero sets an opportunity amount to zero, and an explicit false reopens a task or unpins a note. An empty string clears a task date, contact title or lead description. The email and SMS updates edit drafts. A confirmed update returns the provider record on `updated`. A definite 404 selects `notFound` on the first attempt. A later refusal after an unconfirmed write retries.

Deletion returns the requested ID on the `deleted` branch. A definite 404 confirms absence on the first attempt. If a previous write is unconfirmed, the Step retries until Close confirms deletion or the retry policy expires. Deleting a lead also removes its child records.

## Run a Flow

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. Set the [hosted project environment](../../../sdkjava/README.md). The Worker registers all 36 Flows. From this directory, run

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava closeWorker
```

For example, start `JavaCloseListContacts` in Dex Web with a unique Flow ID and a lead ID from your workspace. To render its FDG 2.0, run

```sh
dexcli visualize examples/io/superdurable/dexconnectors/close/ListContactsFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/close-java-contacts
```

The graph analyzer reports an unresolved SDK connector Step. It also reports an unreachable completion Step for some Flows. For mutations that import their input model, Dex Web can also report an unresolved form schema for the imported input model. Use the JSON input editor and the field names on the linked input class. The integration tests run all 46 example Flows on Dex using a local Close HTTP fixture. They check each request and typed result. The update and deletion Flows receive 503, 404, and 200 in sequence and finish on the third request. The creation examples retry a 500 response. Both send examples recover from a 500 by reading back the activity. Live authorization and CRM data have not been verified.
