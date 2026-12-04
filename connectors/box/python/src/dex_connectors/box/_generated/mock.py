# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import BoxFile, BoxFolder, BoxItem, BoxItemPage, CopyBoxFileInput, CopyBoxFolderInput, CreateBoxFileInput, CreateBoxFolderInput, CreatedBoxFile, CreatedBoxItem, DeleteFileInput, DeleteFolderInput, DeletedBoxItem, DownloadFileInput, DownloadedFile, GetFileInput, GetFolderInput, ListFolderItemsInput, SearchFilesInput, SearchFoldersInput, ShareBoxFileInput, ShareBoxFolderInput, UpdateBoxFileInput, UpdateBoxFolderInput, UpdatedBoxItem, UploadFileInput, UploadedFile
from .definitions import CONNECTOR_ID, COPIED, COPY_FILE_DEFINITION, COPY_FOLDER_DEFINITION, CREATED, CREATE_FILE_DEFINITION, CREATE_FOLDER_DEFINITION, DEFECT, DELETED, DELETE_FILE_DEFINITION, DELETE_FOLDER_DEFINITION, DOWNLOADED, DOWNLOAD_FILE_DEFINITION, FOUND, GET_FILE_DEFINITION, GET_FOLDER_DEFINITION, INVALID_RESPONSE, LISTED, LIST_FOLDER_ITEMS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, SEARCH_FILES_DEFINITION, SEARCH_FOLDERS_DEFINITION, SHARED, SHARE_FILE_DEFINITION, SHARE_FOLDER_DEFINITION, TOO_LARGE, UNCERTAIN, UPDATED, UPDATE_FILE_DEFINITION, UPDATE_FOLDER_DEFINITION, UPLOADED, UPLOAD_FILE_DEFINITION

def create_folder_created(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_folder_created, '__module__', "dex_connectors.box.boxmock")

