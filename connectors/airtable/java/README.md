# Airtable for Java

The `getRecord` Query reads one record by base ID, table ID or name, and record ID. It returns the record ID, UTC creation time, and typed cell values. Airtable can find a record elsewhere in the same base. Its response does not identify the owning table.

The [lookup Worker](examples/io/superdurable/dexconnectors/airtable/GetRecordFlow.java) uses the static `airtable` connection. Configure a personal access token with `data.records:read` and access to the selected base using the [connection guide](../README.md). Start the Worker from this directory with the Dex project environment configured.

```sh
./gradlew airtableWorker
```

Start `JavaAirtableGetRecord` in Dex Web with `baseId`, `tableIdOrName`, and `recordId`. The example completes on `found`. The optional branches are `notFound`, `providerRejected`, `invalidResponse`, and `defect`. Each client paces requests per base and observes the 30-second cooldown after rate limiting.

The provider replay and local Dex Worker test use recorded Airtable responses. Set `DEX_FLOW_SERVICE_ADDRESS` to a running Dex server and run `./gradlew check dexDevTest`.
