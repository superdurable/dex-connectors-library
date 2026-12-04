# Python Azure Blob download example

The Worker runs `MicrosoftAzureBlobDownloadPython` through the static `microsoft-azure-blob` connection and stores the bounded download in an Attribute. From `connectors/microsoft/azure-blob/python`, run `uv run python -m examples.blob_download.worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Start the Flow with a unique ID and `GetBlobInput(container="docs", blob_name="example.txt")`, using your actual container and path. Optional branches are unwired. `integration_test.py` runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).


## Container and blob operations

The same Worker registers the seven Flows in [`operations.py`](operations.py). Start a Flow by type with a unique Flow ID. Use an Azure test account for upload and delete examples. A container delete removes its blobs, and a blob delete includes its snapshots.

| Flow type | Example input |
| --- | --- |
| `AzureBlobListContainersPython` | `{"prefix":"doc"}` |
| `AzureBlobGetContainerPython` | `{"container":"docs"}` |
| `AzureBlobCreateContainerPython` | `{"container":"dex-example"}` |
| `AzureBlobDeleteContainerPython` | `{"container":"dex-example"}` |
| `AzureBlobListBlobsPython` | `{"container":"docs","prefix":"reports/"}` |
| `AzureBlobPutBlobPython` | `{"container":"docs","blobName":"example.txt","contentType":"text/plain","dataBase64":"aGVsbG8="}` |
| `AzureBlobDeleteBlobPython` | `{"container":"docs","blobName":"example.txt"}` |

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex gRPC endpoint and run `uv run pytest -q examples/blob_download/integration_test.py`. The tests cover the new Flows and the container create path that confirms ownership after a retry.
