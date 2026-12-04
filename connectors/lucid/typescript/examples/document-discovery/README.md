# Lucid TypeScript document discovery

This runnable Flow calls `listDocuments` through the static `lucid` connection and persists the returned document page. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/lucid/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start` for the first page or `npm run example:start -- <next-page-token>` for another page. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Run `npm run check` for deterministic package checks. With `DEX_FLOW_SERVICE_ADDRESS` set to the local Dex service, run `npm run test:integration` for the real Worker and Client path.

The same Worker also registers `LucidSearchDocumentDetailsTypeScript`. Start that Flow in Dex Web with `{"keywords":"roadmap","pageToken":""}`. It returns the first match’s metadata in `document`, or `null` when the search page is empty. The optional `pageToken` selects a subsequent page. See the [Flow source](search-details.ts).

Generate the FDG using the example and the packaged connector. Run these commands from the package directory so the visualizer can resolve both Step factories from the installed package metadata.

```sh
consumer_dir=$(mktemp -d)
npm pack --pack-destination "$consumer_dir"
npm install --prefix "$consumer_dir" "$consumer_dir"/superdurable-connector-lucid-*.tgz
cp -R examples "$consumer_dir"/
dexcli visualize "$consumer_dir"/examples/document-discovery/search-details.ts --language typescript --schema-version 2.0 --lint app --json --out /tmp/lucid-typescript-search --open=false
```
