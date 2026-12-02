# Smartsheet TypeScript connector

The `@superdurable/connector-smartsheet` package provides all 25 Dex Queries and Mutations for
sheets, rows, columns, folders, and workspaces. Use a Dex Web connection named `smartsheet` with an API
key from **Smartsheet > Account icon > Personal Settings > API Access**. The
connection keeps the secret outside Flow input and state.

`newProjectConnection(project, 'smartsheet')` loads the configured `baseUrl`,
`timeout`, and `maxResponseBytes` values and resolves the API key on each call.
The generated Step factories expose the manifest branches. The [runnable example](examples/smartsheet-lookup/flow.ts)
lists a page and reads its first sheet through a Dex Worker. The same Worker
registers [read Flows](examples/smartsheet-lookup/operations.ts) and
[write Flows](examples/smartsheet-lookup/write-flows.ts). Creates limit possible
sends and return an uncertain outcome when Smartsheet never confirms the
creation. Updates and deletes can be retried safely.
For workspace pagination, pass the returned `lastKey` as the next Flow input.

Cell values preserve provider JSON number tokens in the client response. The
`getRow` Flow uses a custom result codec to preserve those tokens across the
Step boundary. Use the same approach for any consuming Step that needs exact
cell values. Resource IDs use the generated `number` type and are limited to
JavaScript's safe integer range.

In v0.2.0, custom connections must provide each declared operation. Connections
created from a Smartsheet client or a Dex project bind them automatically.

Run `npm ci && npm run check` in this directory. To verify the example against
a local Dex stack, start `dexcli dev -dex-port 28501 -web-port 28502 -open=false`
and run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:28501 npm run integration:smartsheet-lookup`.
The integration uses a local Smartsheet stand-in that binds a free port and
checks the retry, both provider requests, and row delivery. Run
`npm run test:integration` with the same server address to exercise the
read and write Flows with Go-recorded provider responses. Real Smartsheet
authorization and live provider responses remain unverified.
