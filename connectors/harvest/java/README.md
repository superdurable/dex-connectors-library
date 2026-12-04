# Harvest connector for Java

The Java package provides 20 read operations for Harvest company settings, users, clients, contacts, projects, time entries, tasks, invoices, expenses and estimates. Queries by ID take a signed 64-bit integer and return the record on `found`. A list returns `listed` with a page and its next cursor. HTTP 408, 409, 429, 5xx responses and transport interruptions retry under the Step policy.

Configure the account ID and secret token in the project's [Harvest connection](../README.md#connection). The Worker reads public settings at startup and resolves the token for each attempt. A blank cursor starts a listing. A zero page size uses 100, with a maximum of 2000.

## Run the Worker

Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` to its service address. From this directory, use the following commands to run the tests, serve all the example Flows, or generate a Flow Definition Graph.

```sh
./gradlew --include-build ../../../sdkjava build dexDevTest
./gradlew --include-build ../../../sdkjava harvestWorker
dexcli visualize examples/io/superdurable/dexconnectors/harvest/ListInvoicesFlow.java --language java --schema-version 2.0 --lint app --json --open=false --out /tmp/harvest-list-invoices
```

| Resource | Runnable examples |
| --- | --- |
| Company | [getCompany](examples/io/superdurable/dexconnectors/harvest/GetCompanyFlow.java) |
| Clients | [listClients](examples/io/superdurable/dexconnectors/harvest/ListClientsFlow.java), [getClient](examples/io/superdurable/dexconnectors/harvest/GetClientFlow.java) |
| Contacts | [listContacts](examples/io/superdurable/dexconnectors/harvest/ListContactsFlow.java), [getContact](examples/io/superdurable/dexconnectors/harvest/GetContactFlow.java) |
| Tasks | [listTasks](examples/io/superdurable/dexconnectors/harvest/ListTasksFlow.java), [getTask](examples/io/superdurable/dexconnectors/harvest/GetTaskFlow.java) |
| Invoices | [listInvoices](examples/io/superdurable/dexconnectors/harvest/ListInvoicesFlow.java), [getInvoice](examples/io/superdurable/dexconnectors/harvest/GetInvoiceFlow.java) |
| Expenses | [listExpenses](examples/io/superdurable/dexconnectors/harvest/ListExpensesFlow.java), [getExpense](examples/io/superdurable/dexconnectors/harvest/GetExpenseFlow.java) |
| Estimates | [listEstimates](examples/io/superdurable/dexconnectors/harvest/ListEstimatesFlow.java), [getEstimate](examples/io/superdurable/dexconnectors/harvest/GetEstimateFlow.java) |
| Users | [listUsers](examples/io/superdurable/dexconnectors/harvest/ListUsersFlow.java), [getUser](examples/io/superdurable/dexconnectors/harvest/GetUserFlow.java), [getCurrentUser](examples/io/superdurable/dexconnectors/harvest/GetCurrentUserFlow.java) |
| Projects | [listProjects](examples/io/superdurable/dexconnectors/harvest/ListProjectsFlow.java), [getProject](examples/io/superdurable/dexconnectors/harvest/GetProjectFlow.java) |
| Time entries | [listTimeEntries](examples/io/superdurable/dexconnectors/harvest/ListTimeEntriesFlow.java), [getTimeEntry](examples/io/superdurable/dexconnectors/harvest/GetTimeEntryFlow.java) |

Every example uses the static `harvest` connection. Each read integration test returns a 503 on the first provider call and compares the persisted Flow result after retry with the Go recording.

## Resource deletions

The deletion Steps take a positive signed 64-bit Harvest ID. A confirmed HTTP 404 selects `notFound` on the first attempt. On a later Dex attempt it completes on `deleted` with the requested ID. A 404 without a recognizable Harvest error envelope retries. The connector records the Call ID as the idempotency key and sends the DELETE without a provider key header.

`deleteClient`, `deleteProject`, `deleteTimeEntry`, `deleteTimeEntryExternalReference`, `deleteUser`, `deleteContact`, `deleteTask`, `deleteInvoice`, `deleteExpense`, `deleteEstimate`.

[Runnable deletion example](examples/io/superdurable/dexconnectors/harvest/DeleteClientFlow.java).

## Record updates

Each update Step submits only the supplied fields. A confirmed update returns the resulting record through `updated`. A structured 404 selects `notFound` for a resource or `providerRejected` for company settings. An interrupted response retries the same update.

[updateClient](examples/io/superdurable/dexconnectors/harvest/UpdateClientFlow.java), [updateProject](examples/io/superdurable/dexconnectors/harvest/UpdateProjectFlow.java), [updateTimeEntry](examples/io/superdurable/dexconnectors/harvest/UpdateTimeEntryFlow.java), [updateUser](examples/io/superdurable/dexconnectors/harvest/UpdateUserFlow.java), [updateContact](examples/io/superdurable/dexconnectors/harvest/UpdateContactFlow.java), [updateCompany](examples/io/superdurable/dexconnectors/harvest/UpdateCompanyFlow.java), [updateTask](examples/io/superdurable/dexconnectors/harvest/UpdateTaskFlow.java), [updateInvoice](examples/io/superdurable/dexconnectors/harvest/UpdateInvoiceFlow.java), [updateExpense](examples/io/superdurable/dexconnectors/harvest/UpdateExpenseFlow.java), [updateEstimate](examples/io/superdurable/dexconnectors/harvest/UpdateEstimateFlow.java).

The `stopTimeEntry` Step accepts a positive time entry ID and returns the confirmed entry on `stopped`. After an unconfirmed request, the next attempt reads the timer first. A stopped timer completes immediately. A running timer receives another stop request. A missing timer selects `notFound`. [Run the timer stop example](examples/io/superdurable/dexconnectors/harvest/StopTimeEntryFlow.java).

The package supports all 51 Harvest operations. The ten creation Steps return the new record on `created`. Harvest can accept a POST before its response is lost, so a retry can create a duplicate. The default cap is three possible sends. When a prior attempt saved a resource ID, the Step reads that ID to confirm the record. An unconfirmed creation at the cap selects `uncertain`. [Runnable creation example](examples/io/superdurable/dexconnectors/harvest/CreateInvoiceFlow.java)
