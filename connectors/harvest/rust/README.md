# Harvest connector for Rust

Use this crate to read Harvest company settings, users, clients, contacts, projects, time entries, tasks, invoices, expenses and estimates. Queries by ID take a signed 64-bit integer. The `found` branch returns a record. A list returns `listed` with a page and the next cursor, when available. HTTP 408, 409, 429, 5xx responses and transport interruptions retry under the Step policy.

Configure the `harvest` project connection with the account ID and secret token from the [Harvest connection guide](../README.md#connection). Each Worker reads ordinary configuration at startup and resolves the credential for each attempt. The default page size is 100, with a maximum of 2000.

## Run a Worker

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, run the example for the operation you want. Each example registers one typed Flow and returns the query result.

```sh
cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' run --example list_invoices
dexcli visualize examples/list_invoices.rs --language rust --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-list-invoices
```

| Resource | Runnable examples |
| --- | --- |
| Company | [getCompany](examples/get_company.rs) |
| Clients | [listClients](examples/list_clients.rs), [getClient](examples/get_client.rs) |
| Contacts | [listContacts](examples/list_contacts.rs), [getContact](examples/get_contact.rs) |
| Tasks | [listTasks](examples/list_tasks.rs), [getTask](examples/get_task.rs) |
| Invoices | [listInvoices](examples/list_invoices.rs), [getInvoice](examples/get_invoice.rs) |
| Expenses | [listExpenses](examples/list_expenses.rs), [getExpense](examples/get_expense.rs) |
| Estimates | [listEstimates](examples/list_estimates.rs), [getEstimate](examples/get_estimate.rs) |
| Users | [listUsers](examples/list_users.rs), [getUser](examples/get_user.rs), [getCurrentUser](examples/get_current_user.rs) |
| Projects | [listProjects](examples/list_projects.rs), [getProject](examples/get_project.rs) |
| Time entries | [listTimeEntries](examples/list_time_entries.rs), [getTimeEntry](examples/get_time_entry.rs) |

Run the Go-recorded conformance scenarios and all 51 example Flows against local Dex with `cargo --config 'patch.crates-io.dex-connectors-sdk.path="../../../sdkrust"' test --locked --all-targets`. The example tests supply a temporary HTTP service, retry the initial 503 for reads or 500 for creations and deletions, and compare the completed Flow result with the corresponding Go recording.

## Resource deletions

The deletion Steps take a positive signed 64-bit Harvest ID. A confirmed HTTP 404 selects `notFound` on the first attempt. On a later Dex attempt it completes on `deleted` with the requested ID. A 404 without a recognizable Harvest error envelope retries. The connector records the Call ID as the idempotency key and sends the DELETE without a provider key header.

`deleteClient`, `deleteProject`, `deleteTimeEntry`, `deleteTimeEntryExternalReference`, `deleteUser`, `deleteContact`, `deleteTask`, `deleteInvoice`, `deleteExpense`, `deleteEstimate`.

[Runnable deletion example](examples/delete_client.rs).

## Record updates

Each update Step submits only the supplied fields. A confirmed update returns the resulting record through `updated`. A structured 404 selects `notFound` for a resource or `providerRejected` for company settings. An interrupted response retries the same update.

[updateClient](examples/update_client.rs), [updateProject](examples/update_project.rs), [updateTimeEntry](examples/update_time_entry.rs), [updateUser](examples/update_user.rs), [updateContact](examples/update_contact.rs), [updateCompany](examples/update_company.rs), [updateTask](examples/update_task.rs), [updateInvoice](examples/update_invoice.rs), [updateExpense](examples/update_expense.rs), [updateEstimate](examples/update_estimate.rs).

The `stopTimeEntry` Step accepts a positive time entry ID and returns the confirmed entry on `stopped`. After an unconfirmed request, the next attempt reads the timer first. A stopped timer completes immediately. A running timer receives another stop request. A missing timer selects `notFound`. [Run the timer stop example](examples/stop_time_entry.rs).

The package supports all 51 Harvest operations. The ten creation Steps return the new record on `created`. Harvest can accept a POST before its response is lost, so a retry can create a duplicate. The default cap is three possible sends. When a prior attempt saved a resource ID, the Step reads that ID to confirm the record. An unconfirmed creation at the cap selects `uncertain`. [Runnable creation example](examples/create_invoice.rs)
