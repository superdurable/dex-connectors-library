# Close connector for Python

Install with `pip install dex-connector-close==0.2.0`. The package requires
`dex-connectors-sdk==0.13.0` and `dex-python-sdk>=1.28.0`, and implements the
same 18 Queries and 28 Mutations as the Go module.

## Operations

| Operation | Factory | Happy branch | Optional branches |
| --- | --- | --- | --- |
| `listLeads` | `new_list_leads_step` | `listed` | `providerRejected`, `invalidResponse`, `defect` |
| `getLead` | `new_get_lead_step` | `found` | `notFound`, `providerRejected`, `invalidResponse`, `defect` |
| `listContacts` / `getContact` | `new_list_contacts_step` / `new_get_contact_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listOpportunities` / `getOpportunity` | `new_list_opportunities_step` / `new_get_opportunity_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listTasks` / `getTask` | `new_list_tasks_step` / `new_get_task_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listNotes` / `getNote` | `new_list_notes_step` / `new_get_note_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listCalls` / `getCall` | `new_list_calls_step` / `new_get_call_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listEmails` / `getEmail` | `new_list_emails_step` / `new_get_email_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listSMS` / `getSMS` | `new_list_sms_step` / `new_get_sms_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |
| `listMeetings` / `getMeeting` | `new_list_meetings_step` / `new_get_meeting_step` | `listed` / `found` | `providerRejected`, `invalidResponse`, `defect`, and `notFound` for lookup |

`listLeads` reads an offset page: `skip` is nonnegative and `limit` zero means
100, at most 100. `getLead` requires a Close lead ID that starts with `lead_`
and selects `notFound` for HTTP 404. 408, 409, 429, 5xx, and transport failures
retry; 401, 403, and other non-200 responses select `providerRejected`.

Related records are listed under a required `lead_id`. Each list accepts the same offset and limit as `listLeads`. The task list selects lead tasks. Details require the resource ID from a list result.

### Mutations

| Operation | Happy branch | Example |
| --- | --- | --- |
| Create a lead, contact, opportunity, task, note, email, or SMS | `created` | [Resource creation](examples/close_lookup/resource_creation.py) |
| Log an inbound or outbound call | `logged` | [Resource creation](examples/close_lookup/resource_creation.py) |
| Update any of the nine resource types, including email and SMS drafts | `updated` | [Resource update](examples/close_lookup/resource_update.py) |
| Delete any of the nine resource types | `deleted` | [Resource deletion](examples/close_lookup/resource_deletion.py) |
| Send an existing email or SMS draft | `sent` | [Draft send](examples/close_lookup/draft_send.py) |

Updates preserve omitted fields and send explicit zero, false, or empty values where the operation allows them. A confirmed initial 404 selects `notFound` for an update and `deleted` for a deletion. After an earlier attempt, a 404 leaves the write unconfirmed and the Step retries.

Creation, call logging, and draft sends use the configured send limit (three by default). A retry checks a saved created-record ID when available. A draft send also reads the activity by its original ID before resending. A confirmed `outbox` or `sent` status completes the Step. A missing draft after a possible send or an unconfirmed write at the limit selects `uncertain`. Rate limits and HTTP 503 retry without consuming a possible send. Creating an email or SMS with status `outbox` asks Close to send it immediately.

## Authorization

Create a Dex Web connection named `close` as described in the
[connector README](../README.md#connection). The API key travels only as the
HTTP Basic username and is resolved for every attempt.

## Example

[`examples/close_lookup`](examples/close_lookup/flow.py) lists a page of leads
and reads the first one. Run the Worker with
`uv run python -m examples.close_lookup.worker` after `dexcli dev` has loaded a
project containing the `close` connection.

The same Worker registers eight inspection Flows, one per related record type. Start a Flow such as `CloseContactInspectionPython` with a `leadId`, optional `skip`, and optional `limit`. It returns the first record on the selected page, or a null record for an empty page. The [contact inspection](examples/close_lookup/contact_inspection.py) shows both Step factories and their typed outputs.

The Worker also registers `CloseCreationPython`, `CloseUpdatePython`, `CloseDeletionPython`, and `CloseDraftSendPython`. Supply exactly one operation input in each Flow. The result contains the record returned by Close or the resource ID for a deletion. The examples wire only the happy branch.

Generate the Worker’s 13 FDG 2.0 graphs from the Python package directory. Dex Web uses them to show the static `close` connection and all 46 operations.

```sh
uv sync --locked
graphs=$(mktemp -d)
for source in examples/close_lookup/flow.py examples/close_lookup/*_inspection.py examples/close_lookup/resource_*.py examples/close_lookup/draft_send.py; do
  uv run dexcli visualize "$source" --language python --python "$PWD/.venv/bin/python" --schema-version 2.0 --lint app --open=false --json --out "$graphs/$(basename "$source" .py)"
done
dexcli dev -open=false -flow-rendering-dir "$graphs"
```

Open **Connectors → close**, save the connection, then run the Worker in another terminal with `DEX_CONNECTOR_CONFIG_FILE` set to the file shown by Dex Web.

## Tests

`closemock.Mock` scripts all Queries and Mutations and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.

With a headless Dex service running, run `DEX_FLOW_SERVICE_ADDRESS=localhost:8801 uv run pytest examples/close_lookup/integration_test.py` to exercise all eight list/detail pairs, a retried 503, and empty pages. The provider responses in this suite are simulated.

Run `DEX_FLOW_SERVICE_ADDRESS=localhost:8801 uv run pytest examples/close_lookup/mutation_integration_test.py` from a repository checkout to exercise all 28 Mutations on the same Dex service. The tests replay Go-recorded provider responses, including a draft found in the outbox after a failed response, repeated writes, and an exhausted creation send limit.

Task lists accept up to 1000 records per page. Opportunity lists accept up to 250. Omit the limit or use zero to request the default 100 records.
