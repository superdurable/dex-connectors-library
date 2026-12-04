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


# CreateBoxFolderInput creates one named folder under a parent.
@dataclass(frozen=True, slots=True)
class CreateBoxFolderInput:
    # ParentID is a decimal Box folder ID; 0 is root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})
    # Name is the new folder name, unique within the parent.
    name: str = ''


setattr(CreateBoxFolderInput, '__module__', 'dex_connectors.box.models')


# CreatedBoxItem identifies a created or copied item.
@dataclass(frozen=True, slots=True)
class CreatedBoxItem:
    # ID is the stable Box item ID.
    id: str = ''
    # Type is file or folder.
    type: str = ''
    # Name is the created item's name.
    name: str = ''
    # ParentID is the destination folder ID.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})


setattr(CreatedBoxItem, '__module__', 'dex_connectors.box.models')


# CopyBoxFileInput copies one file under an explicit destination name.
@dataclass(frozen=True, slots=True)
class CopyBoxFileInput:
    # FileID is the source file's decimal ID.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # ParentID is the destination folder ID; 0 is root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})
    # Name is the destination file name, unique within the parent.
    name: str = ''


setattr(CopyBoxFileInput, '__module__', 'dex_connectors.box.models')


# CopyBoxFolderInput copies one folder under an explicit destination name.
@dataclass(frozen=True, slots=True)
class CopyBoxFolderInput:
    # FolderID is the source folder's decimal ID; root cannot be copied.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # ParentID is the destination folder ID; 0 is root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})
    # Name is the destination folder name, unique within the parent.
    name: str = ''


setattr(CopyBoxFolderInput, '__module__', 'dex_connectors.box.models')


# UpdateBoxFileInput selects a file and absolute fields to replace.
@dataclass(frozen=True, slots=True)
class UpdateBoxFileInput:
    # FileID appears in Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # Name is the desired file name; blank leaves it unchanged.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ParentID is the destination folder ID; blank leaves the parent unchanged and 0 selects root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId', 'dex_json_omit_default': True})
    # SharedLinkAccess is open, company, or collaborators; blank leaves sharing unchanged.
    shared_link_access: str = _dataclass_field(default='', metadata={'dex_json_name': 'sharedLinkAccess', 'dex_json_omit_default': True})


setattr(UpdateBoxFileInput, '__module__', 'dex_connectors.box.models')


# UpdatedBoxItem contains the selected Box metadata after an update.
@dataclass(frozen=True, slots=True)
class UpdatedBoxItem:
    # ID is the stable file or folder ID.
    id: str = ''
    # Type is file or folder.
    type: str = ''
    # Name is the current item name.
    name: str = ''
    # ParentID is the current parent folder ID, when returned by Box.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId', 'dex_json_omit_default': True})


setattr(UpdatedBoxItem, '__module__', 'dex_connectors.box.models')


# UpdateBoxFolderInput selects a folder and absolute fields to replace.
@dataclass(frozen=True, slots=True)
class UpdateBoxFolderInput:
    # FolderID appears in Box Web's /folders/<ID> URL; root cannot be updated.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # Name is the desired folder name; blank leaves it unchanged.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # ParentID is the destination folder ID; blank leaves the parent unchanged and 0 selects root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId', 'dex_json_omit_default': True})
    # SharedLinkAccess is open, company, or collaborators; blank leaves sharing unchanged.
    shared_link_access: str = _dataclass_field(default='', metadata={'dex_json_name': 'sharedLinkAccess', 'dex_json_omit_default': True})


setattr(UpdateBoxFolderInput, '__module__', 'dex_connectors.box.models')


# ShareBoxFileInput selects a file and desired shared link access.
@dataclass(frozen=True, slots=True)
class ShareBoxFileInput:
    # FileID is the decimal ID from Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # Access is open, company, or collaborators.
    access: str = ''


setattr(ShareBoxFileInput, '__module__', 'dex_connectors.box.models')


# ShareBoxFolderInput selects a folder and desired shared link access.
@dataclass(frozen=True, slots=True)
class ShareBoxFolderInput:
    # FolderID is the decimal ID from Box Web's /folders/<ID> URL.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # Access is open, company, or collaborators.
    access: str = ''


setattr(ShareBoxFolderInput, '__module__', 'dex_connectors.box.models')


# CreateBoxFileInput uploads one new bounded file under a parent folder.
@dataclass(frozen=True, slots=True)
class CreateBoxFileInput:
    # ParentID is a decimal Box folder ID; 0 is root.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})
    # Name is the new file name, unique within the parent.
    name: str = ''
    # ContentBase64 holds the complete file bytes encoded as Base64.
    content_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentBase64'})


setattr(CreateBoxFileInput, '__module__', 'dex_connectors.box.models')


# CreatedBoxFile identifies a newly uploaded file without retaining its bytes.
@dataclass(frozen=True, slots=True)
class CreatedBoxFile:
    # FileID is the new Box file ID.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # Name is the file name.
    name: str = ''
    # SHA1 is Box's hexadecimal digest of the content.
    sha1: str = ''
    # ParentID is the destination folder ID.
    parent_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'parentId'})


setattr(CreatedBoxFile, '__module__', 'dex_connectors.box.models')


# DownloadFileInput selects one Box file by its numeric ID.
@dataclass(frozen=True, slots=True)
class DownloadFileInput:
    # FileID appears in Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(DownloadFileInput, '__module__', 'dex_connectors.box.models')


