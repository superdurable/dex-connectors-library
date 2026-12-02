# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, COPY_FILE_DEFINITION, COPY_FOLDER_DEFINITION, CREATE_FILE_DEFINITION, CREATE_FOLDER_DEFINITION, DELETE_FILE_DEFINITION, DELETE_FOLDER_DEFINITION, DOWNLOAD_FILE_DEFINITION, GET_FILE_DEFINITION, GET_FOLDER_DEFINITION, LIST_FOLDER_ITEMS_DEFINITION, SEARCH_FILES_DEFINITION, SEARCH_FOLDERS_DEFINITION, SHARE_FILE_DEFINITION, SHARE_FOLDER_DEFINITION, UPDATE_FILE_DEFINITION, UPDATE_FOLDER_DEFINITION, UPLOAD_FILE_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import BoxFile, BoxFolder, BoxItemPage, CopyBoxFileInput, CopyBoxFolderInput, CreateBoxFileInput, CreateBoxFolderInput, CreatedBoxFile, CreatedBoxItem, DeleteFileInput, DeleteFolderInput, DeletedBoxItem, DownloadFileInput, DownloadedFile, GetFileInput, GetFolderInput, ListFolderItemsInput, SearchFilesInput, SearchFoldersInput, ShareBoxFileInput, ShareBoxFolderInput, UpdateBoxFileInput, UpdateBoxFolderInput, UpdatedBoxItem, UploadFileInput, UploadedFile

class Connection:

    __slots__ = ('_create_folder', '_copy_file', '_copy_folder', '_update_file', '_update_folder', '_share_file', '_share_folder', '_create_file', '_download_file', '_upload_file', '_get_file', '_get_folder', '_list_folder_items', '_search_files', '_search_folders', '_delete_file', '_delete_folder', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        create_folder: Mutation[CreateBoxFolderInput, CreatedBoxItem],
        copy_file: Mutation[CopyBoxFileInput, CreatedBoxItem],
        copy_folder: Mutation[CopyBoxFolderInput, CreatedBoxItem],
        update_file: Mutation[UpdateBoxFileInput, UpdatedBoxItem],
        update_folder: Mutation[UpdateBoxFolderInput, UpdatedBoxItem],
        share_file: Mutation[ShareBoxFileInput, UpdatedBoxItem],
        share_folder: Mutation[ShareBoxFolderInput, UpdatedBoxItem],
        create_file: Mutation[CreateBoxFileInput, CreatedBoxFile],
        download_file: Query[DownloadFileInput, DownloadedFile],
        upload_file: Mutation[UploadFileInput, UploadedFile],
        get_file: Query[GetFileInput, BoxFile],
        get_folder: Query[GetFolderInput, BoxFolder],
        list_folder_items: Query[ListFolderItemsInput, BoxItemPage],
        search_files: Query[SearchFilesInput, BoxItemPage],
        search_folders: Query[SearchFoldersInput, BoxItemPage],
        delete_file: Mutation[DeleteFileInput, DeletedBoxItem],
        delete_folder: Mutation[DeleteFolderInput, DeletedBoxItem],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or create_folder is None or copy_file is None or copy_folder is None or update_file is None or update_folder is None or share_file is None or share_folder is None or create_file is None or download_file is None or upload_file is None or get_file is None or get_folder is None or list_folder_items is None or search_files is None or search_folders is None or delete_file is None or delete_folder is None:
            raise ValueError("Box connection provider and operations are required")
        if create_folder.definition().operation != CREATE_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if copy_file.definition().operation != COPY_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if copy_folder.definition().operation != COPY_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if update_file.definition().operation != UPDATE_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if update_folder.definition().operation != UPDATE_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if share_file.definition().operation != SHARE_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if share_folder.definition().operation != SHARE_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if create_file.definition().operation != CREATE_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if download_file.definition().operation != DOWNLOAD_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if upload_file.definition().operation != UPLOAD_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if get_file.definition().operation != GET_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if get_folder.definition().operation != GET_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if list_folder_items.definition().operation != LIST_FOLDER_ITEMS_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if search_files.definition().operation != SEARCH_FILES_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if search_folders.definition().operation != SEARCH_FOLDERS_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if delete_file.definition().operation != DELETE_FILE_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        if delete_folder.definition().operation != DELETE_FOLDER_DEFINITION.operation:
            raise ValueError("Box connection operation identity differs")
        self.reference = reference
        self._create_folder = create_folder
        self._copy_file = copy_file
        self._copy_folder = copy_folder
        self._update_file = update_file
        self._update_folder = update_folder
        self._share_file = share_file
        self._share_folder = share_folder
        self._create_file = create_file
        self._download_file = download_file
        self._upload_file = upload_file
        self._get_file = get_file
        self._get_folder = get_folder
        self._list_folder_items = list_folder_items
        self._search_files = search_files
        self._search_folders = search_folders
        self._delete_file = delete_file
        self._delete_folder = delete_folder
        self._client = client

    def create_folder(self) -> Mutation[CreateBoxFolderInput, CreatedBoxItem]:
        return self._create_folder

    def copy_file(self) -> Mutation[CopyBoxFileInput, CreatedBoxItem]:
        return self._copy_file

    def copy_folder(self) -> Mutation[CopyBoxFolderInput, CreatedBoxItem]:
        return self._copy_folder

    def update_file(self) -> Mutation[UpdateBoxFileInput, UpdatedBoxItem]:
        return self._update_file

    def update_folder(self) -> Mutation[UpdateBoxFolderInput, UpdatedBoxItem]:
        return self._update_folder

    def share_file(self) -> Mutation[ShareBoxFileInput, UpdatedBoxItem]:
        return self._share_file

    def share_folder(self) -> Mutation[ShareBoxFolderInput, UpdatedBoxItem]:
        return self._share_folder

    def create_file(self) -> Mutation[CreateBoxFileInput, CreatedBoxFile]:
        return self._create_file

    def download_file(self) -> Query[DownloadFileInput, DownloadedFile]:
        return self._download_file

    def upload_file(self) -> Mutation[UploadFileInput, UploadedFile]:
        return self._upload_file

    def get_file(self) -> Query[GetFileInput, BoxFile]:
        return self._get_file

    def get_folder(self) -> Query[GetFolderInput, BoxFolder]:
        return self._get_folder

    def list_folder_items(self) -> Query[ListFolderItemsInput, BoxItemPage]:
        return self._list_folder_items

    def search_files(self) -> Query[SearchFilesInput, BoxItemPage]:
        return self._search_files

    def search_folders(self) -> Query[SearchFoldersInput, BoxItemPage]:
        return self._search_folders

    def delete_file(self) -> Mutation[DeleteFileInput, DeletedBoxItem]:
        return self._delete_file

    def delete_folder(self) -> Mutation[DeleteFolderInput, DeletedBoxItem]:
        return self._delete_folder

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "box.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Box connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.box.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Box client is required")
    return Connection(reference, client.create_folder(), client.copy_file(), client.copy_folder(), client.update_file(), client.update_folder(), client.share_file(), client.share_folder(), client.create_file(), client.download_file(), client.upload_file(), client.get_file(), client.get_folder(), client.list_folder_items(), client.search_files(), client.search_folders(), client.delete_file(), client.delete_folder(), client)

