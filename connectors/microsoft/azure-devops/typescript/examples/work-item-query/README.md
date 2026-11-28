# Azure DevOps work item query Flow (TypeScript)

Run a flat WIQL SELECT and return the matching work item IDs in provider order. Configure the static `azure-devops` connection as described in the [connector README](../../../README.md). Run these commands from the language package with a Dex project environment.

```sh
npm ci
npm run build
npx tsx examples/work-item-query/worker.ts
```

Set `AZURE_DEVOPS_PROJECT` and run `npx tsx examples/work-item-query/start.ts` in another terminal.

Start a local Dex service and set `DEX_FLOW_SERVICE_ADDRESS`. Run `npm run test:integration` to verify provider retry and the persisted result with synthetic credentials.

Generate and lint the graph with `dexcli visualize examples/work-item-query/flow.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/work-item-query-fdg`.
