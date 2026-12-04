# Zoho CRM connector for Java

The Java package implements all six operations, including `upsertRecord` and `updateRecord`. Bind them to the hosted project with `ZohoCrmClient.fromProject`. The client resolves credentials on each attempt and uses the OAuth method for the selected Zoho data center. Field metadata, record values, and picklist options retain the provider's JSON types and names. [Connector contract and OAuth setup](../README.md)

Use the typed factories in `ZohoCrmSteps` to connect each operation to its Dex branches. The examples return results on the success branch. A changed-records cursor points to the last modification time and record ID. Pass it to a follow-up read to continue without offset paging.

An upsert identifies a record by one to three populated duplicate-check fields. An update applies absolute field values, including JSON null to clear a field. Ambiguous write outcomes retry using the same values. A first duplicate-data response to an upsert causes one resend. A second duplicate-data response selects `conflict`. Use `shouldSkipAutomation` to suppress workflow rules, approvals, and blueprints. Zoho can run the selected automations again on a repeated write.

## Run the examples

Configure a connection named `zoho-crm-sales` in Dex Web. Supply the hosted project's `DEX_PROJECT_*` environment and the Dex server address in `DEX_FLOW_SERVICE_ADDRESS`. Start the Worker from this package directory.

```sh
./gradlew --include-build ../../../../sdkjava zohoCrmWorker
```

| Flow type | Example input |
| --- | --- |
| [JavaZohoCrmFindRecords](examples/io/superdurable/dexconnectors/zohocrm/FindRecordsFlow.java) | `{"email":"ada@example.com","limit":10,"offset":0}` |
| [JavaZohoCrmGetRecord](examples/io/superdurable/dexconnectors/zohocrm/GetRecordFlow.java) | `{"module":"Deals","recordId":"123","fields":["Stage"]}` |
| [JavaZohoCrmListModifiedRecords](examples/io/superdurable/dexconnectors/zohocrm/ListModifiedRecordsFlow.java) | `{"module":"Deals","fields":["Stage"],"modifiedSince":"2026-10-25T00:00:00Z","cursor":"","limit":100}` |
| [JavaZohoCrmListModuleFields](examples/io/superdurable/dexconnectors/zohocrm/ListModuleFieldsFlow.java) | `{"module":"Deals"}` |
| [JavaZohoCrmUpsertRecord](examples/io/superdurable/dexconnectors/zohocrm/UpsertRecordFlow.java) | `{"email":"ada@example.com","lastName":"Lovelace","triggers":[],"shouldSkipAutomation":true}` |
| [JavaZohoCrmUpdateRecord](examples/io/superdurable/dexconnectors/zohocrm/UpdateRecordFlow.java) | `{"recordId":"123","stage":"Qualification","triggers":[],"shouldSkipAutomation":true}` |

When starting a changed-records feed, supply `modifiedSince` and leave `cursor` blank. For later pages, leave `modifiedSince` blank and supply the preceding result's `cursor`. Substitute IDs and field names from your own Zoho CRM organization.

## Verify locally

Start `dexcli dev -open=false`, export `DEX_FLOW_SERVICE_ADDRESS`, and run the Go provider replays, OAuth tests, and six real Dex Worker tests against a local HTTP fixture.

```sh
./gradlew --include-build ../../../../sdkjava build dexDevTest
```

Generate FDG 2.0 and run application lint for each Flow.

```sh
for flow in FindRecords GetRecord ListModifiedRecords ListModuleFields UpsertRecord UpdateRecord; do
  dexcli visualize "examples/io/superdurable/dexconnectors/zohocrm/${flow}Flow.java" --language java --flow "JavaZohoCrm${flow}" --schema-version 2.0 --lint app --open=false --json --out "/tmp/zoho-crm-java-${flow}"
done
```

Live Zoho authorization, reads, and writes remain unverified.
