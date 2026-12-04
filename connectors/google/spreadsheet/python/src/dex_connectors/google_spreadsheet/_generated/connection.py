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
from .definitions import CONNECTOR_ID, PROVIDER, APPEND_ROW_DEFINITION, CLEAR_VALUES_DEFINITION, CREATE_SHEET_DEFINITION, CREATE_SPREADSHEET_DEFINITION, DELETE_SHEET_DEFINITION, DELETE_SPREADSHEET_DEFINITION, FIND_ROW_DEFINITION, GET_SPREADSHEET_DEFINITION, GET_VALUES_DEFINITION, UPDATE_ROW_DEFINITION, UPSERT_ROW_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AppendRowInput, ClearValuesInput, ClearedValues, CreateSheetInput, CreateSpreadsheetInput, DeleteSheetInput, DeleteSpreadsheetInput, DeletedSheet, DeletedSpreadsheet, FindRowInput, FindRowOutput, GetSpreadsheetInput, GetValuesInput, GetValuesOutput, RowWriteResult, SpreadsheetInfo, SpreadsheetTab, UpdateRowInput, UpsertRowInput, UpsertRowOutput

class Connection:

    __slots__ = ('_get_values', '_find_row', '_upsert_row', '_get_spreadsheet', '_create_spreadsheet', '_delete_spreadsheet', '_create_sheet', '_delete_sheet', '_clear_values', '_append_row', '_update_row', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_values: Query[GetValuesInput, GetValuesOutput],
        find_row: Query[FindRowInput, FindRowOutput],
        upsert_row: Mutation[UpsertRowInput, UpsertRowOutput],
        get_spreadsheet: Query[GetSpreadsheetInput, SpreadsheetInfo],
        create_spreadsheet: Mutation[CreateSpreadsheetInput, SpreadsheetInfo],
        delete_spreadsheet: Mutation[DeleteSpreadsheetInput, DeletedSpreadsheet],
        create_sheet: Mutation[CreateSheetInput, SpreadsheetTab],
        delete_sheet: Mutation[DeleteSheetInput, DeletedSheet],
        clear_values: Mutation[ClearValuesInput, ClearedValues],
        append_row: Mutation[AppendRowInput, RowWriteResult],
        update_row: Mutation[UpdateRowInput, RowWriteResult],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or get_values is None or find_row is None or upsert_row is None or get_spreadsheet is None or create_spreadsheet is None or delete_spreadsheet is None or create_sheet is None or delete_sheet is None or clear_values is None or append_row is None or update_row is None:
            raise ValueError("Google Sheets connection provider and operations are required")
        if get_values.definition().operation != GET_VALUES_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if find_row.definition().operation != FIND_ROW_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if upsert_row.definition().operation != UPSERT_ROW_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if get_spreadsheet.definition().operation != GET_SPREADSHEET_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if create_spreadsheet.definition().operation != CREATE_SPREADSHEET_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if delete_spreadsheet.definition().operation != DELETE_SPREADSHEET_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if create_sheet.definition().operation != CREATE_SHEET_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if delete_sheet.definition().operation != DELETE_SHEET_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if clear_values.definition().operation != CLEAR_VALUES_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if append_row.definition().operation != APPEND_ROW_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        if update_row.definition().operation != UPDATE_ROW_DEFINITION.operation:
            raise ValueError("Google Sheets connection operation identity differs")
        self.reference = reference
        self._get_values = get_values
        self._find_row = find_row
        self._upsert_row = upsert_row
        self._get_spreadsheet = get_spreadsheet
        self._create_spreadsheet = create_spreadsheet
        self._delete_spreadsheet = delete_spreadsheet
        self._create_sheet = create_sheet
        self._delete_sheet = delete_sheet
        self._clear_values = clear_values
        self._append_row = append_row
        self._update_row = update_row
        self._client = client

    def get_values(self) -> Query[GetValuesInput, GetValuesOutput]:
        return self._get_values

    def find_row(self) -> Query[FindRowInput, FindRowOutput]:
        return self._find_row

    def upsert_row(self) -> Mutation[UpsertRowInput, UpsertRowOutput]:
        return self._upsert_row

    def get_spreadsheet(self) -> Query[GetSpreadsheetInput, SpreadsheetInfo]:
        return self._get_spreadsheet

    def create_spreadsheet(self) -> Mutation[CreateSpreadsheetInput, SpreadsheetInfo]:
        return self._create_spreadsheet

    def delete_spreadsheet(self) -> Mutation[DeleteSpreadsheetInput, DeletedSpreadsheet]:
        return self._delete_spreadsheet

    def create_sheet(self) -> Mutation[CreateSheetInput, SpreadsheetTab]:
        return self._create_sheet

    def delete_sheet(self) -> Mutation[DeleteSheetInput, DeletedSheet]:
        return self._delete_sheet

    def clear_values(self) -> Mutation[ClearValuesInput, ClearedValues]:
        return self._clear_values

    def append_row(self) -> Mutation[AppendRowInput, RowWriteResult]:
        return self._append_row

    def update_row(self) -> Mutation[UpdateRowInput, RowWriteResult]:
        return self._update_row

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_spreadsheet.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google Sheets connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_spreadsheet.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google Sheets client is required")
    return Connection(reference, client.get_values(), client.find_row(), client.upsert_row(), client.get_spreadsheet(), client.create_spreadsheet(), client.delete_spreadsheet(), client.create_sheet(), client.delete_sheet(), client.clear_values(), client.append_row(), client.update_row(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_spreadsheet.connection')


def new_connection_with_operations(
    get_values: Query[GetValuesInput, GetValuesOutput],
    find_row: Query[FindRowInput, FindRowOutput],
    upsert_row: Mutation[UpsertRowInput, UpsertRowOutput],
    get_spreadsheet: Query[GetSpreadsheetInput, SpreadsheetInfo],
    create_spreadsheet: Mutation[CreateSpreadsheetInput, SpreadsheetInfo],
    delete_spreadsheet: Mutation[DeleteSpreadsheetInput, DeletedSpreadsheet],
    create_sheet: Mutation[CreateSheetInput, SpreadsheetTab],
    delete_sheet: Mutation[DeleteSheetInput, DeletedSheet],
    clear_values: Mutation[ClearValuesInput, ClearedValues],
    append_row: Mutation[AppendRowInput, RowWriteResult],
    update_row: Mutation[UpdateRowInput, RowWriteResult],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_values, find_row, upsert_row, get_spreadsheet, create_spreadsheet, delete_spreadsheet, create_sheet, delete_sheet, clear_values, append_row, update_row)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_spreadsheet.connection')


class CredentialMaterialError(ValueError):
    "Stored Google Sheets credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Google Sheets stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google Sheets stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google Sheets credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google Sheets credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google Sheets credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google Sheets credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google Sheets credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google Sheets credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google Sheets credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google Sheets credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google Sheets", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Google Sheets connection requires loaded project configuration")
    reference = ConnectionRef(PROVIDER, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google Sheets project connection is missing or duplicated")
    if matching[0].provider != PROVIDER:
        raise ValueError("Google Sheets project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_spreadsheet.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"endpoint", "maxResponseBytes", "maxRows", "pollInterval", "pollPageSize", "driveBaseUrl"}:
        raise ValueError("Google Sheets configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "endpoint" in value:
        endpoint = value["endpoint"]
        if not (isinstance(endpoint, str)):
            raise ValueError("Google Sheets configuration endpoint has an invalid type")
        config_arguments['endpoint'] = endpoint
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google Sheets configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    if "maxRows" in value:
        max_rows = value["maxRows"]
        if not (type(max_rows) is int):
            raise ValueError("Google Sheets configuration maxRows has an invalid type")
        config_arguments['max_rows'] = max_rows
    if "pollInterval" in value:
        poll_interval = value["pollInterval"]
        if not (type(poll_interval) is int):
            raise ValueError("Google Sheets configuration pollInterval has an invalid type")
        config_arguments['poll_interval_seconds'] = poll_interval / 1_000_000_000
    if "pollPageSize" in value:
        poll_page_size = value["pollPageSize"]
        if not (type(poll_page_size) is int):
            raise ValueError("Google Sheets configuration pollPageSize has an invalid type")
        config_arguments['poll_page_size'] = poll_page_size
    if "driveBaseUrl" in value:
        drive_base_url = value["driveBaseUrl"]
        if not (isinstance(drive_base_url, str)):
            raise ValueError("Google Sheets configuration driveBaseUrl has an invalid type")
        config_arguments['drive_base_url'] = drive_base_url
    return Config(**config_arguments)
