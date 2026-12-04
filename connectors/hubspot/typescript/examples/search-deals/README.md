# Search deals Flow

This example uses the static `hubspot-crm` Dex Web connection to search one bounded page of deals. The Worker entrypoint is `main.ts`; `start.ts` submits `input.example.json` and prints the page. Configure a HubSpot private app token or OAuth connection as described in the [TypeScript package README](../../README.md).

From `connectors/hubspot/typescript`, run `npm ci`, then `npm run example:search`. In another terminal run `npm run example:search:start -- examples/search-deals/input.example.json`. Set `DEX_FLOW_SERVICE_ADDRESS` for a nondefault Dex endpoint. `npm run test:integration` exercises this Flow through a real Dex Worker and Client against a local HubSpot stand-in.

## Create and archive a disposable deal

The same Worker registers `HubSpotCreateAndArchiveTypeScript` on `hubspot-crm`.
It creates a deal with the supplied properties, then archives the deal ID returned by HubSpot.
Use a test account with deal write permission if running against HubSpot.

From `connectors/hubspot/typescript`, make the local package manifest available to the FDG analyzer and generate the strict FDG 2.0 graph:

```sh
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-hubspot
dexcli visualize examples/search-deals/flow/workflow.ts --flow HubSpotCreateAndArchiveTypeScript \
  --typescript-compiler node_modules/typescript --schema-version 2.0 --json --open=false \
  --out /tmp/hubspot-create-and-archive-typescript
```

With the Worker running, submit a new Flow ID:

```sh
dexcli flow start hubspot-ts-example-001 --server 127.0.0.1:8801 \
  --flow-type HubSpotCreateAndArchiveTypeScript --start-step-type CreateHubSpotExampleRecord \
  --input '{"objectType":"deals","properties":{"dealname":"Disposable Dex example","dealstage":"appointmentscheduled","pipeline":"default"}}' --yes
```

The example integration test sends a 503 on the first create attempt and verifies the Worker retries before archiving the returned ID.
