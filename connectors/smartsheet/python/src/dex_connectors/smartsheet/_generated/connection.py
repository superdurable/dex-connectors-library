# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, ADD_COLUMN_DEFINITION, ADD_ROW_DEFINITION, CREATE_FOLDER_IN_FOLDER_DEFINITION, CREATE_FOLDER_IN_WORKSPACE_DEFINITION, CREATE_SHEET_IN_FOLDER_DEFINITION, CREATE_SHEET_IN_WORKSPACE_DEFINITION, CREATE_WORKSPACE_DEFINITION, DELETE_COLUMN_DEFINITION, DELETE_FOLDER_DEFINITION, DELETE_ROW_DEFINITION, DELETE_SHEET_DEFINITION, DELETE_WORKSPACE_DEFINITION, GET_COLUMN_DEFINITION, GET_FOLDER_DEFINITION, GET_ROW_DEFINITION, GET_SHEET_DEFINITION, GET_WORKSPACE_DEFINITION, LIST_COLUMNS_DEFINITION, LIST_SHEETS_DEFINITION, LIST_WORKSPACES_DEFINITION, UPDATE_COLUMN_DEFINITION, UPDATE_FOLDER_DEFINITION, UPDATE_ROW_DEFINITION, UPDATE_SHEET_DEFINITION, UPDATE_WORKSPACE_DEFINITION
from ..models import AddColumnInput, AddRowInput, ColumnPage, ColumnSummary, CreateFolderInFolderInput, CreateFolderInWorkspaceInput, CreateSheetInFolderInput, CreateSheetInWorkspaceInput, CreateWorkspaceInput, DeleteColumnInput, DeleteColumnOutput, DeleteFolderInput, DeleteFolderOutput, DeleteRowInput, DeleteRowOutput, DeleteSheetInput, DeleteSheetOutput, DeleteWorkspaceInput, DeleteWorkspaceOutput, FolderSummary, GetColumnInput, GetFolderInput, GetRowInput, GetSheetInput, GetWorkspaceInput, ListColumnsInput, ListSheetsInput, ListWorkspacesInput, Sheet, SheetPage, SheetRow, SheetSummary, UpdateColumnInput, UpdateFolderInput, UpdateRowInput, UpdateSheetInput, UpdateWorkspaceInput, WorkspacePage, WorkspaceSummary

