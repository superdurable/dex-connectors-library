# Google Contacts list Flow (TypeScript)

This runnable Flow lists one contact page through the static `google-contacts` connection. From this package run `npm ci` and `npm run check`. For local FDG 2.0 generation, link this unreleased package under `node_modules/@superdurable/connector-google-contacts`, then run `dexcli visualize examples/contacts/flow.ts --schema-version 2.0 --lint app --json --out /tmp/google-contacts-typescript-fdg --open=false`.

With `dexcli dev` running, set `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801` and run `npm run test:integration` to verify the provider retry through a real Worker and Client. After saving a Google OAuth connection in Dex Web, run `npm run example:worker` and `npm run example:start`. Live Google authorization has not been verified here.

## Update and delete a disposable contact

The same Worker registers `GoogleContactMaintenanceTypeScript` on `google-contacts`.
It reads the selected contact's source etag, replaces its name, clears its email,
and deletes the contact. Use only a disposable contact in a test account.

From `connectors/google/contacts/typescript`, link the local manifest and generate the strict FDG 2.0 graph:

```sh
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-google-contacts
dexcli visualize examples/contacts/maintenance.ts --flow GoogleContactMaintenanceTypeScript \
  --typescript-compiler node_modules/typescript --schema-version 2.0 --json --open=false \
  --out /tmp/google-contact-maintenance-typescript
```

With the Worker running, replace the sample resource name with your disposable contact's resource name:

```sh
dexcli flow start google-contact-ts-example-001 --flow-type GoogleContactMaintenanceTypeScript \
  --start-step-type ReadGoogleExampleContactRevision --input '{"resourceName":"people/c123"}' --yes
```

The local Dex integration test verifies read-back after an HTTP 412 and confirms the deletion from a Google-shaped 404 response.
