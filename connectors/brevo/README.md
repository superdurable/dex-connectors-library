# Brevo connector

Install the Go module with `go get github.com/superdurable/dex-connectors-library/connectors/brevo/go@v0.3.0`.

Moved from `github.com/superdurable/dex-connectors-library/connectors/brevo`.

Go, Python, and TypeScript expose all 16 Brevo operations for contacts, attributes, senders, and transactional email. Each package uses Brevo's public v3 REST API and a secret API key.

| Operation | Method | Result |
| --- | --- | --- |
| `createContact` | `POST /v3/contacts` with `updateEnabled: false` | `created` with the new contact ID |
| `createOrUpdateContact` | `POST /v3/contacts` with `updateEnabled: true` | `saved` after HTTP 201 or 204 |
| `getContact` | `GET /v3/contacts/{email}` | `found` after HTTP 200; `notFound` after HTTP 404 |
| `listContacts` | `GET /v3/contacts` | `listed` with a bounded page of IDs and emails |
| `updateContact` | `PUT /v3/contacts/{email}` | `updated` after HTTP 204 |
| `deleteContact` | `DELETE /v3/contacts/{email}` | `deleted` after HTTP 204 |
| `listAttributes` | `GET /v3/contacts/attributes` | `listed` with attribute names, categories, and types |
| `createAttribute` | `POST /v3/contacts/attributes/{category}/{name}` | `created` after HTTP 201 |
| `updateAttribute` | `PUT /v3/contacts/attributes/{category}/{name}` | `updated` after HTTP 204 |
| `deleteAttribute` | `DELETE /v3/contacts/attributes/{category}/{name}` | `deleted` after HTTP 204 |
| `listSenders` | `GET /v3/senders` | `listed` with sender IDs, addresses, names, and active status |
| `createSender` | `POST /v3/senders` | `created` with the new sender ID |
| `updateSender` | `PUT /v3/senders/{senderId}` | `updated` after HTTP 204 |
| `deleteSender` | `DELETE /v3/senders/{senderId}` | `deleted` after HTTP 204 |
| `sendEmail` | `POST /v3/smtp/email` | `sent` with Brevo's message ID |
| `sendTemplateEmail` | `POST /v3/smtp/email` | `sent` with Brevo's message ID |

`createOrUpdateContact` identifies a contact by email and sets the provided attributes to absolute values. Brevo's `updateEnabled` makes a retry update that same contact. A 201 response includes a new contact ID; a 204 update does not. It does not expose provider attributes in the result. `getContact` returns only the contact ID and email.

`createContact` uses `updateEnabled: false` so an existing email is rejected instead of changed. It caps possible sends at three and returns `uncertain` when creation remains unconfirmed. Email alone cannot prove which request created a contact.

The new `updateContact` sets absolute uppercase named attributes. `deleteContact` removes a contact by email. These writes are repeat-safe; a retry of an update sets the same values and a retry of a deletion targets the same address. `listContacts` accepts a `limit` from 1 to 1000 and a zero-based `offset`; a zero limit uses 50. Email can be empty for phone-only contacts. The discovery Queries expose no contact attributes, sender IPs, or credentials.

`createSender` uses a bounded three-send policy because Brevo does not offer an idempotency key for this endpoint. It returns `uncertain` at the cap when the result remains unconfirmed; email and name alone cannot identify this request's sender. Brevo may send a verification email to the new sender address. `updateSender` sets an absolute display name, and `deleteSender` removes the numeric sender ID. Those two writes are repeat-safe. The sender operations do not manage dedicated IP associations.

`createAttribute` accepts normal, transactional, category, calculated, and global categories. Normal and transactional attributes need a `type`; category attributes need `type: category` and an enumeration; calculated and global attributes need a formula in `value`. Normal `multiple-choice` attributes need `options`. Creation has the same three-send uncertainty cap as sender creation; an existing attribute name cannot confirm which request created it. `updateAttribute` replaces a normal multiple-choice option set, category enumeration, or calculated/global formula. `deleteAttribute` removes an attribute in any supported category. Attribute names are uppercase letters, digits, and underscores.

