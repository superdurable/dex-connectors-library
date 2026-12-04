# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_MONITOR_DEFINITION, DELETE_MONITOR_DEFINITION, GET_MONITOR_DEFINITION, LIST_MONITORS_DEFINITION, QUERY_METRICS_DEFINITION, UPDATE_MONITOR_DEFINITION
from ..models import CreateMonitorInput, DeleteMonitorInput, DeletedMonitor, GetMonitorInput, ListMonitorsInput, MetricsQuery, Monitor, MonitorsPage, QueryMetricsInput, UpdateMonitorInput

class Connection:

    __slots__ = ('_query_metrics', '_list_monitors', '_get_monitor', '_create_monitor', '_update_monitor', '_delete_monitor', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        query_metrics: Query[QueryMetricsInput, MetricsQuery],
        list_monitors: Query[ListMonitorsInput, MonitorsPage],
        get_monitor: Query[GetMonitorInput, Monitor],
        create_monitor: Mutation[CreateMonitorInput, Monitor],
        update_monitor: Mutation[UpdateMonitorInput, Monitor],
        delete_monitor: Mutation[DeleteMonitorInput, DeletedMonitor],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or query_metrics is None or list_monitors is None or get_monitor is None or create_monitor is None or update_monitor is None or delete_monitor is None:
            raise ValueError("Datadog connection provider and operations are required")
        if query_metrics.definition().operation != QUERY_METRICS_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        if list_monitors.definition().operation != LIST_MONITORS_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        if get_monitor.definition().operation != GET_MONITOR_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        if create_monitor.definition().operation != CREATE_MONITOR_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        if update_monitor.definition().operation != UPDATE_MONITOR_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        if delete_monitor.definition().operation != DELETE_MONITOR_DEFINITION.operation:
            raise ValueError("Datadog connection operation identity differs")
        self.reference = reference
        self._query_metrics = query_metrics
        self._list_monitors = list_monitors
        self._get_monitor = get_monitor
        self._create_monitor = create_monitor
        self._update_monitor = update_monitor
        self._delete_monitor = delete_monitor
        self._client = client

    def query_metrics(self) -> Query[QueryMetricsInput, MetricsQuery]:
        return self._query_metrics

    def list_monitors(self) -> Query[ListMonitorsInput, MonitorsPage]:
        return self._list_monitors

    def get_monitor(self) -> Query[GetMonitorInput, Monitor]:
        return self._get_monitor

    def create_monitor(self) -> Mutation[CreateMonitorInput, Monitor]:
        return self._create_monitor

    def update_monitor(self) -> Mutation[UpdateMonitorInput, Monitor]:
        return self._update_monitor

    def delete_monitor(self) -> Mutation[DeleteMonitorInput, DeletedMonitor]:
        return self._delete_monitor

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "datadog.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Datadog connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.datadog.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Datadog client is required")
    return Connection(reference, client.query_metrics(), client.list_monitors(), client.get_monitor(), client.create_monitor(), client.update_monitor(), client.delete_monitor(), client)

setattr(new_connection, '__module__', 'dex_connectors.datadog.connection')


def new_connection_with_operations(
    query_metrics: Query[QueryMetricsInput, MetricsQuery],
    list_monitors: Query[ListMonitorsInput, MonitorsPage],
    get_monitor: Query[GetMonitorInput, Monitor],
    create_monitor: Mutation[CreateMonitorInput, Monitor],
    update_monitor: Mutation[UpdateMonitorInput, Monitor],
    delete_monitor: Mutation[DeleteMonitorInput, DeletedMonitor],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, query_metrics, list_monitors, get_monitor, create_monitor, update_monitor, delete_monitor)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.datadog.connection')


class CredentialMaterialError(ValueError):
    "Stored Datadog credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Datadog stored credential does not match the connector credential fields")
        if set(material) - set(('api_key', 'application_key')):
            raise CredentialMaterialError("Datadog stored credential does not match the connector credential fields")
        api_key = material.get("api_key")
        if api_key is not None and not (isinstance(api_key, str)):
            raise CredentialMaterialError("Datadog credential api_key has an invalid type")
        application_key = material.get("application_key")
        if application_key is not None and not (isinstance(application_key, str)):
            raise CredentialMaterialError("Datadog credential application_key has an invalid type")
        if not api_key:
            raise CredentialMaterialError("Datadog credential api_key is required")
        if not application_key:
            raise CredentialMaterialError("Datadog credential application_key is required")
        return Credentials(SecretString(api_key), SecretString(application_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Datadog connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Datadog project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Datadog project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.datadog.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Datadog configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Datadog configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Datadog configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Datadog configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
