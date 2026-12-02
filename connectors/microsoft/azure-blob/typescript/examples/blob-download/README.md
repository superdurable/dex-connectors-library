# TypeScript Azure Blob download example

The Worker runs `MicrosoftAzureBlobDownloadTypeScript` through the static `microsoft-azure-blob` connection and stores the bounded download in an Attribute. From `connectors/microsoft/azure-blob/typescript`, run `npm run example:worker` with the project `DEX_PROJECT_*` environment and a running `dexcli dev` service. Run `npm run example:start -- docs example.txt`, replacing both values with your container and blob path. Optional branches are unwired. The integration test runs the same Flow against real Dex and a local provider fixture. Configure the connection with the [connector guide](../../../README.md).


## Container and blob operations

The same Worker registers the seven Flows in [`operations.ts`](operations.ts). Start a Flow by type with a unique Flow ID. Use an Azure test account for upload and delete examples. A container delete removes its blobs, and a blob delete includes its snapshots.

| Flow type | Example input |
| --- | --- |
| `AzureBlobListContainersTypeScript` | `{"prefix":"doc"}` |
| `AzureBlobGetContainerTypeScript` | `{"container":"docs"}` |
| `AzureBlobCreateContainerTypeScript` | `{"container":"dex-example"}` |
| `AzureBlobDeleteContainerTypeScript` | `{"container":"dex-example"}` |
| `AzureBlobListBlobsTypeScript` | `{"container":"docs","prefix":"reports/"}` |
| `AzureBlobPutBlobTypeScript` | `{"container":"docs","blobName":"example.txt","contentType":"text/plain","dataBase64":"aGVsbG8="}` |
| `AzureBlobDeleteBlobTypeScript` | `{"container":"docs","blobName":"example.txt"}` |

Set `DEX_FLOW_SERVICE_ADDRESS` to the local Dex gRPC endpoint and run `npm run test:integration`. The tests cover the new Flows and the container create path that confirms ownership after a retry.
