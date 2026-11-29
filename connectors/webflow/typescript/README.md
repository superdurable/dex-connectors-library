# Webflow connector for TypeScript

Version 0.2.0 provides Query Steps for all six Webflow CMS reads.

| Resource | List | Read one |
| --- | --- | --- |
| Site collections | `newListCollectionsStep` | `newGetCollectionStep` |
| Staged items | `newListCollectionItemsStep` | `newGetCollectionItemStep` |
| Published items | `newListLiveCollectionItemsStep` | `newGetLiveCollectionItemStep` |

Custom clients supplied to `newConnection` or `newConnectionWithOperations`
must implement the four additional Queries. The packaged client and generated
mock bind all six automatically.

Configure a Dex project connection with a Webflow `site_token` scoped to
`CMS:read`. The connector manifest supplies the public API endpoint, a 15-second
request timeout, and a 2 MiB response limit; `baseUrl`, `timeout`, and
`maxResponseBytes` may be overridden in the connection configuration.
`timeout` accepts a Go duration string or integer nanoseconds, rounded up to
milliseconds for the HTTP request. Successful `data` outputs retain provider
JSON number precision and formatting.

From this directory, run `npm ci`, then start `dexcli dev -open=false` and
`npm run example:list-items`. Start `WebflowListItems` with an input such as
`{"collectionId":"62b720ef280c7a7a3be8cabe","limit":10}`. The Worker
loads the named connection from the Dex project and resolves its credential
for each call. The optional rejection, invalid response, and defect branches
are unwired, so selecting one fails the Flow.

For credential-free integration verification, start `dexcli dev` and run
`npm run integration:list-items`. It executes the same Flow with a generated
mock through a real Dex Worker and Client and checks retry and completion.
The provider replay fixtures additionally verify request and branch parity with Go.

The Worker also registers `WebflowPublishedItem`. It accepts the same collection
and pagination input, lists the published items, and returns the first item's
current fields. An empty page completes with `data` set to null. Run
`npm run integration:published` against a local Dex server to verify the retry,
lookup, and empty-page paths. [Published item Flow](examples/list-items/published.ts)

Regenerate the connector from the repository root with
`GOWORK=off go run ./cmd/connectorctl generate connectors/webflow/connector.yaml`.
To generate the published-item FDG 2.0 graph in a consuming project, install
the connector package and TypeScript, copy the runnable `published.ts` example,
and run `dexcli visualize published.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/webflow-published`.
