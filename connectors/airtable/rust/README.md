# Airtable for Rust

The `getRecord` Query reads one record by base ID, table ID or name, and record ID. It returns the record ID, UTC creation time, and typed cell values. Airtable can find a record elsewhere in the same base. Its response does not identify the owning table.

The [lookup Worker](examples/get_record.rs) uses the static `airtable` connection. Configure a personal access token with `data.records:read` and access to the selected base using the [connection guide](../README.md). Start the Worker from this directory with the Dex project environment configured.

```sh
cargo run --locked --example get_record
```

Start `RustAirtableGetRecord` in Dex Web with `baseId`, `tableIdOrName`, and `recordId`. The example completes on `found`. The optional branches are `notFound`, `providerRejected`, `invalidResponse`, and `defect`. Each client paces requests per base and observes the 30-second cooldown after rate limiting.

The provider replay and local Dex Worker test use recorded Airtable responses. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex server and run `cargo test --locked --all-targets`.

## Delete one record

The [deletion Flow](examples/delete_record.rs) uses the same named connection with `data.records:write` access to the selected base. Start `RustAirtableDeleteRecord` with `baseId`, `tableIdOrName`, and the `recordId` of a disposable record. Run `cargo run --locked --example delete_record` to start its Worker. A matching deletion confirmation returns the record ID. A recognized Airtable 404 on the first attempt selects `alreadyAbsent`. A later 404 retries because it cannot establish the outcome of the earlier request.

## Update records

The [batch update Flow](examples/update_records.rs) uses the `airtable` connection with `data.records:write` access to the selected base. Start the Worker with `cargo run --locked --example update_records`. Start `RustAirtableUpdateRecords` with `baseId`, `tableIdOrName`, and one to ten `records`, each containing a distinct `id` and its `fields` object. A JSON null clears a field. Omitted fields retain their values. Set `typecast` to allow Airtable to convert cell values. The result includes updated records and any recognized attachment warnings.

## List one page

Start the [listing Worker](examples/list_records.rs) with `cargo run --locked --example list_records`, then start `RustAirtableListRecords` with `baseId` and `tableIdOrName` using the same read connection. Set `fields`, `filters`, `sort`, or `viewIdOrName` to narrow the selection. Each call returns up to 100 records. Pass the returned `offset` to the next call to continue with the same selection. An empty offset marks the final page.

## Create or update records by merge fields

Start the [upsert Worker](examples/upsert_records.rs) with `cargo run --locked --example upsert_records`. Start `RustAirtableUpsertRecords` with the write connection, a base and table, one to three `fieldsToMergeOn`, and up to ten records. Each record must supply a distinct combination of non-null merge values. Repeating the same request matches records created by an earlier attempt. The result distinguishes the records created and updated by the attempt that returned the confirmation.

## Append one record

Start the [creation Worker](examples/create_record.rs) with `cargo run --locked --example create_record`. Start `RustAirtableCreateRecord` with `baseId`, `tableIdOrName`, and a `fields` object on the write connection. The Flow completes with the created record. A lost response may lead to a duplicate. The connector reads back a checkpointed record ID before resending, and selects `uncertain` if it cannot confirm creation after reaching the send cap.

## Start a Flow when a record changes

Start the [record change Worker](examples/record_changed.rs) with `cargo run --locked --example record_changed`. In Dex Web, configure `intake-record-changed` on the `airtable` connection. Select the base, table, and Last modified time field with **Include time** enabled. The connection needs access to the base and the `schema.bases:read` and `data.records:read` scopes.

The Worker seeds the current table position. Later changes start a Flow with the record and its UTC modification time. The project cursor and inbox survive a restart. A renamed field is resolved by its ID, and an expired page offset restarts the scan from the saved time window.
