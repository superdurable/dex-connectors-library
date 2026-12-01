# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import ContinueFolderInput, DeletePathInput, DeletedPath, DownloadFileInput, DownloadedFile, EnsureFolderInput, EnsuredFolder, EntryMetadata, FolderPage, GetMetadataInput, ListFolderInput, SearchFilesInput, SearchFilesPage, TransferPathInput, UploadFileInput, UploadedFile
from .definitions import CONNECTOR_ID, CONTINUE_FOLDER_DEFINITION, COPIED, COPY_PATH_DEFINITION, CURSOR_EXPIRED, DEFECT, DELETED, DELETE_PATH_DEFINITION, DOWNLOADED, DOWNLOAD_FILE_DEFINITION, ENSURED, ENSURE_FOLDER_DEFINITION, FOUND, GET_METADATA_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FOLDER_DEFINITION, MOVED, MOVE_PATH_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_FILES_DEFINITION, TOO_LARGE, UNCERTAIN, UPLOADED, UPLOAD_FILE_DEFINITION

def list_folder_listed(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_folder_listed, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_not_found(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_folder_not_found, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_provider_rejected(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_folder_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_invalid_response(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_folder_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_defect(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_folder_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderPage]:
    return Case.retry(failure, after_seconds)

setattr(list_folder_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def list_folder_listed_default() -> Case[FolderPage]:
    return Case.branch_result(LISTED, FolderPage(entries=(EntryMetadata(id='id:example', name='example.txt', path_display='/example.txt', kind='file'),), cursor='example-cursor', has_more=False))

setattr(list_folder_listed_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_found(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_metadata_found, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_not_found(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_metadata_not_found, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_provider_rejected(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_metadata_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_invalid_response(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_metadata_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_defect(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_metadata_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_retry(failure: Failure, after_seconds: float = 0) -> Case[EntryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_metadata_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def get_metadata_found_default() -> Case[EntryMetadata]:
    return Case.branch_result(FOUND, EntryMetadata(id='id:example', name='example.txt', path_display='/example.txt', kind='file'))

setattr(get_metadata_found_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_listed(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(continue_folder_listed, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_cursor_expired(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(CURSOR_EXPIRED, value, failure)

setattr(continue_folder_cursor_expired, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_provider_rejected(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(continue_folder_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_invalid_response(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(continue_folder_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_defect(value: FolderPage, failure: Failure | None = None) -> Case[FolderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(continue_folder_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[FolderPage]:
    return Case.retry(failure, after_seconds)

setattr(continue_folder_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def continue_folder_listed_default() -> Case[FolderPage]:
    return Case.branch_result(LISTED, FolderPage(entries=(EntryMetadata(id='id:continued', name='continued.txt', path_display='/continued.txt', kind='file'),), cursor='example-cursor-2', has_more=False))

setattr(continue_folder_listed_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_downloaded(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(DOWNLOADED, value, failure)

setattr(download_file_downloaded, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_not_found(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(download_file_not_found, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_too_large(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(download_file_too_large, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_provider_rejected(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(download_file_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_invalid_response(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(download_file_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_defect(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(download_file_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_retry(failure: Failure, after_seconds: float = 0) -> Case[DownloadedFile]:
    return Case.retry(failure, after_seconds)

setattr(download_file_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def download_file_downloaded_default() -> Case[DownloadedFile]:
    return Case.branch_result(DOWNLOADED, DownloadedFile(file=EntryMetadata(id='id:example', name='example.txt', path_display='/example.txt', kind='file'), content_base64='SGVsbG8=', content_bytes=5))

setattr(download_file_downloaded_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_uploaded(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(UPLOADED, value, failure)

setattr(upload_file_uploaded, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_provider_rejected(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upload_file_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_invalid_response(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upload_file_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_defect(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upload_file_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_retry(failure: Failure, after_seconds: float = 0) -> Case[UploadedFile]:
    return Case.retry(failure, after_seconds)

setattr(upload_file_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def upload_file_uploaded_default() -> Case[UploadedFile]:
    return Case.branch_result(UPLOADED, UploadedFile(file=EntryMetadata(id='id:example', name='example.txt', path_display='/example.txt', kind='file')))

setattr(upload_file_uploaded_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_found(value: SearchFilesPage, failure: Failure | None = None) -> Case[SearchFilesPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_files_found, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_provider_rejected(value: SearchFilesPage, failure: Failure | None = None) -> Case[SearchFilesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_files_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_invalid_response(value: SearchFilesPage, failure: Failure | None = None) -> Case[SearchFilesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_files_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_defect(value: SearchFilesPage, failure: Failure | None = None) -> Case[SearchFilesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_files_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_retry(failure: Failure, after_seconds: float = 0) -> Case[SearchFilesPage]:
    return Case.retry(failure, after_seconds)

setattr(search_files_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def search_files_found_default() -> Case[SearchFilesPage]:
    return Case.branch_result(FOUND, SearchFilesPage(entries=(EntryMetadata(id='id:example', name='example.txt', path_display='/example.txt', kind='file'),), has_more=False))

setattr(search_files_found_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_ensured(value: EnsuredFolder, failure: Failure | None = None) -> Case[EnsuredFolder]:
    return Case.branch_result(ENSURED, value, failure)

setattr(ensure_folder_ensured, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_provider_rejected(value: EnsuredFolder, failure: Failure | None = None) -> Case[EnsuredFolder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(ensure_folder_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_invalid_response(value: EnsuredFolder, failure: Failure | None = None) -> Case[EnsuredFolder]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(ensure_folder_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_defect(value: EnsuredFolder, failure: Failure | None = None) -> Case[EnsuredFolder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(ensure_folder_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[EnsuredFolder]:
    return Case.retry(failure, after_seconds)

setattr(ensure_folder_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def ensure_folder_ensured_default() -> Case[EnsuredFolder]:
    return Case.branch_result(ENSURED, EnsuredFolder(path='/example'))

setattr(ensure_folder_ensured_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_deleted(value: DeletedPath, failure: Failure | None = None) -> Case[DeletedPath]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_path_deleted, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_provider_rejected(value: DeletedPath, failure: Failure | None = None) -> Case[DeletedPath]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_path_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_invalid_response(value: DeletedPath, failure: Failure | None = None) -> Case[DeletedPath]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_path_invalid_response, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_defect(value: DeletedPath, failure: Failure | None = None) -> Case[DeletedPath]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_path_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedPath]:
    return Case.retry(failure, after_seconds)

setattr(delete_path_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def delete_path_deleted_default() -> Case[DeletedPath]:
    return Case.branch_result(DELETED, DeletedPath(path='/example.txt'))

setattr(delete_path_deleted_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_copied(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(COPIED, value, failure)

setattr(copy_path_copied, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_provider_rejected(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(copy_path_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_uncertain(value: EntryMetadata, failure: Failure) -> Case[EntryMetadata]:
    return Case.uncertain(value, failure)

setattr(copy_path_uncertain, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_defect(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(copy_path_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_retry(failure: Failure, after_seconds: float = 0) -> Case[EntryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(copy_path_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def copy_path_copied_default() -> Case[EntryMetadata]:
    return Case.branch_result(COPIED, EntryMetadata(id='id:copy', name='copy.txt', path_display='/copy.txt', kind='file'))

setattr(copy_path_copied_default, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_moved(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(MOVED, value, failure)

setattr(move_path_moved, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_provider_rejected(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(move_path_provider_rejected, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_uncertain(value: EntryMetadata, failure: Failure) -> Case[EntryMetadata]:
    return Case.uncertain(value, failure)

setattr(move_path_uncertain, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_defect(value: EntryMetadata, failure: Failure | None = None) -> Case[EntryMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(move_path_defect, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_retry(failure: Failure, after_seconds: float = 0) -> Case[EntryMetadata]:
    return Case.retry(failure, after_seconds)

setattr(move_path_retry, '__module__', "dex_connectors.dropbox.dropboxmock")

def move_path_moved_default() -> Case[EntryMetadata]:
    return Case.branch_result(MOVED, EntryMetadata(id='id:example', name='moved.txt', path_display='/moved.txt', kind='file'))

setattr(move_path_moved_default, '__module__', "dex_connectors.dropbox.dropboxmock")


class Mock:

    def __init__(self, connection_name: str = "dropbox") -> None:
        self.list_folder_script: Query[ListFolderInput, FolderPage] = Query(LIST_FOLDER_DEFINITION)
        self.list_folder_script.default(list_folder_listed_default())
        self.get_metadata_script: Query[GetMetadataInput, EntryMetadata] = Query(GET_METADATA_DEFINITION)
        self.get_metadata_script.default(get_metadata_found_default())
        self.continue_folder_script: Query[ContinueFolderInput, FolderPage] = Query(CONTINUE_FOLDER_DEFINITION)
        self.continue_folder_script.default(continue_folder_listed_default())
        self.download_file_script: Query[DownloadFileInput, DownloadedFile] = Query(DOWNLOAD_FILE_DEFINITION)
        self.download_file_script.default(download_file_downloaded_default())
        self.upload_file_script: Mutation[UploadFileInput, UploadedFile] = Mutation(UPLOAD_FILE_DEFINITION)
        self.upload_file_script.default(upload_file_uploaded_default())
        self.search_files_script: Query[SearchFilesInput, SearchFilesPage] = Query(SEARCH_FILES_DEFINITION)
        self.search_files_script.default(search_files_found_default())
        self.ensure_folder_script: Mutation[EnsureFolderInput, EnsuredFolder] = Mutation(ENSURE_FOLDER_DEFINITION)
        self.ensure_folder_script.default(ensure_folder_ensured_default())
        self.delete_path_script: Mutation[DeletePathInput, DeletedPath] = Mutation(DELETE_PATH_DEFINITION)
        self.delete_path_script.default(delete_path_deleted_default())
        self.copy_path_script: Mutation[TransferPathInput, EntryMetadata] = Mutation(COPY_PATH_DEFINITION)
        self.copy_path_script.default(copy_path_copied_default())
        self.move_path_script: Mutation[TransferPathInput, EntryMetadata] = Mutation(MOVE_PATH_DEFINITION)
        self.move_path_script.default(move_path_moved_default())
        self._connection = new_connection_with_operations(
            list_folder=self.list_folder_script,
            get_metadata=self.get_metadata_script,
            continue_folder=self.continue_folder_script,
            download_file=self.download_file_script,
            upload_file=self.upload_file_script,
            search_files=self.search_files_script,
            ensure_folder=self.ensure_folder_script,
            delete_path=self.delete_path_script,
            copy_path=self.copy_path_script,
            move_path=self.move_path_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.dropbox.dropboxmock")

__all__ = [
    "Mock",
    "list_folder_listed",
    "list_folder_not_found",
    "list_folder_provider_rejected",
    "list_folder_invalid_response",
    "list_folder_defect",
    "list_folder_retry",
    "list_folder_listed_default",
    "get_metadata_found",
    "get_metadata_not_found",
    "get_metadata_provider_rejected",
    "get_metadata_invalid_response",
    "get_metadata_defect",
    "get_metadata_retry",
    "get_metadata_found_default",
    "continue_folder_listed",
    "continue_folder_cursor_expired",
    "continue_folder_provider_rejected",
    "continue_folder_invalid_response",
    "continue_folder_defect",
    "continue_folder_retry",
    "continue_folder_listed_default",
    "download_file_downloaded",
    "download_file_not_found",
    "download_file_too_large",
    "download_file_provider_rejected",
    "download_file_invalid_response",
    "download_file_defect",
    "download_file_retry",
    "download_file_downloaded_default",
    "upload_file_uploaded",
    "upload_file_provider_rejected",
    "upload_file_invalid_response",
    "upload_file_defect",
    "upload_file_retry",
    "upload_file_uploaded_default",
    "search_files_found",
    "search_files_provider_rejected",
    "search_files_invalid_response",
    "search_files_defect",
    "search_files_retry",
    "search_files_found_default",
    "ensure_folder_ensured",
    "ensure_folder_provider_rejected",
    "ensure_folder_invalid_response",
    "ensure_folder_defect",
    "ensure_folder_retry",
    "ensure_folder_ensured_default",
    "delete_path_deleted",
    "delete_path_provider_rejected",
    "delete_path_invalid_response",
    "delete_path_defect",
    "delete_path_retry",
    "delete_path_deleted_default",
    "copy_path_copied",
    "copy_path_provider_rejected",
    "copy_path_uncertain",
    "copy_path_defect",
    "copy_path_retry",
    "copy_path_copied_default",
    "move_path_moved",
    "move_path_provider_rejected",
    "move_path_uncertain",
    "move_path_defect",
    "move_path_retry",
    "move_path_moved_default",
]
