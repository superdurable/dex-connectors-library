# List Mailgun sending domains

Save the named `mailgun` connection using the [Mailgun setup guide](../../../README.md). Start `dexcli dev -open=false` and set `DEX_FLOW_SERVICE_ADDRESS` and `DEX_CONNECTOR_CONFIG_FILE` for the project. From the TypeScript package directory, start the Worker and then submit a page request in a second terminal.

```sh
npm run example:domains
npm run example:domains:start -- examples/list-domains/input.example.json
```

The Flow preserves the exact account count in the result and in its `mailgun-domains-page` Attribute. Use `exactIntegerJSONCodec` when consuming 64-bit offsets and counts across Dex Steps. The starter accepts ordinary JSON integer literals.

```sh
dexcli visualize examples/list-domains/flow/workflow.ts --language typescript --schema-version 2.0 --lint app --json --open=false --out /tmp/mailgun-domains
```
