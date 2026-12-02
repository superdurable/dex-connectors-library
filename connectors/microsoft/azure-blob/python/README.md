# Azure Blob Storage Python package

The package implements all eight Azure Blob Storage operations, covering container listing and management, blob download and listing, upload, and deletion. Version 0.2.0 expands `new_connection_with_operations` to require all eight operation handlers.

`Client.get_blob()` binds the signed, bounded `getBlob` Query. `GetBlobInput` contains `container` and `blob_name`; `BlobDownload` contains `data_base64`, `content_type`, and `etag`. See the [connector guide](../README.md) for Shared Key setup and the account limitation. The [runnable Flows](examples/blob_download/README.md) exercise a real Dex Worker with a local provider fixture. Live Azure access has not been verified.
