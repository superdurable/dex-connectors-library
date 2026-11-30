# Close connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/close/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/close`.

`github.com/superdurable/dex-connectors-library/connectors/close/go` exposes Dex Query and Mutation Steps against Close's public REST API. Its API key is resolved from the named connection for each call and is never placed in a URL, receipt, or Flow state.

## Connection

In Dex Web Connections, create a `close` connection named `close`. Open [Settings > Developer > API Keys](https://app.close.com/settings/api/), create the token, and paste it into the secret `api_key` field. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults.

The Python package is [`dex-connector-close`](python/README.md), imported as
`dex_connectors.close`. It implements all 18 Queries and 28 Mutations for leads, contacts, opportunities, tasks, notes, calls, emails, SMS, and meetings.

The TypeScript package is [`@superdurable/connector-close`](typescript/README.md)
and implements all 18 Queries and 28 Mutations, including call logging and opportunity writes with exact 64-bit amounts.

The [Java package](java/README.md) and [Rust crate](rust/README.md) implement all 18 list and detail queries, nine updates and nine deletions, with runnable Flows for each operation.

## Operations

| Operation | Official API reference |
| --- | --- |
| `listLeads` (Go, Python, TypeScript, Java, Rust) | [Close listLeads](https://developer.close.com/api/resources/leads/list) |
| `getLead` (Go, Python, TypeScript, Java, Rust) | [Close getLead](https://developer.close.com/api/resources/leads/get) |
| `createLead` (Go, Python, TypeScript, Java, Rust) | [Close create lead](https://developer.close.com/api/resources/leads/create) |
| `updateLead` (Go, Python, TypeScript, Java, Rust) | [Close update lead](https://developer.close.com/api/resources/leads/update) |
| `deleteLead` (Go, Python, TypeScript, Java, Rust) | [Close delete lead](https://developer.close.com/api/resources/leads/delete) |
| `listContacts` (Go, Python, TypeScript, Java, Rust) | [Close list contacts](https://developer.close.com/api/resources/contacts/list) |
| `getContact` (Go, Python, TypeScript, Java, Rust) | [Close get contact](https://developer.close.com/api/resources/contacts/get) |
| `createContact` (Go, Python, TypeScript, Java, Rust) | [Close create contact](https://developer.close.com/api/resources/contacts/create) |
| `updateContact` (Go, Python, TypeScript, Java, Rust) | [Close update contact](https://developer.close.com/api/resources/contacts/update) |
| `deleteContact` (Go, Python, TypeScript, Java, Rust) | [Close delete contact](https://developer.close.com/api/resources/contacts/delete) |
| `listOpportunities` (Go, Python, TypeScript, Java, Rust) | [Close list opportunities](https://developer.close.com/api/resources/opportunities/list) |
| `getOpportunity` (Go, Python, TypeScript, Java, Rust) | [Close get opportunity](https://developer.close.com/api/resources/opportunities/get) |
| `createOpportunity` (Go, Python, TypeScript, Java, Rust) | [Close create opportunity](https://developer.close.com/api/resources/opportunities/create) |
| `updateOpportunity` (Go, Python, TypeScript, Java, Rust) | [Close update opportunity](https://developer.close.com/api/resources/opportunities/update) |
| `deleteOpportunity` (Go, Python, TypeScript, Java, Rust) | [Close delete opportunity](https://developer.close.com/api/resources/opportunities/delete) |
| `listTasks` (Go, Python, TypeScript, Java, Rust) | [Close list tasks](https://developer.close.com/api/resources/tasks/list) |
| `getTask` (Go, Python, TypeScript, Java, Rust) | [Close get task](https://developer.close.com/api/resources/tasks/get) |
| `createTask` (Go, Python, TypeScript, Java, Rust) | [Close create task](https://developer.close.com/api/resources/tasks/create) |
| `updateTask` (Go, Python, TypeScript, Java, Rust) | [Close update task](https://developer.close.com/api/resources/tasks/update) |
| `deleteTask` (Go, Python, TypeScript, Java, Rust) | [Close delete task](https://developer.close.com/api/resources/tasks/delete) |
| `listNotes` (Go, Python, TypeScript, Java, Rust) | [Close list notes](https://developer.close.com/api/resources/activities/notes/list) |
| `getNote` (Go, Python, TypeScript, Java, Rust) | [Close get note](https://developer.close.com/api/resources/activities/notes/get) |
| `createNote` (Go, Python, TypeScript, Java, Rust) | [Close create note](https://developer.close.com/api/resources/activities/notes/create) |
| `updateNote` (Go, Python, TypeScript, Java, Rust) | [Close update note](https://developer.close.com/api/resources/activities/notes/update) |
| `deleteNote` (Go, Python, TypeScript, Java, Rust) | [Close delete note](https://developer.close.com/api/resources/activities/notes/delete) |
| `listCalls` (Go, Python, TypeScript, Java, Rust) | [Close list calls](https://developer.close.com/api/resources/activities/calls/list) |
| `getCall` (Go, Python, TypeScript, Java, Rust) | [Close get call](https://developer.close.com/api/resources/activities/calls/get) |
| `logCall` (Go, Python, TypeScript, Java, Rust) | [Close log external call](https://developer.close.com/api/resources/activities/calls/create) |
| `updateCall` (Go, Python, TypeScript, Java, Rust) | [Close update call](https://developer.close.com/api/resources/activities/calls/update) |
| `deleteCall` (Go, Python, TypeScript, Java, Rust) | [Close delete call](https://developer.close.com/api/resources/activities/calls/delete) |
| `listEmails` (Go, Python, TypeScript, Java, Rust) | [Close list emails](https://developer.close.com/api/resources/activities/emails/list) |
| `getEmail` (Go, Python, TypeScript, Java, Rust) | [Close get email](https://developer.close.com/api/resources/activities/emails/get) |
| `createEmail` (Go, Python, TypeScript, Java, Rust) | [Close create or send email](https://developer.close.com/api/resources/activities/emails/create) |
| `updateEmailDraft` (Go, Python, TypeScript, Java, Rust) | [Close update draft email](https://developer.close.com/api/resources/activities/emails/update) |
| `deleteEmail` (Go, Python, TypeScript, Java, Rust) | [Close delete email](https://developer.close.com/api/resources/activities/emails/delete) |
| `sendEmailDraft` (Go, Python, TypeScript, Java, Rust) | [Close update draft email to outbox](https://developer.close.com/api/resources/activities/emails/update) |
| `listSMS` (Go, Python, TypeScript, Java, Rust) | [Close list SMS](https://developer.close.com/api/resources/activities/sms/list) |
| `getSMS` (Go, Python, TypeScript, Java, Rust) | [Close get SMS](https://developer.close.com/api/resources/activities/sms/get) |
| `createSMS` (Go, Python, TypeScript, Java, Rust) | [Close create or send SMS](https://developer.close.com/api/resources/activities/sms/create) |
| `updateSMSDraft` (Go, Python, TypeScript, Java, Rust) | [Close update draft SMS](https://developer.close.com/api/resources/activities/sms/update) |
| `deleteSMS` (Go, Python, TypeScript, Java, Rust) | [Close delete SMS](https://developer.close.com/api/resources/activities/sms/delete) |
| `sendSMSDraft` (Go, Python, TypeScript, Java, Rust) | [Close update draft SMS to outbox](https://developer.close.com/api/resources/activities/sms/update) |
| `listMeetings` (Go, Python, TypeScript, Java, Rust) | [Close list meetings](https://developer.close.com/api/resources/activities/meetings/list) |
| `getMeeting` (Go, Python, TypeScript, Java, Rust) | [Close get meeting](https://developer.close.com/api/resources/activities/meetings/get) |
| `updateMeeting` (Go, Python, TypeScript, Java, Rust) | [Close update meeting](https://developer.close.com/api/resources/activities/meetings/update) |
| `deleteMeeting` (Go, Python, TypeScript, Java, Rust) | [Close delete meeting](https://developer.close.com/api/resources/activities/meetings/delete) |

Close's published meeting API documents list, get, update, and delete operations, with no create endpoint. Meeting creation remains with the provider's calendar sync or UI.

Each operation returns a bounded, typed response. A 404 on a single-resource read or update selects `notFound`; a definitive 404 on the first deletion attempt confirms absence. A 404 after an unconfirmed write retries. Definitive 4xx select `providerRejected`; 429 and 503 Retry. Absolute updates and deletes are repeat safe. Malformed or oversized read responses select `invalidResponse`. An unusable update response leaves the write unconfirmed and retries under the Step policy. An unusable create response retries while a possible send remains, then selects `uncertain`. Invalid local input or missing credentials selects `defect` before a request. Provider error bodies are not copied into failures.

Lead, contact, opportunity, task, note, external call, email, and SMS creation use the `limited` repeat tier and a default cap of three possible sends. A proven connection failure before dispatch preserves the remaining send allowance. Setting `createEmail.status` or `createSMS.status` to `outbox` sends the message through Close; `draft` saves it for review. `sendEmailDraft` and `sendSMSDraft` move an existing draft to outbox with the same bounded retry cap. After an uncertain attempt they read the known activity ID; `outbox` or `sent` confirms success. Draft content updates cannot change status or send. If a response contains a created ID, a later attempt reads that resource before resending. When the outcome stays unknown at the cap, the operation selects `uncertain`; an application must reconcile possible duplicates. Close does not document server-side deduplication for these POST requests. Other activity and webhook subscription operations remain outside this release.

## Mocks

The generated `closemock` package includes one default Meridian answer per operation and an invalid-key rejection for each. The defaults describe a consistent set of project, lead, sheet, or file records.

## Example

The runnable [example](go/examples/close-lookup/README.md) registers a Worker and two Flows using the static `close` connection. The lookup Flow reads leads, creates a sample contact on the selected lead, and lists its contacts, opportunities, tasks, notes, calls, emails, SMS, and meetings. The send Flow moves a chosen email and SMS draft to outbox. CI runs their mock-backed real-Dex integration tests; local unit tests verify deterministic mapping.

The [Java](java/README.md) and [Rust](rust/README.md) packages each include a runnable Flow for all 46 operations.

The [TypeScript Worker](typescript/examples/close-lookup/README.md) registers lookup, deletion, update, creation and draft-submission Flows. TypeScript supports all 46 operations. Its [package guide](typescript/README.md) lists the available record types and describes read-back for bounded writes.

## Live verification

The API endpoint, authentication, fields, and HTTP statuses above were checked against the linked official docs. Provider authorization, account permissions, and live responses have not been exercised.
