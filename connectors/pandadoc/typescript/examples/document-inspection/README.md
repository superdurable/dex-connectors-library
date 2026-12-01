# PandaDoc document Flows for TypeScript

This runnable Flow calls `getDocument` through the static `pandadoc` connection and persists the selected document status. Optional branches are unwired and fail the Flow when selected. Configure `api_key` in Dex Web Connections as described in the [connector README](../../../README.md).

From `connectors/pandadoc/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start -- <document-id>`. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Run the real Dex integration scenario with `DEX_FLOW_SERVICE_ADDRESS=127.0.0.1:8801 npm run test:integration`.

The Worker also registers five [document management Flows](documents.ts). Search takes optional page and name filters. Create takes a template ID, title, and recipients assigned to template roles. Update replaces the draft name. Send accepts a draft ID, optional subject and message, and a `silent` flag. Delete takes one document ID. The integration test verifies that the create Flow recovers a single document by its call marker after an unknown response and that a send with a complete empty 204 response succeeds.

From the package directory, generate the create graph with `dexcli visualize examples/document-inspection/documents.ts --flow PandaDocCreateDocumentTypeScript --schema-version 2.0 --lint app --json --out - --open=false`. Run `npm run build` and `ln -sfn ../.. node_modules/@superdurable/connector-pandadoc` first.
