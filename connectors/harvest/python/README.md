# Harvest connector for Python

The Python package provides all 20 Harvest read operations. Version 0.2.0 adds the single-record queries and the client, contact, task, user, invoice, estimate and expense pages. The original project and time-entry Step factories and positional custom-connection arguments remain available.

## Authorization

Create a Dex Web connection named `harvest` as described in the
[connector README](../README.md#connection). The required decimal `accountId`
is sent in `Harvest-Account-Id`, and the personal access token travels only in
the `Authorization: Bearer` header, resolved for every attempt.

## Example

[`examples/harvest_lookup`](examples/harvest_lookup/flow.py) reads a page of
projects and then recent time entries. Run the Worker with
`uv run python -m examples.harvest_lookup.worker` after `dexcli dev` has loaded
a project containing the `harvest` connection.

## Tests

`harvestmock.Mock` scripts all 20 Queries and defaults to the manifest answers.
Run `uv run pytest tests` for provider parity and manifest contract checks.

## Account reads

The [account-records Worker](examples/account_records/README.md) can run each query independently. The `found` branch returns one record. The `listed` branch returns a page with a continuation cursor when another page is available. A missing record selected by ID takes `notFound`.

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

[Runnable deletion example](examples/account_deletions/README.md).

## Record updates

The ten update Steps send a PATCH containing only the supplied fields. They preserve explicit zero, false and empty values where Harvest accepts them. A successful Step returns the updated record. A missing company selects `providerRejected`. A confirmed missing resource on the other updates selects `notFound`.

[Run the account update Worker](examples/account_updates/README.md).

The `stopTimeEntry` Step accepts a positive time entry ID and returns the confirmed entry on `stopped`. After an unconfirmed request, the next attempt reads the timer first. A stopped timer completes immediately. A running timer receives another stop request. A missing timer selects `notFound`.

The package supports all 51 Harvest operations. The ten creation Steps return the new record on `created`. Harvest can accept a POST before its response is lost, so a retry can create a duplicate. The default cap is three possible sends. When a prior attempt saved a resource ID, the Step reads that ID to confirm the record. An unconfirmed creation at the cap selects `uncertain`. [Runnable creation example](examples/account_creations/README.md)
