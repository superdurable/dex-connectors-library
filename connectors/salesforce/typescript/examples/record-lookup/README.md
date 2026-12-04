# Salesforce record lookup example

This Flow reads one Contact through the static `salesforce-crm` Dex Web connection. Configure that connection using the Salesforce authorization guide, then run `npm run example:worker` and `npm run example:start -- 003RM000001AbcdYAC` from the TypeScript package. The Worker and start command are checked in under this directory.

The integration test uses a real `dexcli dev` server and an inert local Salesforce HTTP fake. Live Salesforce OAuth consent, JWT bearer authorization, and org API access remain unverified.

## Create and delete a disposable Contact

The same Worker registers `SalesforceContactLifecycleTypeScript` on `salesforce-crm`.
The Flow creates a Contact and deletes the confirmed ID. Use a sandbox org if running it against Salesforce.

From `connectors/salesforce/typescript`, link the local manifest for FDG analysis and generate the strict FDG 2.0 graph:

```sh
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-salesforce
dexcli visualize examples/record-lookup/contact-lifecycle.ts --flow SalesforceContactLifecycleTypeScript \
  --typescript-compiler node_modules/typescript --schema-version 2.0 --json --open=false --out /tmp/salesforce-contact-typescript
```

With the Worker running, submit the Flow with a new ID:

```sh
dexcli flow start salesforce-ts-example-001 --flow-type SalesforceContactLifecycleTypeScript \
  --start-step-type CreateSalesforceExampleContact --input '{"lastName":"Disposable Dex example"}' --yes
```

The integration test exercises creation after a 503, then deletion of the returned ID.
