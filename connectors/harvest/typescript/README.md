# Harvest TypeScript connector

`@superdurable/connector-harvest` provides 20 operation-specific Dex Query Steps for Harvest records and pages. The package resolves the secret Harvest API key for each call and sends it only in the Authorization header. The nonsecret decimal `accountId` is sent in `Harvest-Account-Id`.

Create a Dex Web connection named `harvest`. At [Harvest ID > Developers > Personal Access Tokens](https://id.getharvest.com/developers), create a personal access token and copy its secret value into `api_key`. Copy the decimal account ID shown with that token into `accountId`. Leave `baseUrl`, `timeout`, and `maxResponseBytes` blank for their displayed defaults.

## Example

The [Harvest lookup example](examples/harvest-lookup/README.md) reads a project page, then a time entry page. Its Worker binds the static `harvest` connection. The integration check runs the same Flow through a real Dex Worker and Client with the manifest generated mock.

## Behavior

List Queries accept `cursor` and `perPage`; blank cursor selects the first page and zero `perPage` requests 100 records. `perPage` may be 1 through 2000. The result includes `nextCursor` when Harvest supplies a valid next page URL. A definitive provider rejection selects `providerRejected`, malformed or oversized JSON selects `invalidResponse`, and invalid local input or unavailable credentials selects `defect`. Rate limits, 408, 409, 5xx, and transport failures Retry under the default one hour Step budget. Provider response bodies and credentials are excluded from failures and Flow state.

The conformance suite replays Go recorded provider scenarios. Authorization and response behavior against a live Harvest account have not been verified.

In 0.2.0, record IDs, capacity and identifier filters use `SignedInteger`. Safe integers are numbers. Larger values preserve their exact decimal JSON token. Use `exactIntegerJSONCodec` for Steps or clients receiving these records. The account-records example demonstrates the codec.

## Account reads

The [account-records Worker](examples/account-records/README.md) can run each query independently. The `found` branch returns one record. The `listed` branch returns a page with a continuation cursor when another page is available. A missing record selected by ID takes `notFound`.

| Resource | Queries |
| --- | --- |
| Company | `getCompany` |
| Clients | `listClients`, `getClient` |
| Contacts | `listContacts`, `getContact` |
| Tasks | `listTasks`, `getTask` |
| Invoices | `listInvoices`, `getInvoice` |
| Expenses | `listExpenses`, `getExpense` |
| Estimates | `listEstimates`, `getEstimate` |
| Users | `listUsers`, `getUser`, `getCurrentUser` |
| Projects | `listProjects`, `getProject` |
| Time entries | `listTimeEntries`, `getTimeEntry` |

## Resource deletions

The deletion Steps take a positive signed 64-bit Harvest ID. A confirmed HTTP 404 selects `notFound` on the first attempt. On a later Dex attempt it completes on `deleted` with the requested ID. A 404 without a recognizable Harvest error envelope retries. The connector records the Call ID as the idempotency key and sends the DELETE without a provider key header.

`deleteClient`, `deleteProject`, `deleteTimeEntry`, `deleteTimeEntryExternalReference`, `deleteUser`, `deleteContact`, `deleteTask`, `deleteInvoice`, `deleteExpense`, `deleteEstimate`.

[Runnable deletion example](examples/account-deletions/README.md).

## Record updates

The ten update Steps send a PATCH containing only the supplied fields. They preserve explicit zero, false and empty values where Harvest accepts them. A successful Step returns the updated record. A missing company selects `providerRejected`. A confirmed missing resource on the other updates selects `notFound`.

[Run the account update Worker](examples/account-updates/README.md).

The `stopTimeEntry` Step accepts a positive time entry ID and returns the confirmed entry on `stopped`. After an unconfirmed request, the next attempt reads the timer first. A stopped timer completes immediately. A running timer receives another stop request. A missing timer selects `notFound`.

The package supports all 51 Harvest operations. The ten creation Steps return the new record on `created`. Harvest can accept a POST before its response is lost, so a retry can create a duplicate. The default cap is three possible sends. When a prior attempt saved a resource ID, the Step reads that ID to confirm the record. An unconfirmed creation at the cap selects `uncertain`. [Runnable creation example](examples/account-creations/README.md)
