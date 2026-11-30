# Close lead lookup, related records, and deletion

`CloseLookupFlow` lists ten leads from a selected zero-based offset, then reads
the first lead by ID. The Worker also registers six related-record inspection Flows and one deletion Flow. The static Dex Web connection name is `close`.

Start `dexcli dev` and set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address
for both the Worker and the Flow starter. The example requires this variable.
Configure the private Dex Web `close` connection using a token created at
[Settings > Developer > API Keys](https://app.close.com/settings/api/).
Set `DEX_CONNECTOR_CONFIG_FILE` to the mode-0600 local Dex Web
`connections.json` file. From `connectors/close/typescript`, start the Worker:

```sh
npm run example:lookup
```

In another terminal with the same environment, start the Flow:

```sh
npm run example:lookup:start -- examples/close-lookup/input.example.json
```

The starter prints the safe lead result. No API key belongs in the input file.
The real Dex integration test uses a local Close HTTP fixture and covers both
provider reads plus a failed Flow from an unwired provider rejection:

```sh
DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:23740 npm run test:integration
```

In Dex Web, start `CloseContactInspectionTypeScript` with a `leadId` and an optional `skip` or `limit`. The task, note, email, SMS, and meeting inspection Flows use the same input. Each returns the first record on the selected page or a null record. Their names and Step factories are in the [Flow directory](flow/).

`CloseResourceDeletionTypeScript` deletes the record selected by `resource` and `resourceId`. The supported resources are `lead`, `contact`, `opportunity`, `task`, `note`, `call`, `email`, `sms`, and `meeting`. Deleting a lead removes its child records. The [integration test](../../test/integration/deletion.integration.test.ts) exercises each route against a local HTTP fixture.

Generate all eight FDG 2.0 graphs from an installed package. From `connectors/close/typescript`, run:

```sh
npm ci
consumer=$(mktemp -d)
npm pack --pack-destination "$consumer"
cp -R examples "$consumer/"
cd "$consumer"
npm install --no-save ./superdurable-connector-close-*.tgz typescript@5
mkdir graphs
for source in examples/close-lookup/flow/*.ts; do
  dexcli visualize "$source" --language typescript --schema-version 2.0 --lint app --json --open=false --out "graphs/$(basename "$source" .ts)"
done
dexcli dev -open=false -flow-rendering-dir "$consumer/graphs"
```

Open **Connectors → close** and save the connection. Start the Worker from the TypeScript package directory with the `DEX_CONNECTOR_CONFIG_FILE` path shown in Dex Web and the `DEX_FLOW_SERVICE_ADDRESS` printed by the dev server.

Live Close provider access has not been verified.
