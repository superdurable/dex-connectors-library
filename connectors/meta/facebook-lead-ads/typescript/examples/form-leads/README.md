# Facebook Lead Ads form leads Flow (TypeScript)

Read one page of lead IDs, form IDs, ad IDs, and creation times. Configure the static `facebook-lead-ads` connection as described in the [connector README](../../../README.md). Run these commands from the language package with a Dex project environment.

```sh
npm ci
npm run build
npx tsx examples/form-leads/worker.ts
```

Set `FACEBOOK_LEAD_FORM_ID` and run `npx tsx examples/form-leads/start.ts` in another terminal.

Start a local Dex service and set `DEX_FLOW_SERVICE_ADDRESS`. Run `npm run test:integration` to verify provider retry and the persisted result with synthetic credentials.

Generate and lint the graph with `dexcli visualize examples/form-leads/flow.ts --language typescript --schema-version 2.0 --lint app --open=false --json --out /tmp/form-leads-fdg`.
