# Azure Blob Storage TypeScript package

The package implements all eight Azure Blob Storage operations, covering container listing and management, blob download and listing, upload, and deletion. Version 0.2.0 expands `newConnectionWithOperations` to require all eight operation handlers.

`MicrosoftAzureBlobClient.getBlob()` binds the signed, bounded `getBlob` Query. `GetBlobInput` contains `container` and `blobName`; `BlobDownload` contains `dataBase64`, `contentType`, and `etag`. See the [connector guide](../README.md) for Shared Key setup and the account limitation. The [runnable Flows](examples/blob-download/README.md) exercise a real Dex Worker with a local provider fixture. Live Azure access has not been verified.
