# Dropbox file Flows for TypeScript

This runnable Flow calls `getMetadata` through the static `dropbox` connection and completes with the selected file or folder identity. Unwired optional branches fail the Flow.

From `connectors/dropbox/typescript`, build the package and link it for local FDG 2.0 generation:

```bash
npm run build
ln -sfn ../.. node_modules/@superdurable/connector-dropbox
dexcli visualize examples/file-lookup/flow.ts --schema-version 2.0 --lint app --json --out /tmp/dropbox-ts-metadata-fdg --open=false
```

Configure the `dropbox / dropbox` OAuth connection in Dex Web as described in the [connector README](../../../README.md), then run `npm run example:worker`. Start `DropboxGetMetadataTypeScript` with a unique Flow ID and `{"path":"/example.txt"}`.

For a mock-backed real Dex check, start `dexcli dev -open=false` and run `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8983 npm run example:integration`. Live Dropbox authorization remains unverified.

The Worker also registers [five file management Flows](files.ts). Search takes a name fragment and an optional folder path. Folder creation accepts an existing folder, and deletion accepts a missing path. Copy and move take a source path or ID and an absolute destination path. Optional branches fail the Flow when unwired.

With `DEX_FLOW_SERVICE_ADDRESS` set, run `npm run test:integration` to exercise these Flows through a real Dex Worker and Client with a local Dropbox stand-in. Generate the copy Flow graph with `dexcli visualize examples/file-lookup/files.ts --flow DropboxCopyPathTypeScript --schema-version 2.0 --lint app --json --out - --open=false`.