class Connection:

    __slots__ = ('_list_sheets', '_get_sheet', '_get_row', '_add_row', '_update_row', '_delete_row', '_create_sheet_in_workspace', '_create_sheet_in_folder', '_update_sheet', '_delete_sheet', '_list_columns', '_get_column', '_add_column', '_update_column', '_delete_column', '_get_folder', '_create_folder_in_workspace', '_create_folder_in_folder', '_update_folder', '_delete_folder', '_list_workspaces', '_get_workspace', '_create_workspace', '_update_workspace', '_delete_workspace', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_sheets: Query[ListSheetsInput, SheetPage],
        get_sheet: Query[GetSheetInput, Sheet],
        get_row: Query[GetRowInput, SheetRow],
        add_row: Mutation[AddRowInput, SheetRow],
        update_row: Mutation[UpdateRowInput, SheetRow],
        delete_row: Mutation[DeleteRowInput, DeleteRowOutput],
        create_sheet_in_workspace: Mutation[CreateSheetInWorkspaceInput, SheetSummary],
        create_sheet_in_folder: Mutation[CreateSheetInFolderInput, SheetSummary],
        update_sheet: Mutation[UpdateSheetInput, SheetSummary],
        delete_sheet: Mutation[DeleteSheetInput, DeleteSheetOutput],
        list_columns: Query[ListColumnsInput, ColumnPage],
        get_column: Query[GetColumnInput, ColumnSummary],
        add_column: Mutation[AddColumnInput, ColumnSummary],
        update_column: Mutation[UpdateColumnInput, ColumnSummary],
        delete_column: Mutation[DeleteColumnInput, DeleteColumnOutput],
        get_folder: Query[GetFolderInput, FolderSummary],
        create_folder_in_workspace: Mutation[CreateFolderInWorkspaceInput, FolderSummary],
        create_folder_in_folder: Mutation[CreateFolderInFolderInput, FolderSummary],
        update_folder: Mutation[UpdateFolderInput, FolderSummary],
        delete_folder: Mutation[DeleteFolderInput, DeleteFolderOutput],
        list_workspaces: Query[ListWorkspacesInput, WorkspacePage],
        get_workspace: Query[GetWorkspaceInput, WorkspaceSummary],
        create_workspace: Mutation[CreateWorkspaceInput, WorkspaceSummary],
        update_workspace: Mutation[UpdateWorkspaceInput, WorkspaceSummary],
        delete_workspace: Mutation[DeleteWorkspaceInput, DeleteWorkspaceOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_sheets is None or get_sheet is None or get_row is None or add_row is None or update_row is None or delete_row is None or create_sheet_in_workspace is None or create_sheet_in_folder is None or update_sheet is None or delete_sheet is None or list_columns is None or get_column is None or add_column is None or update_column is None or delete_column is None or get_folder is None or create_folder_in_workspace is None or create_folder_in_folder is None or update_folder is None or delete_folder is None or list_workspaces is None or get_workspace is None or create_workspace is None or update_workspace is None or delete_workspace is None:
            raise ValueError("Smartsheet connection provider and operations are required")
        if list_sheets.definition().operation != LIST_SHEETS_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if get_sheet.definition().operation != GET_SHEET_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if get_row.definition().operation != GET_ROW_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if add_row.definition().operation != ADD_ROW_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if update_row.definition().operation != UPDATE_ROW_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if delete_row.definition().operation != DELETE_ROW_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if create_sheet_in_workspace.definition().operation != CREATE_SHEET_IN_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if create_sheet_in_folder.definition().operation != CREATE_SHEET_IN_FOLDER_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if update_sheet.definition().operation != UPDATE_SHEET_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if delete_sheet.definition().operation != DELETE_SHEET_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if list_columns.definition().operation != LIST_COLUMNS_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if get_column.definition().operation != GET_COLUMN_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if add_column.definition().operation != ADD_COLUMN_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if update_column.definition().operation != UPDATE_COLUMN_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if delete_column.definition().operation != DELETE_COLUMN_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if get_folder.definition().operation != GET_FOLDER_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if create_folder_in_workspace.definition().operation != CREATE_FOLDER_IN_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if create_folder_in_folder.definition().operation != CREATE_FOLDER_IN_FOLDER_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if update_folder.definition().operation != UPDATE_FOLDER_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if delete_folder.definition().operation != DELETE_FOLDER_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if list_workspaces.definition().operation != LIST_WORKSPACES_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if get_workspace.definition().operation != GET_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if create_workspace.definition().operation != CREATE_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if update_workspace.definition().operation != UPDATE_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        if delete_workspace.definition().operation != DELETE_WORKSPACE_DEFINITION.operation:
            raise ValueError("Smartsheet connection operation identity differs")
        self.reference = reference
        self._list_sheets = list_sheets
        self._get_sheet = get_sheet
        self._get_row = get_row
        self._add_row = add_row
        self._update_row = update_row
        self._delete_row = delete_row
        self._create_sheet_in_workspace = create_sheet_in_workspace
        self._create_sheet_in_folder = create_sheet_in_folder
        self._update_sheet = update_sheet
        self._delete_sheet = delete_sheet
        self._list_columns = list_columns
        self._get_column = get_column
        self._add_column = add_column
        self._update_column = update_column
        self._delete_column = delete_column
        self._get_folder = get_folder
        self._create_folder_in_workspace = create_folder_in_workspace
        self._create_folder_in_folder = create_folder_in_folder
        self._update_folder = update_folder
        self._delete_folder = delete_folder
        self._list_workspaces = list_workspaces
        self._get_workspace = get_workspace
        self._create_workspace = create_workspace
        self._update_workspace = update_workspace
        self._delete_workspace = delete_workspace
        self._client = client

    def list_sheets(self) -> Query[ListSheetsInput, SheetPage]:
        return self._list_sheets

    def get_sheet(self) -> Query[GetSheetInput, Sheet]:
        return self._get_sheet

    def get_row(self) -> Query[GetRowInput, SheetRow]:
        return self._get_row

    def add_row(self) -> Mutation[AddRowInput, SheetRow]:
        return self._add_row

    def update_row(self) -> Mutation[UpdateRowInput, SheetRow]:
        return self._update_row

    def delete_row(self) -> Mutation[DeleteRowInput, DeleteRowOutput]:
        return self._delete_row

    def create_sheet_in_workspace(self) -> Mutation[CreateSheetInWorkspaceInput, SheetSummary]:
        return self._create_sheet_in_workspace

    def create_sheet_in_folder(self) -> Mutation[CreateSheetInFolderInput, SheetSummary]:
        return self._create_sheet_in_folder

    def update_sheet(self) -> Mutation[UpdateSheetInput, SheetSummary]:
        return self._update_sheet

    def delete_sheet(self) -> Mutation[DeleteSheetInput, DeleteSheetOutput]:
        return self._delete_sheet

    def list_columns(self) -> Query[ListColumnsInput, ColumnPage]:
        return self._list_columns

    def get_column(self) -> Query[GetColumnInput, ColumnSummary]:
        return self._get_column

    def add_column(self) -> Mutation[AddColumnInput, ColumnSummary]:
        return self._add_column

    def update_column(self) -> Mutation[UpdateColumnInput, ColumnSummary]:
        return self._update_column

    def delete_column(self) -> Mutation[DeleteColumnInput, DeleteColumnOutput]:
        return self._delete_column

    def get_folder(self) -> Query[GetFolderInput, FolderSummary]:
        return self._get_folder

    def create_folder_in_workspace(self) -> Mutation[CreateFolderInWorkspaceInput, FolderSummary]:
        return self._create_folder_in_workspace

    def create_folder_in_folder(self) -> Mutation[CreateFolderInFolderInput, FolderSummary]:
        return self._create_folder_in_folder

    def update_folder(self) -> Mutation[UpdateFolderInput, FolderSummary]:
        return self._update_folder

    def delete_folder(self) -> Mutation[DeleteFolderInput, DeleteFolderOutput]:
        return self._delete_folder

    def list_workspaces(self) -> Query[ListWorkspacesInput, WorkspacePage]:
        return self._list_workspaces

    def get_workspace(self) -> Query[GetWorkspaceInput, WorkspaceSummary]:
        return self._get_workspace

    def create_workspace(self) -> Mutation[CreateWorkspaceInput, WorkspaceSummary]:
        return self._create_workspace

    def update_workspace(self) -> Mutation[UpdateWorkspaceInput, WorkspaceSummary]:
        return self._update_workspace

    def delete_workspace(self) -> Mutation[DeleteWorkspaceInput, DeleteWorkspaceOutput]:
        return self._delete_workspace

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "smartsheet.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Smartsheet connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.smartsheet.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Smartsheet client is required")
    return Connection(reference, client.list_sheets(), client.get_sheet(), client.get_row(), client.add_row(), client.update_row(), client.delete_row(), client.create_sheet_in_workspace(), client.create_sheet_in_folder(), client.update_sheet(), client.delete_sheet(), client.list_columns(), client.get_column(), client.add_column(), client.update_column(), client.delete_column(), client.get_folder(), client.create_folder_in_workspace(), client.create_folder_in_folder(), client.update_folder(), client.delete_folder(), client.list_workspaces(), client.get_workspace(), client.create_workspace(), client.update_workspace(), client.delete_workspace(), client)

setattr(new_connection, '__module__', 'dex_connectors.smartsheet.connection')


def new_connection_with_operations(
    list_sheets: Query[ListSheetsInput, SheetPage],
    get_sheet: Query[GetSheetInput, Sheet],
    get_row: Query[GetRowInput, SheetRow],
    add_row: Mutation[AddRowInput, SheetRow],
    update_row: Mutation[UpdateRowInput, SheetRow],
    delete_row: Mutation[DeleteRowInput, DeleteRowOutput],
    create_sheet_in_workspace: Mutation[CreateSheetInWorkspaceInput, SheetSummary],
    create_sheet_in_folder: Mutation[CreateSheetInFolderInput, SheetSummary],
    update_sheet: Mutation[UpdateSheetInput, SheetSummary],
    delete_sheet: Mutation[DeleteSheetInput, DeleteSheetOutput],
    list_columns: Query[ListColumnsInput, ColumnPage],
    get_column: Query[GetColumnInput, ColumnSummary],
    add_column: Mutation[AddColumnInput, ColumnSummary],
    update_column: Mutation[UpdateColumnInput, ColumnSummary],
    delete_column: Mutation[DeleteColumnInput, DeleteColumnOutput],
    get_folder: Query[GetFolderInput, FolderSummary],
    create_folder_in_workspace: Mutation[CreateFolderInWorkspaceInput, FolderSummary],
    create_folder_in_folder: Mutation[CreateFolderInFolderInput, FolderSummary],
    update_folder: Mutation[UpdateFolderInput, FolderSummary],
    delete_folder: Mutation[DeleteFolderInput, DeleteFolderOutput],
    list_workspaces: Query[ListWorkspacesInput, WorkspacePage],
    get_workspace: Query[GetWorkspaceInput, WorkspaceSummary],
    create_workspace: Mutation[CreateWorkspaceInput, WorkspaceSummary],
    update_workspace: Mutation[UpdateWorkspaceInput, WorkspaceSummary],
    delete_workspace: Mutation[DeleteWorkspaceInput, DeleteWorkspaceOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_sheets, get_sheet, get_row, add_row, update_row, delete_row, create_sheet_in_workspace, create_sheet_in_folder, update_sheet, delete_sheet, list_columns, get_column, add_column, update_column, delete_column, get_folder, create_folder_in_workspace, create_folder_in_folder, update_folder, delete_folder, list_workspaces, get_workspace, create_workspace, update_workspace, delete_workspace)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.smartsheet.connection')


class CredentialMaterialError(ValueError):
    "Stored Smartsheet credential material fails the connector credential checks, so no retry can succeed."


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


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("Smartsheet stored credential does not match the connector credential fields")
        if set(material) - set(('api_key',)):
            raise CredentialMaterialError("Smartsheet stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Smartsheet credential api_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Smartsheet credential api_key is required")
        return Credentials(SecretString(api_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Smartsheet connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Smartsheet project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Smartsheet project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.smartsheet.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Smartsheet configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Smartsheet configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Smartsheet configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Smartsheet configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
