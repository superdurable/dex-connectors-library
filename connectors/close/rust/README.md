# Close Rust connector

The client reads leads, contacts, opportunities, tasks and activities from Close. Configure the secret API key on the [named Close connection](../README.md#connection). Each Step resolves the current key at execution time.

| Resource | List example | Detail example | Maximum page size |
| --- | --- | --- | ---: |
| Lead | [`listLeads`](examples/list_leads.rs) | [`getLead`](examples/get_lead.rs) | 100 |
| Contact | [`listContacts`](examples/list_contacts.rs) | [`getContact`](examples/get_contact.rs) | 100 |
| Opportunity | [`listOpportunities`](examples/list_opportunities.rs) | [`getOpportunity`](examples/get_opportunity.rs) | 250 |
| Task | [`listTasks`](examples/list_tasks.rs) | [`getTask`](examples/get_task.rs) | 1000 |
| Note | [`listNotes`](examples/list_notes.rs) | [`getNote`](examples/get_note.rs) | 100 |
| Call | [`listCalls`](examples/list_calls.rs) | [`getCall`](examples/get_call.rs) | 100 |
| Email | [`listEmails`](examples/list_emails.rs) | [`getEmail`](examples/get_email.rs) | 100 |
| SMS | [`listSMS`](examples/list_sms.rs) | [`getSMS`](examples/get_sms.rs) | 100 |
| Meeting | [`listMeetings`](examples/list_meetings.rs) | [`getMeeting`](examples/get_meeting.rs) | 100 |

List leads with an empty object. For a related list, provide `leadId`. All lists accept a nonnegative `skip` and `limit`. A zero or omitted limit requests 100 records. The result preserves provider order and reports `hasMore`. Pass the ID of a returned record to its detail query. A missing detail selects the optional `notFound` branch.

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

The static graph reports an unresolved SDK Query Step and an unreachable completion Step. The integration tests run all 18 example Flows on Dex using a local Close HTTP fixture. They check each request, a retry after HTTP 503, and the typed result. Live authorization and CRM data have not been verified.