setattr(new_connection, '__module__', 'dex_connectors.box.connection')


def new_connection_with_operations(
    create_folder: Mutation[CreateBoxFolderInput, CreatedBoxItem],
    copy_file: Mutation[CopyBoxFileInput, CreatedBoxItem],
    copy_folder: Mutation[CopyBoxFolderInput, CreatedBoxItem],
    update_file: Mutation[UpdateBoxFileInput, UpdatedBoxItem],
    update_folder: Mutation[UpdateBoxFolderInput, UpdatedBoxItem],
    share_file: Mutation[ShareBoxFileInput, UpdatedBoxItem],
    share_folder: Mutation[ShareBoxFolderInput, UpdatedBoxItem],
    create_file: Mutation[CreateBoxFileInput, CreatedBoxFile],
    download_file: Query[DownloadFileInput, DownloadedFile],
    upload_file: Mutation[UploadFileInput, UploadedFile],
    get_file: Query[GetFileInput, BoxFile],
    get_folder: Query[GetFolderInput, BoxFolder],
    list_folder_items: Query[ListFolderItemsInput, BoxItemPage],
    search_files: Query[SearchFilesInput, BoxItemPage],
    search_folders: Query[SearchFoldersInput, BoxItemPage],
    delete_file: Mutation[DeleteFileInput, DeletedBoxItem],
    delete_folder: Mutation[DeleteFolderInput, DeletedBoxItem],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, create_folder, copy_file, copy_folder, update_file, update_folder, share_file, share_folder, create_file, download_file, upload_file, get_file, get_folder, list_folder_items, search_files, search_folders, delete_file, delete_folder)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.box.connection')


class CredentialMaterialError(ValueError):
    "Stored Box credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Box stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Box stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Box credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Box credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Box credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Box credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Box credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Box credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Box credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Box credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Box", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Box connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Box project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Box project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.box.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes", "maxDownloadBytes", "uploadBaseUrl", "maxUploadBytes"}:
        raise ValueError("Box configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Box configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Box configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Box configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxDownloadBytes" in value:
        max_download_bytes = value["maxDownloadBytes"]
        if not (type(max_download_bytes) is int):
            raise ValueError("Box configuration maxDownloadBytes has an invalid type")
        config_arguments['max_download_bytes'] = max_download_bytes
    if "uploadBaseUrl" in value:
        upload_base_url = value["uploadBaseUrl"]
        if not (isinstance(upload_base_url, str)):
            raise ValueError("Box configuration uploadBaseUrl has an invalid type")
        config_arguments['upload_base_url'] = upload_base_url
    if "maxUploadBytes" in value:
        max_upload_bytes = value["maxUploadBytes"]
        if not (type(max_upload_bytes) is int):
            raise ValueError("Box configuration maxUploadBytes has an invalid type")
        config_arguments['max_upload_bytes'] = max_upload_bytes
    return Config(**config_arguments)
