# Read and manage OneDrive items

`GetFileFlow` uses the static `onedrive-files` connection to return file or folder metadata. Configure that connection in Dex Web using the [OneDrive authorization guide](../../../README.md). Its `found` branch completes the Flow; optional error branches fail it. Credentials never enter the Flow input or output.

Start a Dex development stack, set `DEX_FLOW_SERVICE_ADDRESS` to its gRPC address and `DEX_CONNECTOR_CONFIG_FILE` to the private project connection file. From this package directory, run `npm run example:worker`, then in another terminal run `npm run example:start -- examples/get-file/input.example.json`. Set `itemId` to a real Graph item ID; `root` reads the drive root. Set `driveId` for another drive or an app-only connection.

Run `DEX_FLOW_SERVICE_ADDRESS=<dex-address> npm run test:integration` for a real Dex Worker and Client test with a local Graph stand-in. Generate strict Flow Definition Graph 2.0 with Dex CLI 1.28.0 or newer:

```sh
npm run build
npm install --prefix examples/get-file --no-save --no-package-lock --ignore-scripts .
cd examples/get-file
dexcli visualize flow/workflow.ts --language typescript --schema-version 2.0 --lint app --json --out - --open=false
```

Live Microsoft authorization has not been exercised.

The Worker also registers four [item management Flows](items.ts). Use the source drive and item IDs to queue a copy to a unique name in an existing folder. The queued result confirms acceptance. Rename and move take an existing item ID and set its name or parent. Delete sends an item to the recycle bin and succeeds if it is already absent. The integration test uses sample inputs to run each Flow against a local Graph stand-in. With `DEX_FLOW_SERVICE_ADDRESS` set, run `npm run test:integration`.

Generate the copy Flow graph with `dexcli visualize items.ts --flow OneDriveCopyFileTypeScript --schema-version 2.0 --lint app --json --out - --open=false`.
