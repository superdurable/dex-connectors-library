# GetResponse TypeScript contact inspection

This Flow calls `listContacts` with the static `getresponse` Dex Web connection. It stores the contact page in a Dex Attribute and completes with the typed result. In GetResponse, open https://app.getresponse.com/api > Integrations and API > API, generate or copy an API Key into the secret `api_key` field, and leave `baseUrl` blank for the displayed SMB API default.

With `DEX_PROJECT_*` and `DEX_FLOW_SERVICE_ADDRESS` set for a running Dex development environment, run from this package:

```sh
npm ci
npm run example:worker
```

In another terminal with the same project configuration, start a contact page at a positive page number:

```sh
npm run example:start -- 1
```

The Worker has no inbound listener. Optional outcome branches are unwired and fail the Flow when selected. For deterministic real-Dex verification, run `npm run test:integration` against `dexcli dev`. Live GetResponse authorization has not been tested.

## Strict FDG 2.0 generation

After building the package, make its own package import available to the analyzer:

```sh
npm run build
npm install --prefix examples/contact-inspection --no-save --no-package-lock --ignore-scripts .
cd examples/contact-inspection
dexcli visualize flow.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/getresponse-ts-fdg --open=false
```

The generated FDG must report `valid: true` with no diagnostics.

## Queue or maintain a test contact

The same Worker registers `GetResponseQueueContactTypeScript` and
`GetResponseContactMaintenanceTypeScript` on `getresponse`. The first returns
the email and list token that GetResponse accepted for processing. The second
updates and deletes a disposable contact whose ID you supply.

From `connectors/getresponse/typescript`, link the local manifest and generate
the strict FDG 2.0 graphs:

```sh
mkdir -p node_modules/@superdurable
ln -s ../.. node_modules/@superdurable/connector-getresponse
for flow in GetResponseQueueContactTypeScript GetResponseContactMaintenanceTypeScript; do
  dexcli visualize examples/contact-inspection/contact-writes.ts --flow "$flow" \
    --typescript-compiler node_modules/typescript --schema-version 2.0 --json \
    --open=false --out "/tmp/$flow"
done
```

With the Worker running, use a test list token and a disposable contact ID:

```sh
dexcli flow start getresponse-queue-ts-001 --flow-type GetResponseQueueContactTypeScript \
  --start-step-type QueueGetResponseExampleContact \
  --input '{"email":"ada@example.com","campaignId":"list123","name":"Ada"}' --yes

dexcli flow start getresponse-maintain-ts-001 --flow-type GetResponseContactMaintenanceTypeScript \
  --start-step-type UpdateGetResponseExampleContact \
  --input '{"contactId":"abc123","name":"Dex example"}' --yes
```

The integration test exercises both Flows on Dex against a local stand-in. It
verifies retry after a 503 during creation, and after an update response that
contains the wrong contact ID.
