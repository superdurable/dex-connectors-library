# Algolia index and record Flows

| Flow type | Example input | Result |
| --- | --- | --- |
| `AlgoliaIndexSearch` | `{"indexName":"products","query":"notebook","hitsPerPage":2}` | One page of matches |
| `AlgoliaReplaceObject` | `{"indexName":"products","objectID":"product-1","attributes":{"name":"Meridian notebook"}}` | Queued replacement task |
| `AlgoliaIndexListing` | `{"page":1,"hitsPerPage":20}` | One page of index names and counts |
| `AlgoliaTestRecordMaintenance` | `{"indexName":"test-records","objectID":"example-1","name":"Updated"}` | Queued deletion task |

Use a disposable record for `AlgoliaTestRecordMaintenance`. The Flow looks up
the record, sets its display name, and queues deletion. The mutation results
acknowledge submission to Algolia’s indexing queue.

Run the Worker from `connectors/algolia/typescript`. After `npm ci`, configure
a Dex Web connection named `algolia` with the application ID and restricted
API key from the [authorization guide](../../../README.md#authorization).
Start `dexcli dev -open=false`, export `DEX_FLOW_SERVICE_ADDRESS` with its Dex
gRPC address, and run `npm run example:index-search`.

Run `npm run integration:index-search` with the same address to verify the
Flows, including an update retry and a deletion response containing only the
task ID and deletion timestamp. The test uses simulated Algolia responses.

Generate strict Flow Definition Graph 2.0 files from the package directory:

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-algolia
for flow in AlgoliaIndexListing AlgoliaTestRecordMaintenance; do
  dexcli visualize examples/index-search/index-maintenance.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 \
    --json --open=false --out "/tmp/$flow"
done
```
