# Select Supabase rows

`SelectRowsFlow` reads one bounded page through the static `supabase`
connection. The provider request runs in the connector Step; the Flow persists
only returned rows. Optional failure branches are unwired, so a rejection
fails the Flow.

Start `dexcli dev` on unused ports and set `DEX_FLOW_SERVICE_ADDRESS` to its
gRPC address. Configure the Dex Web connection named `supabase` with the
project REST URL ending in `/rest/v1` and a server-side secret API key. Set
`DEX_CONNECTOR_CONFIG_FILE` to the local Dex Web `connections.json` file.
From `connectors/supabase/typescript`, run:

```sh
npm ci
npm run build
npm run example:select
```

In another terminal with the same environment, edit `input.example.json` to
name an exposed table, then start the Flow:

```sh
npm run example:select:start -- examples/select-rows/input.example.json
```

The starter prints the selected rows. No secret belongs in the input file.

For local end-to-end verification with a provider stand-in on a free port:

```sh
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:28811 npm run test:integration
```

Generate and lint the strict Flow Definition Graph 2.0 with Dex CLI 1.28.0 or
newer, after making the local package visible to the analyzer:

```sh
npm run build
npm install --prefix examples/select-rows --no-save --no-package-lock --ignore-scripts .
cd examples/select-rows
dexcli visualize flow/workflow.ts --language typescript --schema-version 2.0 --lint app --json --out - --open=false
```

Live Supabase project permissions and response variants remain unverified.

## Look up one row or exercise a disposable row

The same Worker registers these Flows. Start one in Dex Web with a unique Flow ID.

| Flow type | Example input |
| --- | --- |
| `SupabaseRowLookupTypeScript` | `{"table":"projects","column":"id","value":"1"}` |
| `SupabaseTestRowLifecycleTypeScript` | `{"table":"projects","uniqueValue":"dex-example-unique","updatedName":"Dex renamed"}` |

Use a disposable test table from the Supabase dashboard under **Table Editor**. The lifecycle requires text columns `external_key` and `name`, with a database unique constraint on `external_key`. Choose a fresh key for each Flow. It inserts a row, updates its name, and deletes that same row.

```sh
npm run build
ln -s ../.. node_modules/@superdurable/connector-supabase
for flow in SupabaseRowLookupTypeScript SupabaseTestRowLifecycleTypeScript; do
  dexcli visualize examples/select-rows/flow/lifecycle.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --lint app \
    --json --out "/tmp/$flow" --open=false
done
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration
```

The integration test simulates an insert that committed before reporting HTTP 500. A real Dex Worker retries and confirms the row by its unique key before updating and deleting it. Live Supabase operations remain unverified.
