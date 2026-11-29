# Coda TypeScript connector

`@superdurable/connector-coda` provides read-only document, table, column, and row queries for Dex TypeScript Flows. The generated operation
factories and models come from [the connector manifest](../connector.yaml);
`CodaClient` resolves the private API token for each call.
The encoded row output preserves provider JSON number text, including integers
above JavaScript's safe integer range. Consumers that parse those values as
JavaScript numbers must use a lossless JSON parser to retain their precision.

The [runnable list example](examples/list-rows/) uses the static `coda`
connection and calls `newListRowsStep`. Its happy-path `listed` branch
completes the Flow; an unwired optional branch fails it. The operation inputs
contain only document, table, and row IDs, page size, and page token. Do not
put an API token in Flow input.

Install the package with `npm install @superdurable/connector-coda`. To
prepare a local Worker, create a private Dex project connection named `coda`
for provider `coda`. The connection must supply `api_token`; its
`baseUrl`, `timeout` (a Go duration), and `maxResponseBytes` fields may use manifest
defaults. Direct `CodaClient` configuration accepts `timeoutMs` in milliseconds.
[The runnable Worker and starter](examples/list-rows/README.md)
load that connection through `newProjectConnection`.

Run the package checks from this directory with `npm ci && npm run check`.
The [Go-recorded scenarios](../../../conformance/connectors/coda/scenarios.json)
verify request paths, headers, query parameters, outputs, branches, and retry
classification in TypeScript. The real Dex integration test uses a local Coda
HTTP fixture. Live Coda authorization, document permissions, and response
variants have not been verified.


## Table schema discovery

The [schema discovery Flow](examples/schema-discovery/flow.ts) uses `listDocs`, `getDoc`, `listTables`, `getTable`, and `listColumns`. Metadata list results contain `items` and `nextPageToken`. Each item exposes its provider `id` and `name`. Pass the opaque token back as `pageToken` on a subsequent page. The limit ranges from zero (provider default) to 500 and the token may contain up to 2048 UTF-8 bytes. A response that echoes the connection token selects `defect`.

With the private `coda` connection configured, run the [Worker](examples/schema-discovery/main.ts) from this directory.

```sh
npm run build
npx tsx examples/schema-discovery/main.ts
```

Start `TypeScriptCodaTableSchema` with a `ListDocsInput`. The Flow returns a `ColumnsPage`, including an empty page when the selected document page or table list is empty. To test the example, start `dexcli dev -open=false`, set `DEX_FLOW_SERVICE_ADDRESS`, and run `npm run test:integration`.

In a consuming project with the connector installed, copy the example and generate its graph.

```sh
dexcli visualize examples/schema-discovery/flow.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/coda-typescript-schema
```
