# Mixpanel TypeScript connector

`@superdurable/connector-mixpanel` version `0.2.0` supports all four Mixpanel operations in the Go connector.

Create a `MixpanelClient` with a positive numeric `projectId` and a credential provider that returns `serviceAccountUsername` and `serviceAccountSecret` as `SecretString` values. The credentials are resolved for each attempt and sent only as an HTTP Basic header. The default ingestion, export, and query hosts are the US Mixpanel endpoints; configure all three URLs for a regional project. `timeoutMs` defaults to 15,000 and `maxResponseBytes` to 2,097,152. Dex project connections accept the manifest's `timeout` as a Go duration such as `1m` or an integer nanosecond value.

`trackEvent` requires a stable event name, distinct ID, and Unix-second timestamp. It derives `$insert_id` from the Dex Call ID so retries preserve Mixpanel's deduplication tuple, and it is declared `repeatOnUnknown: safe`: only HTTP 400, 401, 403, 404, 411, 413, 414, 415, or 422 selects `providerRejected`, and every other unknown answer retries. `exportEvents` accepts an inclusive date range no longer than 30 days and a limit from 1 through 100, and returns only event name, distinct ID, time, and insert ID. The generated `newTrackEventStep` and `newExportEventsStep` route their happy branches; optional branches fail a Flow when unwired.

The [runnable event-track example](examples/event-track/) uses the static `mixpanel` connection. The [root connector README](../README.md) explains authorization and provider behavior. Tests replay [Go-recorded conformance scenarios](../../../conformance/connectors/mixpanel/scenarios.json). Live provider authorization, import, and export remain unverified.


The same Worker registers [MixpanelEventExport](examples/event-export/flow.ts), [MixpanelProfileQuery](examples/profile-query/flow.ts) and [MixpanelSavedCohorts](examples/saved-cohorts/flow.ts). In Dex Web, start the export with inclusive calendar dates and a limit. Start a profile query with a distinct ID or a cohort query with a limit from 1 to 1000. Profile and cohort queries use `queryBaseUrl`. The profile query preserves the original text of numeric identities. The cohort query returns IDs, names, and counts in provider order. IDs and counts within JavaScript’s safe integer range are numbers. Larger values use exact JSON number tokens with a `rawJSON` decimal string. Decode cohort Flow results using `exactIntegerJSONCodec<SavedCohorts>()`.

Run `npm run check` for provider parity and type checks. With `DEX_FLOW_SERVICE_ADDRESS` pointing to a running Dex server, `npm run test:integration` verifies retry and persistence against a local HTTP provider. For the FDG 2.0 diagrams, run these commands in the TypeScript package directory.

```sh
for example in event-export profile-query saved-cohorts; do
  dexcli visualize "examples/$example/flow.ts" --language typescript --typescript-compiler "$PWD/node_modules/typescript" --schema-version 2.0 --lint app --open=false --json --out "/tmp/mixpanel-$example"
done
```


### Migrating timestamps from version 0.1

`TrackEventInput.time` and `ExportedEvent.time` now use `SignedInteger`. Ordinary Unix timestamps are still numbers. For an integer outside JavaScript’s safe range, parse the original input with `parseExactIntegerJSON` or read the wire payload with `exactIntegerJSONCodec`. Consumers performing arithmetic can convert the decimal `rawJSON` string to `bigint` when the returned value is an object. The [event import Flow](examples/event-track/flow/workflow.ts) uses this codec for its Step input and persisted Attribute. The [export Flow](examples/event-export/flow.ts) uses it to receive the result.
