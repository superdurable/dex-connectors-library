# SendGrid connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/sendgrid/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/sendgrid`.

Go, Python, and TypeScript support all 13 connector operations for statistics, templates, marketing contacts and lists, and transactional mail. The manifest is the source of generated Config, Credentials, Connection, operation factories, and mocks. See the runnable [statistics demo](go/examples/demo/README.md) and [template-list example](go/examples/template-list/README.md) for Worker and strict FDG 2.0 generation commands.

## Operations and provider references

| Operation | Dex kind | Official API reference |
| --- | --- | --- |
| `getStats` | Query | https://www.twilio.com/docs/sendgrid/api-reference/stats/retrieve-global-email-statistics |
| `listTemplates` | Query | https://www.twilio.com/docs/sendgrid/api-reference/transactional-templates/retrieve-paged-transactional-templates |
| `getContact` | Query | https://www.twilio.com/docs/sendgrid/api-reference/contacts/get-a-contact-by-id |
| `searchContacts` | Query | https://www.twilio.com/docs/sendgrid/api-reference/contacts/search-contacts |
| `listContacts` | Query | https://www.twilio.com/docs/sendgrid/api-reference/contacts/get-sample-contacts |
| `upsertContact` | Mutation, safe | https://www.twilio.com/docs/sendgrid/api-reference/contacts/add-or-update-a-contact |
| `deleteContact` | Mutation, safe | https://www.twilio.com/docs/sendgrid/api-reference/contacts/delete-contacts |
| `getList` | Query | https://www.twilio.com/docs/sendgrid/api-reference/lists/get-a-list-by-id |
| `listLists` | Query | https://www.twilio.com/docs/sendgrid/api-reference/lists/get-all-lists |
| `updateList` | Mutation, safe | https://www.twilio.com/docs/sendgrid/api-reference/lists/update-list |
| `deleteList` | Mutation, safe | https://www.twilio.com/docs/sendgrid/api-reference/lists/delete-a-list |
| `createList` | Mutation, limited | https://www.twilio.com/docs/sendgrid/api-reference/lists/create-list |
| `sendMail` | Mutation, limited | https://www.twilio.com/docs/sendgrid/api-reference/mail-send/mail-send |

The examples use `sendgrid.NewGetStatsStep` and `sendgrid.NewListTemplatesStep` with the static `sendgrid` connection. These two operations use Query Steps with the default one-hour retry policy. `listTemplates` always sends `page_size`: zero in `PageSize` selects 100, and explicit values must be 1–200. Pass `NextPageToken` from one result as the next call's `PageToken`; blank starts at page one. SendGrid's exact `_metadata.count` meaning remains unverified.

`listContacts` reads SendGrid's recent contact sample without an SGQL filter. The endpoint returns at most 50 contacts and no longer supports pagination; `Limit` optionally truncates that sample. `searchContacts` remains the SGQL path and is likewise capped at 50 by SendGrid.

The Python package is [`dex-connector-sendgrid`](python/README.md), imported as
`dex_connectors.sendgrid`.

The TypeScript package is [`@superdurable/connector-sendgrid`](typescript/README.md). Its [statistics Flow](typescript/examples/stats/README.md) runs with a real Dex Worker and Client.

## Authorization and configuration

At [SendGrid > Settings > API Keys > Create API Key](https://app.sendgrid.com/settings/api_keys), create or select an API key for these operations, copy its provider-issued value, and store it in the secret `api_key` field in Dex Web Connections. A blank key is invalid. The manifest supplies the public base URL, HTTP timeout, and response-size limit; leave their fields blank unless a compatible gateway, slow request, or known larger response requires an override. For an EU regional subuser, set `baseUrl` to `https://api.eu.sendgrid.com`.

## Failure behavior

| Condition | Outcome |
| --- | --- |
| Expected success status with valid bounded output | Happy-path branch |
| 400, 401, 403, or another definite provider rejection | Optional `providerRejected` branch |
| 429, 408, transport error, or 5xx | Retry with the same input until the retry budget ends |
| Malformed or oversized read response | Optional `invalidResponse` branch |
| Invalid local input or credentials | Optional `defect` branch |

Provider error bodies and secrets are never copied into failures, receipts, or output. Optional branches are unwired in the demo and fail the Flow when selected.

## Mocks

The generated `sendgridmock` package uses one consistent default answer per operation:

- `getStats` default `foundDefault`: `{"days":[{"date":"2026-10-27","requests":8,"delivered":7}]}`
- `listTemplates` default `listedDefault`: `{"templates":[{"id":"d-meridian","name":"Meridian receipt","generation":"dynamic"}],"count":1}`

Python and TypeScript replay Go-recorded scenarios for all 13 operations. Their resource Flow integration tests use synthetic credentials on a local Dex server, including transient failures during list creation and mail submission. [Python Flows](python/examples/demo/README.md) · [TypeScript Flows](typescript/examples/stats/README.md)

## Unverified live behavior

A real account key, regional base URL choice, contact write and mail send permissions, and Dex Web connection form have not been verified. The queued contact operations return a job ID; acceptance does not prove that asynchronous processing completed. `sendMail` accepts plain text or HTML and excludes binary attachments. Set `From` to an address verified under SendGrid > Settings > Sender Authentication, and use provider-issued email addresses in `To`, `CC`, and `BCC`. A blank `Text` is allowed when `HTML` is set, and vice versa. Unknown send outcomes may cause up to three possible sends before `uncertain`.