# DownloadedFile contains bounded Base64 content and its Box file ID.
@dataclass(frozen=True, slots=True)
class DownloadedFile:
    # FileID is the Box file ID requested by the Flow.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # ContentBase64 is the downloaded byte sequence encoded as Base64.
    content_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentBase64'})
    # ContentBytes is the number of decoded bytes in ContentBase64.
    content_bytes: int = _dataclass_field(default=0, metadata={'dex_json_name': 'contentBytes'})


setattr(DownloadedFile, '__module__', 'dex_connectors.box.models')


# UploadFileInput replaces an existing Box file's current content.
@dataclass(frozen=True, slots=True)
class UploadFileInput:
    # FileID appears in Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # ContentBase64 holds the complete replacement bytes.
    content_base64: str = _dataclass_field(default='', metadata={'dex_json_name': 'contentBase64'})


setattr(UploadFileInput, '__module__', 'dex_connectors.box.models')


# UploadedFile identifies the file with the requested current content.
@dataclass(frozen=True, slots=True)
class UploadedFile:
    # FileID is the existing Box file ID.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})
    # Name is the existing Box file name, preserved during replacement.
    name: str = ''
    # SHA1 is Box's hexadecimal digest of current content.
    sha1: str = ''


setattr(UploadedFile, '__module__', 'dex_connectors.box.models')


# GetFileInput selects one Box file by its decimal ID.
@dataclass(frozen=True, slots=True)
class GetFileInput:
    # FileID appears in Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(GetFileInput, '__module__', 'dex_connectors.box.models')


# BoxFile contains selected metadata for one Box file.
@dataclass(frozen=True, slots=True)
class BoxFile:
    # ID is the stable Box file ID.
    id: str = ''
    # Type is always file.
    type: str = ''
    # Name is the current file name.
    name: str = ''
    # Size is the file size in bytes.
    size: int = 0
    # SHA1 is the provider content digest when available.
    sha1: str = ''


setattr(BoxFile, '__module__', 'dex_connectors.box.models')


# GetFolderInput selects one Box folder by its decimal ID.
@dataclass(frozen=True, slots=True)
class GetFolderInput:
    # FolderID appears in Box Web's /folders/<ID> URL; 0 is the root folder.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})


setattr(GetFolderInput, '__module__', 'dex_connectors.box.models')


# BoxFolder contains selected metadata for one Box folder.
@dataclass(frozen=True, slots=True)
class BoxFolder:
    # ID is the stable Box folder ID.
    id: str = ''
    # Type is always folder.
    type: str = ''
    # Name is the current folder name.
    name: str = ''


setattr(BoxFolder, '__module__', 'dex_connectors.box.models')


# ListFolderItemsInput selects one offset page in a Box folder.
@dataclass(frozen=True, slots=True)
class ListFolderItemsInput:
    # FolderID appears in Box Web's /folders/<ID> URL; 0 is the root folder.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})
    # Limit is 1 through 1000 items; zero uses Box's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based page offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(ListFolderItemsInput, '__module__', 'dex_connectors.box.models')


# BoxItem contains selected metadata for one folder or search result.
@dataclass(frozen=True, slots=True)
class BoxItem:
    # ID is the stable Box item ID.
    id: str = ''
    # Type is file, folder, or web_link.
    type: str = ''
    # Name is the current item name.
    name: str = ''


setattr(BoxItem, '__module__', 'dex_connectors.box.models')


# BoxItemPage contains one offset page of Box items.
@dataclass(frozen=True, slots=True)
class BoxItemPage:
    # Entries are the items in this page.
    entries: tuple[BoxItem, ...] = ()
    # Limit is the provider page size.
    limit: int = 0
    # Offset is the zero-based provider page offset.
    offset: int = 0
    # TotalCount is Box's total-count bound for this listing.
    total_count: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, 'entries', _replace_nil_slices(self.entries, 1))


BoxItemPage.__annotations__['entries'] = tuple[BoxItem, ...] | None
BoxItemPage.__dataclass_fields__['entries'].type = tuple[BoxItem, ...] | None
setattr(BoxItemPage, '__module__', 'dex_connectors.box.models')


# SearchFilesInput searches accessible files by name or content.
@dataclass(frozen=True, slots=True)
class SearchFilesInput:
    # Query is Box search text; blank is invalid.
    query: str = ''
    # Limit is 1 through 200 results; zero uses Box's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based result offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchFilesInput, '__module__', 'dex_connectors.box.models')


# SearchFoldersInput searches accessible folders by name.
@dataclass(frozen=True, slots=True)
class SearchFoldersInput:
    # Query is Box search text; blank is invalid.
    query: str = ''
    # Limit is 1 through 200 results; zero uses Box's default.
    limit: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Offset is the zero-based result offset.
    offset: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})


setattr(SearchFoldersInput, '__module__', 'dex_connectors.box.models')


# DeleteFileInput selects one Box file for deletion.
@dataclass(frozen=True, slots=True)
class DeleteFileInput:
    # FileID appears in Box Web's /files/<ID> URL.
    file_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'fileId'})


setattr(DeleteFileInput, '__module__', 'dex_connectors.box.models')


# DeletedBoxItem records an item ID after Box accepts deletion.
@dataclass(frozen=True, slots=True)
class DeletedBoxItem:
    # ID is the file or folder ID accepted by Box.
    id: str = ''


setattr(DeletedBoxItem, '__module__', 'dex_connectors.box.models')


# DeleteFolderInput selects one empty Box folder for deletion.
@dataclass(frozen=True, slots=True)
class DeleteFolderInput:
    # FolderID appears in Box Web's /folders/<ID> URL; root is not deletable.
    folder_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'folderId'})


setattr(DeleteFolderInput, '__module__', 'dex_connectors.box.models')