def create_folder_provider_rejected(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def create_folder_defect(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_folder_defect, '__module__', "dex_connectors.box.boxmock")

def create_folder_uncertain(value: CreatedBoxItem, failure: Failure) -> Case[CreatedBoxItem]:
    return Case.uncertain(value, failure)

setattr(create_folder_uncertain, '__module__', "dex_connectors.box.boxmock")

def create_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(create_folder_retry, '__module__', "dex_connectors.box.boxmock")

def create_folder_default() -> Case[CreatedBoxItem]:
    return Case.branch_result(CREATED, CreatedBoxItem(id='54321', type='folder', name='New folder', parent_id='0'))

setattr(create_folder_default, '__module__', "dex_connectors.box.boxmock")

def copy_file_copied(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(COPIED, value, failure)

setattr(copy_file_copied, '__module__', "dex_connectors.box.boxmock")

def copy_file_provider_rejected(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(copy_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def copy_file_defect(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(copy_file_defect, '__module__', "dex_connectors.box.boxmock")

def copy_file_uncertain(value: CreatedBoxItem, failure: Failure) -> Case[CreatedBoxItem]:
    return Case.uncertain(value, failure)

setattr(copy_file_uncertain, '__module__', "dex_connectors.box.boxmock")

def copy_file_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(copy_file_retry, '__module__', "dex_connectors.box.boxmock")

def copy_file_default() -> Case[CreatedBoxItem]:
    return Case.branch_result(COPIED, CreatedBoxItem(id='67890', type='file', name='Copy.txt', parent_id='0'))

setattr(copy_file_default, '__module__', "dex_connectors.box.boxmock")

def copy_folder_copied(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(COPIED, value, failure)

setattr(copy_folder_copied, '__module__', "dex_connectors.box.boxmock")

def copy_folder_provider_rejected(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(copy_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def copy_folder_defect(value: CreatedBoxItem, failure: Failure | None = None) -> Case[CreatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(copy_folder_defect, '__module__', "dex_connectors.box.boxmock")

def copy_folder_uncertain(value: CreatedBoxItem, failure: Failure) -> Case[CreatedBoxItem]:
    return Case.uncertain(value, failure)

setattr(copy_folder_uncertain, '__module__', "dex_connectors.box.boxmock")

def copy_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(copy_folder_retry, '__module__', "dex_connectors.box.boxmock")

def copy_folder_default() -> Case[CreatedBoxItem]:
    return Case.branch_result(COPIED, CreatedBoxItem(id='67891', type='folder', name='Copy folder', parent_id='0'))

setattr(copy_folder_default, '__module__', "dex_connectors.box.boxmock")

def update_file_updated(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_file_updated, '__module__', "dex_connectors.box.boxmock")

def update_file_not_found(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_file_not_found, '__module__', "dex_connectors.box.boxmock")

def update_file_provider_rejected(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def update_file_invalid_response(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def update_file_defect(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_file_defect, '__module__', "dex_connectors.box.boxmock")

def update_file_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(update_file_retry, '__module__', "dex_connectors.box.boxmock")

def update_file_default() -> Case[UpdatedBoxItem]:
    return Case.branch_result(UPDATED, UpdatedBoxItem(id='12345', type='file', name='renamed.txt', parent_id='0'))

setattr(update_file_default, '__module__', "dex_connectors.box.boxmock")

def update_folder_updated(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_folder_updated, '__module__', "dex_connectors.box.boxmock")

def update_folder_not_found(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_folder_not_found, '__module__', "dex_connectors.box.boxmock")

def update_folder_provider_rejected(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def update_folder_invalid_response(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_folder_invalid_response, '__module__', "dex_connectors.box.boxmock")

def update_folder_defect(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_folder_defect, '__module__', "dex_connectors.box.boxmock")

def update_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(update_folder_retry, '__module__', "dex_connectors.box.boxmock")

def update_folder_default() -> Case[UpdatedBoxItem]:
    return Case.branch_result(UPDATED, UpdatedBoxItem(id='54321', type='folder', name='Renamed', parent_id='0'))

setattr(update_folder_default, '__module__', "dex_connectors.box.boxmock")

def share_file_shared(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(SHARED, value, failure)

setattr(share_file_shared, '__module__', "dex_connectors.box.boxmock")

def share_file_not_found(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(share_file_not_found, '__module__', "dex_connectors.box.boxmock")

def share_file_provider_rejected(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(share_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def share_file_invalid_response(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(share_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def share_file_defect(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(share_file_defect, '__module__', "dex_connectors.box.boxmock")

def share_file_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(share_file_retry, '__module__', "dex_connectors.box.boxmock")

def share_file_default() -> Case[UpdatedBoxItem]:
    return Case.branch_result(SHARED, UpdatedBoxItem(id='12345', type='file', name='report.txt', parent_id='0'))

setattr(share_file_default, '__module__', "dex_connectors.box.boxmock")

def share_folder_shared(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(SHARED, value, failure)

setattr(share_folder_shared, '__module__', "dex_connectors.box.boxmock")

def share_folder_not_found(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(share_folder_not_found, '__module__', "dex_connectors.box.boxmock")

def share_folder_provider_rejected(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(share_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def share_folder_invalid_response(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(share_folder_invalid_response, '__module__', "dex_connectors.box.boxmock")

def share_folder_defect(value: UpdatedBoxItem, failure: Failure | None = None) -> Case[UpdatedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(share_folder_defect, '__module__', "dex_connectors.box.boxmock")

def share_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[UpdatedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(share_folder_retry, '__module__', "dex_connectors.box.boxmock")

def share_folder_default() -> Case[UpdatedBoxItem]:
    return Case.branch_result(SHARED, UpdatedBoxItem(id='54321', type='folder', name='Reports', parent_id='0'))

setattr(share_folder_default, '__module__', "dex_connectors.box.boxmock")

def create_file_created(value: CreatedBoxFile, failure: Failure | None = None) -> Case[CreatedBoxFile]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_file_created, '__module__', "dex_connectors.box.boxmock")

def create_file_provider_rejected(value: CreatedBoxFile, failure: Failure | None = None) -> Case[CreatedBoxFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def create_file_defect(value: CreatedBoxFile, failure: Failure | None = None) -> Case[CreatedBoxFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_file_defect, '__module__', "dex_connectors.box.boxmock")

def create_file_uncertain(value: CreatedBoxFile, failure: Failure) -> Case[CreatedBoxFile]:
    return Case.uncertain(value, failure)

setattr(create_file_uncertain, '__module__', "dex_connectors.box.boxmock")

def create_file_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedBoxFile]:
    return Case.retry(failure, after_seconds)

setattr(create_file_retry, '__module__', "dex_connectors.box.boxmock")

def create_file_default() -> Case[CreatedBoxFile]:
    return Case.branch_result(CREATED, CreatedBoxFile(file_id='12345', name='report.txt', sha1='F7FF9E8B7BB2E09B70935A5D785E0CC5D9D0ABF0', parent_id='0'))

setattr(create_file_default, '__module__', "dex_connectors.box.boxmock")

def download_file_downloaded(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(DOWNLOADED, value, failure)

setattr(download_file_downloaded, '__module__', "dex_connectors.box.boxmock")

def download_file_not_found(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(download_file_not_found, '__module__', "dex_connectors.box.boxmock")

def download_file_too_large(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(TOO_LARGE, value, failure)

setattr(download_file_too_large, '__module__', "dex_connectors.box.boxmock")

def download_file_provider_rejected(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(download_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def download_file_invalid_response(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(download_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def download_file_defect(value: DownloadedFile, failure: Failure | None = None) -> Case[DownloadedFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(download_file_defect, '__module__', "dex_connectors.box.boxmock")

def download_file_retry(failure: Failure, after_seconds: float = 0) -> Case[DownloadedFile]:
    return Case.retry(failure, after_seconds)

setattr(download_file_retry, '__module__', "dex_connectors.box.boxmock")

def download_file_downloaded_default() -> Case[DownloadedFile]:
    return Case.branch_result(DOWNLOADED, DownloadedFile(file_id='12345', content_base64='SGVsbG8=', content_bytes=5))

setattr(download_file_downloaded_default, '__module__', "dex_connectors.box.boxmock")

def upload_file_uploaded(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(UPLOADED, value, failure)

setattr(upload_file_uploaded, '__module__', "dex_connectors.box.boxmock")

def upload_file_not_found(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(upload_file_not_found, '__module__', "dex_connectors.box.boxmock")

def upload_file_provider_rejected(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(upload_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def upload_file_invalid_response(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(upload_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def upload_file_defect(value: UploadedFile, failure: Failure | None = None) -> Case[UploadedFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(upload_file_defect, '__module__', "dex_connectors.box.boxmock")

def upload_file_retry(failure: Failure, after_seconds: float = 0) -> Case[UploadedFile]:
    return Case.retry(failure, after_seconds)

setattr(upload_file_retry, '__module__', "dex_connectors.box.boxmock")

def upload_file_uploaded_default() -> Case[UploadedFile]:
    return Case.branch_result(UPLOADED, UploadedFile(file_id='12345', name='example.txt', sha1='F7FF9E8B7BB2E09B70935A5D785E0CC5D9D0ABF0'))

setattr(upload_file_uploaded_default, '__module__', "dex_connectors.box.boxmock")

def get_file_found(value: BoxFile, failure: Failure | None = None) -> Case[BoxFile]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_file_found, '__module__', "dex_connectors.box.boxmock")

def get_file_not_found(value: BoxFile, failure: Failure | None = None) -> Case[BoxFile]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_file_not_found, '__module__', "dex_connectors.box.boxmock")

def get_file_provider_rejected(value: BoxFile, failure: Failure | None = None) -> Case[BoxFile]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def get_file_invalid_response(value: BoxFile, failure: Failure | None = None) -> Case[BoxFile]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def get_file_defect(value: BoxFile, failure: Failure | None = None) -> Case[BoxFile]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_file_defect, '__module__', "dex_connectors.box.boxmock")

def get_file_retry(failure: Failure, after_seconds: float = 0) -> Case[BoxFile]:
    return Case.retry(failure, after_seconds)

setattr(get_file_retry, '__module__', "dex_connectors.box.boxmock")

def get_file_default() -> Case[BoxFile]:
    return Case.branch_result(FOUND, BoxFile(id='12345', type='file', name='example.txt'))

setattr(get_file_default, '__module__', "dex_connectors.box.boxmock")

def get_folder_found(value: BoxFolder, failure: Failure | None = None) -> Case[BoxFolder]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_folder_found, '__module__', "dex_connectors.box.boxmock")

def get_folder_not_found(value: BoxFolder, failure: Failure | None = None) -> Case[BoxFolder]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_folder_not_found, '__module__', "dex_connectors.box.boxmock")

def get_folder_provider_rejected(value: BoxFolder, failure: Failure | None = None) -> Case[BoxFolder]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def get_folder_invalid_response(value: BoxFolder, failure: Failure | None = None) -> Case[BoxFolder]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_folder_invalid_response, '__module__', "dex_connectors.box.boxmock")

def get_folder_defect(value: BoxFolder, failure: Failure | None = None) -> Case[BoxFolder]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_folder_defect, '__module__', "dex_connectors.box.boxmock")

def get_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[BoxFolder]:
    return Case.retry(failure, after_seconds)

setattr(get_folder_retry, '__module__', "dex_connectors.box.boxmock")

def get_folder_default() -> Case[BoxFolder]:
    return Case.branch_result(FOUND, BoxFolder(id='54321', type='folder', name='Documents'))

setattr(get_folder_default, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_listed(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_folder_items_listed, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_not_found(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_folder_items_not_found, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_provider_rejected(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_folder_items_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_invalid_response(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_folder_items_invalid_response, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_defect(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_folder_items_defect, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_retry(failure: Failure, after_seconds: float = 0) -> Case[BoxItemPage]:
    return Case.retry(failure, after_seconds)

setattr(list_folder_items_retry, '__module__', "dex_connectors.box.boxmock")

def list_folder_items_default() -> Case[BoxItemPage]:
    return Case.branch_result(LISTED, BoxItemPage(entries=(BoxItem(id='12345', type='file', name='example.txt'),), limit=100, offset=0, total_count=1))

setattr(list_folder_items_default, '__module__', "dex_connectors.box.boxmock")

def search_files_found(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_files_found, '__module__', "dex_connectors.box.boxmock")

def search_files_provider_rejected(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_files_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def search_files_invalid_response(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_files_invalid_response, '__module__', "dex_connectors.box.boxmock")

def search_files_defect(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_files_defect, '__module__', "dex_connectors.box.boxmock")

def search_files_retry(failure: Failure, after_seconds: float = 0) -> Case[BoxItemPage]:
    return Case.retry(failure, after_seconds)

setattr(search_files_retry, '__module__', "dex_connectors.box.boxmock")

def search_files_default() -> Case[BoxItemPage]:
    return Case.branch_result(FOUND, BoxItemPage(entries=(BoxItem(id='12345', type='file', name='example.txt'),), limit=30, offset=0, total_count=1))

setattr(search_files_default, '__module__', "dex_connectors.box.boxmock")

def search_folders_found(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_folders_found, '__module__', "dex_connectors.box.boxmock")

def search_folders_provider_rejected(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_folders_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def search_folders_invalid_response(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_folders_invalid_response, '__module__', "dex_connectors.box.boxmock")

def search_folders_defect(value: BoxItemPage, failure: Failure | None = None) -> Case[BoxItemPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_folders_defect, '__module__', "dex_connectors.box.boxmock")

def search_folders_retry(failure: Failure, after_seconds: float = 0) -> Case[BoxItemPage]:
    return Case.retry(failure, after_seconds)

setattr(search_folders_retry, '__module__', "dex_connectors.box.boxmock")

def search_folders_default() -> Case[BoxItemPage]:
    return Case.branch_result(FOUND, BoxItemPage(entries=(BoxItem(id='54321', type='folder', name='Documents'),), limit=30, offset=0, total_count=1))

setattr(search_folders_default, '__module__', "dex_connectors.box.boxmock")

def delete_file_deleted(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_file_deleted, '__module__', "dex_connectors.box.boxmock")

def delete_file_not_found(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_file_not_found, '__module__', "dex_connectors.box.boxmock")

def delete_file_provider_rejected(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_file_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def delete_file_invalid_response(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_file_invalid_response, '__module__', "dex_connectors.box.boxmock")

def delete_file_defect(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_file_defect, '__module__', "dex_connectors.box.boxmock")

def delete_file_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(delete_file_retry, '__module__', "dex_connectors.box.boxmock")

def delete_file_default() -> Case[DeletedBoxItem]:
    return Case.branch_result(DELETED, DeletedBoxItem(id='12345'))

setattr(delete_file_default, '__module__', "dex_connectors.box.boxmock")

def delete_folder_deleted(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_folder_deleted, '__module__', "dex_connectors.box.boxmock")

def delete_folder_not_found(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_folder_not_found, '__module__', "dex_connectors.box.boxmock")

def delete_folder_provider_rejected(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_folder_provider_rejected, '__module__', "dex_connectors.box.boxmock")

def delete_folder_invalid_response(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_folder_invalid_response, '__module__', "dex_connectors.box.boxmock")

def delete_folder_defect(value: DeletedBoxItem, failure: Failure | None = None) -> Case[DeletedBoxItem]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_folder_defect, '__module__', "dex_connectors.box.boxmock")

def delete_folder_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedBoxItem]:
    return Case.retry(failure, after_seconds)

setattr(delete_folder_retry, '__module__', "dex_connectors.box.boxmock")

def delete_folder_default() -> Case[DeletedBoxItem]:
    return Case.branch_result(DELETED, DeletedBoxItem(id='54321'))

setattr(delete_folder_default, '__module__', "dex_connectors.box.boxmock")


class Mock:

    def __init__(self, connection_name: str = "box") -> None:
        self.create_folder_script: Mutation[CreateBoxFolderInput, CreatedBoxItem] = Mutation(CREATE_FOLDER_DEFINITION)
        self.create_folder_script.default(create_folder_default())
        self.copy_file_script: Mutation[CopyBoxFileInput, CreatedBoxItem] = Mutation(COPY_FILE_DEFINITION)
        self.copy_file_script.default(copy_file_default())
        self.copy_folder_script: Mutation[CopyBoxFolderInput, CreatedBoxItem] = Mutation(COPY_FOLDER_DEFINITION)
        self.copy_folder_script.default(copy_folder_default())
        self.update_file_script: Mutation[UpdateBoxFileInput, UpdatedBoxItem] = Mutation(UPDATE_FILE_DEFINITION)
        self.update_file_script.default(update_file_default())
        self.update_folder_script: Mutation[UpdateBoxFolderInput, UpdatedBoxItem] = Mutation(UPDATE_FOLDER_DEFINITION)
        self.update_folder_script.default(update_folder_default())
        self.share_file_script: Mutation[ShareBoxFileInput, UpdatedBoxItem] = Mutation(SHARE_FILE_DEFINITION)
        self.share_file_script.default(share_file_default())
        self.share_folder_script: Mutation[ShareBoxFolderInput, UpdatedBoxItem] = Mutation(SHARE_FOLDER_DEFINITION)
        self.share_folder_script.default(share_folder_default())
        self.create_file_script: Mutation[CreateBoxFileInput, CreatedBoxFile] = Mutation(CREATE_FILE_DEFINITION)
        self.create_file_script.default(create_file_default())
        self.download_file_script: Query[DownloadFileInput, DownloadedFile] = Query(DOWNLOAD_FILE_DEFINITION)
        self.download_file_script.default(download_file_downloaded_default())
        self.upload_file_script: Mutation[UploadFileInput, UploadedFile] = Mutation(UPLOAD_FILE_DEFINITION)
        self.upload_file_script.default(upload_file_uploaded_default())
        self.get_file_script: Query[GetFileInput, BoxFile] = Query(GET_FILE_DEFINITION)
        self.get_file_script.default(get_file_default())
        self.get_folder_script: Query[GetFolderInput, BoxFolder] = Query(GET_FOLDER_DEFINITION)
        self.get_folder_script.default(get_folder_default())
        self.list_folder_items_script: Query[ListFolderItemsInput, BoxItemPage] = Query(LIST_FOLDER_ITEMS_DEFINITION)
        self.list_folder_items_script.default(list_folder_items_default())
        self.search_files_script: Query[SearchFilesInput, BoxItemPage] = Query(SEARCH_FILES_DEFINITION)
        self.search_files_script.default(search_files_default())
        self.search_folders_script: Query[SearchFoldersInput, BoxItemPage] = Query(SEARCH_FOLDERS_DEFINITION)
        self.search_folders_script.default(search_folders_default())
        self.delete_file_script: Mutation[DeleteFileInput, DeletedBoxItem] = Mutation(DELETE_FILE_DEFINITION)
        self.delete_file_script.default(delete_file_default())
        self.delete_folder_script: Mutation[DeleteFolderInput, DeletedBoxItem] = Mutation(DELETE_FOLDER_DEFINITION)
        self.delete_folder_script.default(delete_folder_default())
        self._connection = new_connection_with_operations(
            create_folder=self.create_folder_script,
            copy_file=self.copy_file_script,
            copy_folder=self.copy_folder_script,
            update_file=self.update_file_script,
            update_folder=self.update_folder_script,
            share_file=self.share_file_script,
            share_folder=self.share_folder_script,
            create_file=self.create_file_script,
            download_file=self.download_file_script,
            upload_file=self.upload_file_script,
            get_file=self.get_file_script,
            get_folder=self.get_folder_script,
            list_folder_items=self.list_folder_items_script,
            search_files=self.search_files_script,
            search_folders=self.search_folders_script,
            delete_file=self.delete_file_script,
            delete_folder=self.delete_folder_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.box.boxmock")

__all__ = [
    "Mock",
    "create_folder_created",
    "create_folder_provider_rejected",
    "create_folder_defect",
    "create_folder_uncertain",
    "create_folder_retry",
    "create_folder_default",
    "copy_file_copied",
    "copy_file_provider_rejected",
    "copy_file_defect",
    "copy_file_uncertain",
    "copy_file_retry",
    "copy_file_default",
    "copy_folder_copied",
    "copy_folder_provider_rejected",
    "copy_folder_defect",
    "copy_folder_uncertain",
    "copy_folder_retry",
    "copy_folder_default",
    "update_file_updated",
    "update_file_not_found",
    "update_file_provider_rejected",
    "update_file_invalid_response",
    "update_file_defect",
    "update_file_retry",
    "update_file_default",
    "update_folder_updated",
    "update_folder_not_found",
    "update_folder_provider_rejected",
    "update_folder_invalid_response",
    "update_folder_defect",
    "update_folder_retry",
    "update_folder_default",
    "share_file_shared",
    "share_file_not_found",
    "share_file_provider_rejected",
    "share_file_invalid_response",
    "share_file_defect",
    "share_file_retry",
    "share_file_default",
    "share_folder_shared",
    "share_folder_not_found",
    "share_folder_provider_rejected",
    "share_folder_invalid_response",
    "share_folder_defect",
    "share_folder_retry",
    "share_folder_default",
    "create_file_created",
    "create_file_provider_rejected",
    "create_file_defect",
    "create_file_uncertain",
    "create_file_retry",
    "create_file_default",
    "download_file_downloaded",
    "download_file_not_found",
    "download_file_too_large",
    "download_file_provider_rejected",
    "download_file_invalid_response",
    "download_file_defect",
    "download_file_retry",
    "download_file_downloaded_default",
    "upload_file_uploaded",
    "upload_file_not_found",
    "upload_file_provider_rejected",
    "upload_file_invalid_response",
    "upload_file_defect",
    "upload_file_retry",
    "upload_file_uploaded_default",
    "get_file_found",
    "get_file_not_found",
    "get_file_provider_rejected",
    "get_file_invalid_response",
    "get_file_defect",
    "get_file_retry",
    "get_file_default",
    "get_folder_found",
    "get_folder_not_found",
    "get_folder_provider_rejected",
    "get_folder_invalid_response",
    "get_folder_defect",
    "get_folder_retry",
    "get_folder_default",
    "list_folder_items_listed",
    "list_folder_items_not_found",
    "list_folder_items_provider_rejected",
    "list_folder_items_invalid_response",
    "list_folder_items_defect",
    "list_folder_items_retry",
    "list_folder_items_default",
    "search_files_found",
    "search_files_provider_rejected",
    "search_files_invalid_response",
    "search_files_defect",
    "search_files_retry",
    "search_files_default",
    "search_folders_found",
    "search_folders_provider_rejected",
    "search_folders_invalid_response",
    "search_folders_defect",
    "search_folders_retry",
    "search_folders_default",
    "delete_file_deleted",
    "delete_file_not_found",
    "delete_file_provider_rejected",
    "delete_file_invalid_response",
    "delete_file_defect",
    "delete_file_retry",
    "delete_file_default",
    "delete_folder_deleted",
    "delete_folder_not_found",
    "delete_folder_provider_rejected",
    "delete_folder_invalid_response",
    "delete_folder_defect",
    "delete_folder_retry",
    "delete_folder_default",
]
