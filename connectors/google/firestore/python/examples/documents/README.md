# Cloud Firestore Python examples

The Worker registers eight Flows on the static `google-firestore` Dex Web connection. Configure OAuth with the [connector guide](../../../README.md). From this package, run `uv sync --locked` and `uv run python -m examples.documents.worker` with a running `dexcli dev` and the project's `DEX_PROJECT_*` environment.

Start a Flow in Dex Web using a unique Flow ID. Replace the sample identifiers with your test project, collection, and document IDs. The write Flows change documents in the configured database.

| Flow type | Sample input |
| --- | --- |
| `FirestoreDocumentsListPython` | `{"projectId":"sample-project","collectionId":"events"}` |
| `FirestoreListDocumentDetailsPython` | `{"projectId":"sample-project","collectionId":"events","pageSize":10}` |
| `FirestoreGetDocumentPython` | `{"projectId":"sample-project","collectionId":"events","documentId":"sample-event"}` |
| `FirestoreCreateDocumentPython` | `{"projectId":"sample-project","collectionId":"events","documentId":"sample-event","fieldsJson":"{\"title\":{\"stringValue\":\"Hello\"}}"}` |
| `FirestorePutDocumentPython` | The same fields as create, with the complete replacement field map. |
| `FirestoreDeleteDocumentPython` | The same fields as get. |
| `FirestoreRunDocumentQueryPython` | `{"projectId":"sample-project","structuredQueryJson":"{\"from\":[{\"collectionId\":\"events\"}],\"limit\":10}"}` |
| `FirestoreListRootCollectionsPython` | `{"projectId":"sample-project","pageSize":10}` |

The create Flow wires the confirmed success branch. A provider-stored request marker can confirm creation after an interrupted response.

Run `dexcli visualize examples/documents/operations.py --python .venv/bin/python --flow FirestoreCreateDocumentPython --lint app --json --open=false --out /tmp/firestore-create-fdg` for the create graph.

Set `DEX_FLOW_SERVICE_ADDRESS` and run `uv run pytest examples/documents/integration_test.py` to exercise the Worker and Client with simulated provider responses. The create test returns a 500 after storing the document and verifies that the next attempt confirms it with one GET and no additional write.
