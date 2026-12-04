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

Generate the FDG 2.0 graphs from an installed package. From `connectors/close/typescript`, run:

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

## Write examples

The Worker registers three additional Flows against the same `close` connection. Start them from Dex Web with an account permitted to perform the selected write.

| Flow | Input and effect |
| --- | --- |
| [CloseResourceUpdateTypeScript](flow/resource-update.ts) | Supply `resource`, `resourceId` and `replacement`. The Flow updates the name of a lead or contact, task text, note content, an email draft subject, SMS draft text or a meeting note. |
| [CloseCreateRecordTypeScript](flow/create-record.ts) | Select `lead`, `contact`, `task`, `note`, `email` or `sms` with `resource` and supply `text`. Child records use `leadId`. For an email draft, supply a recipient email address. For an SMS draft, supply the local and recipient numbers in E.164 format as `sender` and `recipient`. |
| [CloseSendDraftTypeScript](flow/send-draft.ts) | Supply `channel` as `email` or `sms` and the existing `draftId`. Starting this Flow requests delivery. |

The integration suite runs every route against a local HTTP fixture and an actual Dex Worker. It checks the request bodies, read-back after a possible send, and recovery when a connection failure occurs at the send cap.


## Calls and opportunities

Start [CloseSalesActivityTypeScript](flow/sales-activity.ts) in Dex Web using the JSON input editor. The FDG resolver reports `start_input_unresolved` for its imported operation input types. Set `operation` to one of `listCalls`, `getCall`, `logCall`, `updateCall`, `listOpportunities`, `getOpportunity`, `createOpportunity`, or `updateOpportunity`. Supply that operation's fields in `input`. The [sample request](sales-activity.input.example.json) lists opportunities for a lead. Replace its example ID with the lead ID from Close. The Worker reads the API key from the named connection. Write operations modify your Close workspace.