`sendEmail` sends one recipient an inline plain text or HTML transactional message with a verified sender and subject. `sendTemplateEmail` selects an active numeric template ID and optional parameter values. Both return only Brevo's message ID; input content and parameters do not appear in results or failures. Brevo does not provide a deduplication key for this send path, so both operations cap possible sends at three and return `uncertain` if the outcome remains unknown. A 429 or 503 explicitly allows a retry without consuming that cap.

The Python package is [`dex-connector-brevo`](python/README.md), imported as
`dex_connectors.brevo`.

The TypeScript package is [`@superdurable/connector-brevo`](typescript/README.md).
The Python and TypeScript workers run contact sync and register a runnable Flow for each added operation through the static `brevo` connection in Python and `brevo-contacts` in TypeScript. See the [Python example](python/examples/contact_sync/README.md) and [TypeScript example](typescript/examples/contact-sync/README.md).

## Authorization

Sign in at [Brevo API keys](https://app.brevo.com/settings/keys/api), open **Settings > SMTP & API > API keys**, choose **Generate a new API key**, name it, and copy its secret string once. Enter the key into Dex Web Connections' secret `api_key` field. Blank means the connection cannot make requests. The key travels only in the `api-key` header. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank to use the displayed defaults. Override the URL only for a compatible gateway, the timeout for network latency, or the byte limit for a larger response.

## Failure behavior

| Condition | Route |
| --- | --- |
| Valid create or update, or valid contact lookup | `saved` or `found` |
| Missing contact | `notFound` |
| Definite provider rejection, including invalid credentials; for `createOrUpdateContact` only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 | `providerRejected` |
| Malformed or oversized `getContact` response | `invalidResponse` |
| Invalid local input or credentials, malformed stored credentials, or a connection that needs reauthorization, is missing or no longer selected, or that the credential broker refused | `defect` |
| Transport failure, 408, 409, 429, 5xx, any other `createOrUpdateContact` status or a malformed or oversized confirmation, or any other credential lookup failure, such as an unavailable broker | Retry with Dex's default one-hour budget |

Only the happy branches are wired in the [contact sync example](go/examples/contact-sync), which can choose strict contact creation, lists attribute definitions, and optionally updates a sender and a normal multiple-choice attribute or sends an inline or template email. Selecting an optional branch fails its Flow. `createOrUpdateContact` and absolute updates or deletions are safe to repeat; limited writes expose `uncertain` after unconfirmed sends reach the cap.

## Mocks

The generated `brevomock` package has realistic defaults for both operations: `savedDefaultContact` creates contact ID 21 for `member@meridian.example`, and `foundDefaultContact` retrieves the same contact. The example's mock-backed real-Dex test checks one upsert call with that email.

## Sources and verification

- [Brevo create contact](https://developers.brevo.com/reference/create-contact) documents `POST /v3/contacts`, `api-key`, `updateEnabled`, and HTTP 201.
- [Brevo contact sync guide](https://developers.brevo.com/docs/synchronise-contact-lists) documents HTTP 204 for an update.
- [Brevo get contact](https://developers.brevo.com/reference/get-contact-info) documents the email path, HTTP 200, and 404.
- [Brevo list contacts](https://developers.brevo.com/reference/get-contacts), [update contact](https://developers.brevo.com/reference/update-contact), and [delete contact](https://developers.brevo.com/reference/delete-contact) document pagination and contact writes.
- [Brevo list attributes](https://developers.brevo.com/reference/get-attributes) and [list senders](https://developers.brevo.com/reference/get-senders) document discovery responses.
- [Brevo create attribute](https://developers.brevo.com/reference/create-attribute), [update attribute](https://developers.brevo.com/reference/update-attribute), and [delete attribute](https://developers.brevo.com/reference/delete-attribute) document category-specific fields and response codes.
- [Brevo create sender](https://developers.brevo.com/reference/create-sender), [update sender](https://developers.brevo.com/reference/update-sender), and [delete sender](https://developers.brevo.com/reference/delete-sender) document sender management and response codes.
- [Brevo transactional email](https://developers.brevo.com/reference/send-transac-email) documents sender, recipient, inline content, template ID, and message ID fields.
- [Brevo API key authentication](https://developers.brevo.com/docs/api-key-authentication) documents key setup and the header.

The Python and TypeScript suites replay Go-recorded provider behavior. Local integration tests exercise the examples through a real Dex server with a fixture provider. Live Brevo authorization and provider behavior remain unverified.
