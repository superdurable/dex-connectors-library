# Airtable for Java

The `getRecord` Query reads one record by base ID, table ID or name, and record ID. It returns the record ID, UTC creation time, and typed cell values. Airtable can find a record elsewhere in the same base. Its response does not identify the owning table.

The [lookup Worker](examples/io/superdurable/dexconnectors/airtable/GetRecordFlow.java) uses the static `airtable` connection. Configure a personal access token with `data.records:read` and access to the selected base using the [connection guide](../README.md). Start the Worker from this directory with the Dex project environment configured.

```sh
./gradlew airtableWorker
```

Start `JavaAirtableGetRecord` in Dex Web with `baseId`, `tableIdOrName`, and `recordId`. The example completes on `found`. The optional branches are `notFound`, `providerRejected`, `invalidResponse`, and `defect`. Each client paces requests per base and observes the 30-second cooldown after rate limiting.

The provider replay and local Dex Worker test use recorded Airtable responses. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex server and run `./gradlew check dexDevTest`.

## Delete one record

The [deletion Flow](examples/io/superdurable/dexconnectors/airtable/DeleteRecordFlow.java) uses the same named connection with `data.records:write` access to the selected base. Start `JavaAirtableDeleteRecord` with `baseId`, `tableIdOrName`, and the `recordId` of a disposable record. A matching deletion confirmation returns the record ID. A recognized Airtable 404 on the first attempt selects `alreadyAbsent`. A later 404 retries because it cannot establish the outcome of the earlier request.

## Update records

The [batch update Flow](examples/io/superdurable/dexconnectors/airtable/UpdateRecordsFlow.java) uses the `airtable` connection with `data.records:write` access to the selected base. The Worker also registers this Flow. Start `JavaAirtableUpdateRecords` with `baseId`, `tableIdOrName`, and one to ten `records`, each containing a distinct `id` and its `fields` object. A JSON null clears a field. Omitted fields retain their values. Set `typecast` to allow Airtable to convert cell values. The result includes updated records and any recognized attachment warnings.

## List one page

Start the [listing Worker](examples/io/superdurable/dexconnectors/airtable/ListRecordsFlow.java) with `./gradlew airtableWorker`, then start `JavaAirtableListRecords` with `baseId` and `tableIdOrName` using the same read connection. Set `fields`, `filters`, `sort`, or `viewIdOrName` to narrow the selection. Each call returns up to 100 records. Pass the returned `offset` to the next call to continue with the same selection. An empty offset marks the final page.

## Create or update records by merge fields

Start the [upsert Worker](examples/io/superdurable/dexconnectors/airtable/UpsertRecordsFlow.java) with `./gradlew airtableWorker`. Start `JavaAirtableUpsertRecords` with the write connection, a base and table, one to three `fieldsToMergeOn`, and up to ten records. Each record must supply a distinct combination of non-null merge values. Repeating the same request matches records created by an earlier attempt. The result distinguishes the records created and updated by the attempt that returned the confirmation.

## Append one record

Start the [creation Worker](examples/io/superdurable/dexconnectors/airtable/CreateRecordFlow.java) with `./gradlew airtableWorker`. Start `JavaAirtableCreateRecord` with `baseId`, `tableIdOrName`, and a `fields` object on the write connection. The Flow completes with the created record. A lost response may lead to a duplicate. The connector reads back a checkpointed record ID before resending, and selects `uncertain` if it cannot confirm creation after reaching the send cap.

## Start a Flow when a record changes

The [record change Worker](examples/io/superdurable/dexconnectors/airtable/RecordChangedFlow.java) polls the table selected for the `intake-record-changed` binding on the `airtable` connection. In Dex Web, choose a base, table, and Last modified time field with **Include time** enabled. The connection needs access to the base and the `schema.bases:read` and `data.records:read` scopes. Start the Worker with `./gradlew airtableWorker --args=record-changed`.

The first poll records a baseline. Each subsequent change starts a Flow with the record, its modification time in UTC, and an indicator that its creation time is within one second. The project runner persists the cursor and pending deliveries. A restarted Worker can resume an open page or read a renamed field from the schema using its stable ID.
