# Cloud Firestore TypeScript examples

The Worker registers eight Flows on the static `google-firestore` Dex Web connection. Configure OAuth with the [connector guide](../../../README.md). From this package, run `npm ci` and `npm run example:worker` with a running `dexcli dev` and the project's `DEX_PROJECT_*` environment.

Start a Flow in Dex Web using a unique Flow ID. Replace the sample identifiers with your test project, collection, and document IDs. The write Flows change documents in the configured database.

| Flow type | Sample input |
| --- | --- |
| `FirestoreDocumentsListTypeScript` | `{"projectId":"sample-project","collectionId":"events"}` |
| `FirestoreListDocumentDetailsTypeScript` | `{"projectId":"sample-project","collectionId":"events","pageSize":10}` |
| `FirestoreGetDocumentTypeScript` | `{"projectId":"sample-project","collectionId":"events","documentId":"sample-event"}` |
| `FirestoreCreateDocumentTypeScript` | `{"projectId":"sample-project","collectionId":"events","documentId":"sample-event","fieldsJson":"{\"title\":{\"stringValue\":\"Hello\"}}"}` |
| `FirestorePutDocumentTypeScript` | The same fields as create, with the complete replacement field map. |
| `FirestoreDeleteDocumentTypeScript` | The same fields as get. |
| `FirestoreRunDocumentQueryTypeScript` | `{"projectId":"sample-project","structuredQueryJson":"{\"from\":[{\"collectionId\":\"events\"}],\"limit\":10}"}` |
| `FirestoreListRootCollectionsTypeScript` | `{"projectId":"sample-project","pageSize":10}` |

The create Flow wires the confirmed success branch. A provider-stored request marker can confirm creation after an interrupted response.

For TypeScript graph generation, run `npm run build` and link the local package with `ln -sfn ../.. node_modules/@superdurable/connector-google-firestore`.

Run `dexcli visualize examples/documents/operations.ts --flow FirestoreCreateDocumentTypeScript --lint app --json --open=false --out /tmp/firestore-create-fdg` for the create graph.

Set `DEX_FLOW_SERVICE_ADDRESS` and run `npm run test:integration` to exercise the Worker and Client with simulated provider responses. The create test returns a 500 after storing the document and verifies that the next attempt confirms it with one GET and no additional write.
