# Close Rust connector

The client reads, creates, updates and deletes leads, contacts, opportunities, tasks and activities from Close. Configure the secret API key on the [named Close connection](../README.md#connection). Each Step resolves the current key at execution time.

| Resource | List example | Detail example | Update example | Delete example | Maximum page size |
| --- | --- | --- | --- | --- | ---: |
| Lead | [`listLeads`](examples/list_leads.rs) | [`getLead`](examples/get_lead.rs) | [`updateLead`](examples/update_lead.rs) | [`deleteLead`](examples/delete_lead.rs) | 100 |
| Contact | [`listContacts`](examples/list_contacts.rs) | [`getContact`](examples/get_contact.rs) | [`updateContact`](examples/update_contact.rs) | [`deleteContact`](examples/delete_contact.rs) | 100 |
| Opportunity | [`listOpportunities`](examples/list_opportunities.rs) | [`getOpportunity`](examples/get_opportunity.rs) | [`updateOpportunity`](examples/update_opportunity.rs) | [`deleteOpportunity`](examples/delete_opportunity.rs) | 250 |
| Task | [`listTasks`](examples/list_tasks.rs) | [`getTask`](examples/get_task.rs) | [`updateTask`](examples/update_task.rs) | [`deleteTask`](examples/delete_task.rs) | 1000 |
| Note | [`listNotes`](examples/list_notes.rs) | [`getNote`](examples/get_note.rs) | [`updateNote`](examples/update_note.rs) | [`deleteNote`](examples/delete_note.rs) | 100 |
| Call | [`listCalls`](examples/list_calls.rs) | [`getCall`](examples/get_call.rs) | [`updateCall`](examples/update_call.rs) | [`deleteCall`](examples/delete_call.rs) | 100 |
| Email | [`listEmails`](examples/list_emails.rs) | [`getEmail`](examples/get_email.rs) | [`updateEmailDraft`](examples/update_email_draft.rs) | [`deleteEmail`](examples/delete_email.rs) | 100 |
| SMS | [`listSMS`](examples/list_sms.rs) | [`getSMS`](examples/get_sms.rs) | [`updateSMSDraft`](examples/update_sms_draft.rs) | [`deleteSMS`](examples/delete_sms.rs) | 100 |
| Meeting | [`listMeetings`](examples/list_meetings.rs) | [`getMeeting`](examples/get_meeting.rs) | [`updateMeeting`](examples/update_meeting.rs) | [`deleteMeeting`](examples/delete_meeting.rs) | 100 |

| Resource | Creation or logging example | Draft submission example |
| --- | --- | --- |
| Lead | [`createLead`](examples/create_lead.rs) | — |
| Contact | [`createContact`](examples/create_contact.rs) | — |
| Opportunity | [`createOpportunity`](examples/create_opportunity.rs) | — |
| Task | [`createTask`](examples/create_task.rs) | — |
| Note | [`createNote`](examples/create_note.rs) | — |
| Call | [`logCall`](examples/log_call.rs) | — |
| Email | [`createEmail`](examples/create_email.rs) | [`sendEmailDraft`](examples/send_email_draft.rs) |
| SMS | [`createSMS`](examples/create_sms.rs) | [`sendSMSDraft`](examples/send_sms_draft.rs) |

Create operations return the confirmed record on `created`. Logging a call returns `logged`. The Step checkpoints a returned provider ID and reads it back on retry. A draft submission reads the activity after an unknown outcome and selects `sent` when Close reports `outbox` or `sent`. Close does not deduplicate these requests. The default budget permits three possible writes. If the budget is exhausted without confirmation, the `uncertain` branch lets the application reconcile the result.

List leads with an empty object. For a related list, provide `leadId`. All lists accept a nonnegative `skip` and `limit`. A zero or omitted limit requests 100 records. The result preserves provider order and reports `hasMore`. Pass the ID of a returned record to its detail query. A missing detail selects the optional `notFound` branch.

Supply the record ID and at least one replacement field. Omitted fields retain their values. An explicit zero sets an opportunity amount to zero, and an explicit false reopens a task or unpins a note. An empty string clears a task date, contact title or lead description. The email and SMS updates edit drafts. A confirmed update returns the provider record on `updated`. A definite 404 selects `notFound` on the first attempt. A later refusal after an unconfirmed write retries.

Deletion returns the requested ID on the `deleted` branch. A definite 404 confirms absence on the first attempt. If a previous write is unconfirmed, the Step retries until Close confirms deletion or the retry policy expires. Deleting a lead also removes its child records.

## Run a Flow

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to the service address. Set `DEX_CONNECTOR_CONFIG_FILE` to the project connection file saved by Dex Web. Each example binary registers its corresponding Flow. From this directory, run

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_contacts
```

For example, start `RustCloseListContacts` in Dex Web with a unique Flow ID and a lead ID from your workspace. To render its FDG 2.0, run

```sh
dexcli visualize examples/list_contacts.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/close-rust-contacts
```

The graph analyzer reports an unresolved SDK connector Step. It also reports an unreachable completion Step for some Flows. The integration tests run all 46 example Flows on Dex using a local Close HTTP fixture. They check each request and typed result. The update and deletion Flows receive 503, 404, and 200 in sequence and finish on the third request. The creation examples retry a 500 response. Both send examples recover from a 500 by reading back the activity. Live authorization and CRM data have not been verified.
