# Productboard TypeScript feature discovery

This runnable Flow calls `listFeatures` through the static `productboard` connection and persists the returned feature page. Optional branches are unwired and fail the Flow when selected. Configure `api_token` in Dex Web Connections as described in the [connector README](../../README.md).

From `connectors/productboard/typescript`, run `npm run example:worker`. In another terminal, run `npm run example:start` for the first page or `npm run example:start -- <next-cursor>` for another page. The Worker requires the project's `DEX_PROJECT_*` environment and a running `dexcli dev` service.

Run `npm run check` for deterministic package checks. With `DEX_FLOW_SERVICE_ADDRESS` set to the local Dex service, run `npm run test:integration` for the real Worker and Client path.


## Feature and note Flows

The same Worker registers the Flows in [`operations.ts`](operations.ts). Start them by Flow type with a Dex Client and the matching JSON input. Substitute IDs returned by your Productboard account.

| Flow type | Example input |
| --- | --- |
| `ProductboardGetFeatureTypeScript` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardCreateFeatureTypeScript` | `{"name":"Roadmap","parentComponentId":"223e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardRenameFeatureTypeScript` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000","name":"Roadmap"}` |
| `ProductboardDeleteFeatureTypeScript` | `{"featureId":"123e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardListNotesTypeScript` | `{"pageCursor":"cursor-1"}` |
| `ProductboardGetNoteTypeScript` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardCreateTextNoteTypeScript` | `{"content":"<p>Feedback.</p>","name":"Example note"}` |
| `ProductboardRenameNoteTypeScript` | `{"name":"Renamed note","noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardArchiveNoteTypeScript` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |
| `ProductboardDeleteNoteTypeScript` | `{"noteId":"323e4567-e89b-12d3-a456-426614174000"}` |

Use a component UUID as the parent when creating a feature. Note creation sends content to Productboard and returns only the note metadata. Reconcile an `uncertain` creation in Productboard before issuing a new create. Feature and note deletion is permanent.

Select a Flow type when generating the strict 2.0 graph.
Run this command from the example directory after the package setup above.

```sh
dexcli visualize operations.ts --flow ProductboardGetNoteTypeScript --language typescript \
  --schema-version 2.0 --lint app --json --out - --open=false
```
