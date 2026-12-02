# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_DATASET_DEFINITION, GET_QUERY_RESULTS_DEFINITION, GET_TABLE_DEFINITION, LIST_DATASETS_DEFINITION, LIST_TABLES_DEFINITION, LIST_TABLE_ROWS_DEFINITION, RUN_READ_QUERY_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import Dataset, DatasetsPage, GetDatasetInput, GetQueryResultsInput, GetTableInput, ListDatasetsInput, ListTableRowsInput, ListTablesInput, QueryResultsPage, RunReadQueryInput, Table, TableRowsPage, TablesPage

class Connection:

    __slots__ = ('_get_dataset', '_list_tables', '_get_table', '_list_table_rows', '_run_read_query', '_get_query_results', '_list_datasets', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_dataset: Query[GetDatasetInput, Dataset],
        list_tables: Query[ListTablesInput, TablesPage],
        get_table: Query[GetTableInput, Table],
        list_table_rows: Query[ListTableRowsInput, TableRowsPage],
        run_read_query: Query[RunReadQueryInput, QueryResultsPage],
        get_query_results: Query[GetQueryResultsInput, QueryResultsPage],
        list_datasets: Query[ListDatasetsInput, DatasetsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_dataset is None or list_tables is None or get_table is None or list_table_rows is None or run_read_query is None or get_query_results is None or list_datasets is None:
            raise ValueError("Google BigQuery connection provider and operations are required")
        if get_dataset.definition().operation != GET_DATASET_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if list_tables.definition().operation != LIST_TABLES_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if get_table.definition().operation != GET_TABLE_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if list_table_rows.definition().operation != LIST_TABLE_ROWS_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if run_read_query.definition().operation != RUN_READ_QUERY_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if get_query_results.definition().operation != GET_QUERY_RESULTS_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        if list_datasets.definition().operation != LIST_DATASETS_DEFINITION.operation:
            raise ValueError("Google BigQuery connection operation identity differs")
        self.reference = reference
        self._get_dataset = get_dataset
        self._list_tables = list_tables
        self._get_table = get_table
        self._list_table_rows = list_table_rows
        self._run_read_query = run_read_query
        self._get_query_results = get_query_results
        self._list_datasets = list_datasets
        self._client = client

    def get_dataset(self) -> Query[GetDatasetInput, Dataset]:
        return self._get_dataset

    def list_tables(self) -> Query[ListTablesInput, TablesPage]:
        return self._list_tables

    def get_table(self) -> Query[GetTableInput, Table]:
        return self._get_table

    def list_table_rows(self) -> Query[ListTableRowsInput, TableRowsPage]:
        return self._list_table_rows

    def run_read_query(self) -> Query[RunReadQueryInput, QueryResultsPage]:
        return self._run_read_query

    def get_query_results(self) -> Query[GetQueryResultsInput, QueryResultsPage]:
        return self._get_query_results

    def list_datasets(self) -> Query[ListDatasetsInput, DatasetsPage]:
        return self._list_datasets

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_bigquery.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google BigQuery connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_bigquery.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google BigQuery client is required")
    return Connection(reference, client.get_dataset(), client.list_tables(), client.get_table(), client.list_table_rows(), client.run_read_query(), client.get_query_results(), client.list_datasets(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_bigquery.connection')


def new_connection_with_operations(
    get_dataset: Query[GetDatasetInput, Dataset],
    list_tables: Query[ListTablesInput, TablesPage],
    get_table: Query[GetTableInput, Table],
    list_table_rows: Query[ListTableRowsInput, TableRowsPage],
    run_read_query: Query[RunReadQueryInput, QueryResultsPage],
    get_query_results: Query[GetQueryResultsInput, QueryResultsPage],
    list_datasets: Query[ListDatasetsInput, DatasetsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_dataset, list_tables, get_table, list_table_rows, run_read_query, get_query_results, list_datasets)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_bigquery.connection')


class CredentialMaterialError(ValueError):
    "Stored Google BigQuery credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Google BigQuery stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google BigQuery stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google BigQuery credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google BigQuery credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google BigQuery credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google BigQuery credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google BigQuery credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google BigQuery credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google BigQuery credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google BigQuery credential refresh_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google BigQuery", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Google BigQuery connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google BigQuery project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Google BigQuery project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_bigquery.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Google BigQuery configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Google BigQuery configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Google BigQuery configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google BigQuery configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
