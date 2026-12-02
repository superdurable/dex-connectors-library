# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListContainersInput selects a page of storage account containers.
@dataclass(frozen=True, slots=True)
class ListContainersInput:
    # Prefix filters container names; blank includes all containers.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Marker resumes from a prior ContainersPage; blank starts at the beginning.
    marker: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListContainersInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# ContainersPage contains bounded container names and a continuation marker.
@dataclass(frozen=True, slots=True)
class ContainersPage:
    # Names are the container names on this page.
    names: tuple[str, ...] = ()
    # NextMarker is blank when the list is complete.
    next_marker: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextMarker'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'names', _replace_nil_slices(self.names, 1))


ContainersPage.__annotations__['names'] = tuple[str, ...] | None
ContainersPage.__dataclass_fields__['names'].type = tuple[str, ...] | None
setattr(ContainersPage, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# GetContainerInput identifies one storage account container.
@dataclass(frozen=True, slots=True)
class GetContainerInput:
    # Container is the lowercase Azure Storage container name.
    container: str = ''


setattr(GetContainerInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# ContainerProperties contains version and modification metadata.
@dataclass(frozen=True, slots=True)
class ContainerProperties:
    # ETag identifies this version of the container properties.
    etag: str = ''
    # LastModified is Azure's RFC 1123 timestamp.
    last_modified: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastModified'})


setattr(ContainerProperties, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# CreateContainerInput names one container to create.
@dataclass(frozen=True, slots=True)
class CreateContainerInput:
    # Container is the new lowercase Azure Storage container name.
    container: str = ''


setattr(CreateContainerInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# ContainerWriteResult identifies the created container.
@dataclass(frozen=True, slots=True)
class ContainerWriteResult:
    # Container is the storage account container name.
    container: str = ''


setattr(ContainerWriteResult, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# DeleteContainerInput identifies a container and all of its blobs for deletion.
@dataclass(frozen=True, slots=True)
class DeleteContainerInput:
    # Container is the lowercase Azure Storage container name.
    container: str = ''


setattr(DeleteContainerInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# ContainerDeleteResult reports acceptance of container deletion.
@dataclass(frozen=True, slots=True)
class ContainerDeleteResult:
    # Deleted is true when Azure accepted deletion or the container was absent.
    deleted: bool = False


setattr(ContainerDeleteResult, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# ListBlobsInput selects one container page, optional prefix, and continuation marker.
@dataclass(frozen=True, slots=True)
class ListBlobsInput:
    # Container is the lowercase Azure Storage container name.
    container: str = ''
    # Prefix limits names to the given path prefix; blank includes all names.
    prefix: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Marker resumes from a prior BlobsPage; blank starts at the beginning.
    marker: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListBlobsInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# BlobsPage contains bounded blob names and an optional continuation marker.
@dataclass(frozen=True, slots=True)
class BlobsPage:
    # Names are the names on this page.
    names: tuple[str, ...] = ()
    # NextMarker is blank when the list is complete.
    next_marker: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextMarker'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'names', _replace_nil_slices(self.names, 1))


BlobsPage.__annotations__['names'] = tuple[str, ...] | None
BlobsPage.__dataclass_fields__['names'].type = tuple[str, ...] | None
setattr(BlobsPage, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# PutBlobInput replaces one block blob with bounded base64-decoded content.
@dataclass(frozen=True, slots=True)
class PutBlobInput:
    # Container is the lowercase Azure Storage container name.
    container: str = ''
    # BlobName is the path inside the container.
    blob_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'blobName'})
    # DataBase64 is the complete blob body encoded with standard base64.
    data_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'dataBase64'})
    # ContentType is the non-secret HTTP media type, such as text/plain.
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})


setattr(PutBlobInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# BlobWriteResult contains the ETag Azure assigned to the stored blob.
@dataclass(frozen=True, slots=True)
class BlobWriteResult:
    # ETag identifies the stored version for conditional follow-up calls.
    etag: str = ''


setattr(BlobWriteResult, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# DeleteBlobInput identifies one blob to remove.
@dataclass(frozen=True, slots=True)
class DeleteBlobInput:
    # Container is the lowercase Azure Storage container name.
    container: str = ''
    # BlobName is the path inside the container.
    blob_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'blobName'})


setattr(DeleteBlobInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# BlobDeleteResult reports whether Azure accepted a deletion request.
@dataclass(frozen=True, slots=True)
class BlobDeleteResult:
    # Deleted is true when Azure accepted deletion or the blob was already absent.
    deleted: bool = False


setattr(BlobDeleteResult, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# GetBlobInput names one blob within a lowercase Azure Storage container.
@dataclass(frozen=True, slots=True)
class GetBlobInput:
    container: str = ''
    blob_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'blobName'})


setattr(GetBlobInput, '__module__', 'dex_connectors.microsoft_azure_blob.models')


# BlobDownload holds bounded blob bytes as base64 and non-secret response metadata.
@dataclass(frozen=True, slots=True)
class BlobDownload:
    data_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'dataBase64'})
    content_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentType'})
    etag: str = ''


setattr(BlobDownload, '__module__', 'dex_connectors.microsoft_azure_blob.models')
