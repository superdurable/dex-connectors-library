# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_DNS_RECORD_DEFINITION, DELETE_DNS_RECORD_DEFINITION, GET_DNS_RECORD_DEFINITION, LIST_DNS_RECORDS_DEFINITION, LIST_ZONES_DEFINITION, PURGE_CACHE_BY_URLS_DEFINITION, PURGE_ENTIRE_CACHE_DEFINITION, UPDATE_DNS_RECORD_DEFINITION
from ..models import CachePurge, CreateDNSRecordInput, DNSRecord, DNSRecordsPage, DeleteDNSRecordInput, DeletedDNSRecord, GetDNSRecordInput, ListDNSRecordsInput, ListZonesInput, PurgeCacheByURLsInput, PurgeEntireCacheInput, UpdateDNSRecordInput, ZonesPage

class Connection:

    __slots__ = ('_purge_cache_by_urls', '_list_zones', '_create_dns_record', '_purge_entire_cache', '_list_dns_records', '_get_dns_record', '_update_dns_record', '_delete_dns_record', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        purge_cache_by_urls: Mutation[PurgeCacheByURLsInput, CachePurge],
        list_zones: Query[ListZonesInput, ZonesPage],
        create_dns_record: Mutation[CreateDNSRecordInput, DNSRecord],
        purge_entire_cache: Mutation[PurgeEntireCacheInput, CachePurge],
        list_dns_records: Query[ListDNSRecordsInput, DNSRecordsPage],
        get_dns_record: Query[GetDNSRecordInput, DNSRecord],
        update_dns_record: Mutation[UpdateDNSRecordInput, DNSRecord],
        delete_dns_record: Mutation[DeleteDNSRecordInput, DeletedDNSRecord],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or purge_cache_by_urls is None or list_zones is None or create_dns_record is None or purge_entire_cache is None or list_dns_records is None or get_dns_record is None or update_dns_record is None or delete_dns_record is None:
            raise ValueError("Cloudflare connection provider and operations are required")
        if purge_cache_by_urls.definition().operation != PURGE_CACHE_BY_URLS_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if list_zones.definition().operation != LIST_ZONES_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if create_dns_record.definition().operation != CREATE_DNS_RECORD_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if purge_entire_cache.definition().operation != PURGE_ENTIRE_CACHE_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if list_dns_records.definition().operation != LIST_DNS_RECORDS_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if get_dns_record.definition().operation != GET_DNS_RECORD_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if update_dns_record.definition().operation != UPDATE_DNS_RECORD_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        if delete_dns_record.definition().operation != DELETE_DNS_RECORD_DEFINITION.operation:
            raise ValueError("Cloudflare connection operation identity differs")
        self.reference = reference
        self._purge_cache_by_urls = purge_cache_by_urls
        self._list_zones = list_zones
        self._create_dns_record = create_dns_record
        self._purge_entire_cache = purge_entire_cache
        self._list_dns_records = list_dns_records
        self._get_dns_record = get_dns_record
        self._update_dns_record = update_dns_record
        self._delete_dns_record = delete_dns_record
        self._client = client

    def purge_cache_by_urls(self) -> Mutation[PurgeCacheByURLsInput, CachePurge]:
        return self._purge_cache_by_urls

    def list_zones(self) -> Query[ListZonesInput, ZonesPage]:
        return self._list_zones

    def create_dns_record(self) -> Mutation[CreateDNSRecordInput, DNSRecord]:
        return self._create_dns_record

    def purge_entire_cache(self) -> Mutation[PurgeEntireCacheInput, CachePurge]:
        return self._purge_entire_cache

    def list_dns_records(self) -> Query[ListDNSRecordsInput, DNSRecordsPage]:
        return self._list_dns_records

    def get_dns_record(self) -> Query[GetDNSRecordInput, DNSRecord]:
        return self._get_dns_record

    def update_dns_record(self) -> Mutation[UpdateDNSRecordInput, DNSRecord]:
        return self._update_dns_record

    def delete_dns_record(self) -> Mutation[DeleteDNSRecordInput, DeletedDNSRecord]:
        return self._delete_dns_record

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "cloudflare.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Cloudflare connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.cloudflare.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Cloudflare client is required")
    return Connection(reference, client.purge_cache_by_urls(), client.list_zones(), client.create_dns_record(), client.purge_entire_cache(), client.list_dns_records(), client.get_dns_record(), client.update_dns_record(), client.delete_dns_record(), client)

setattr(new_connection, '__module__', 'dex_connectors.cloudflare.connection')


def new_connection_with_operations(
    purge_cache_by_urls: Mutation[PurgeCacheByURLsInput, CachePurge],
    list_zones: Query[ListZonesInput, ZonesPage],
    create_dns_record: Mutation[CreateDNSRecordInput, DNSRecord],
    purge_entire_cache: Mutation[PurgeEntireCacheInput, CachePurge],
    list_dns_records: Query[ListDNSRecordsInput, DNSRecordsPage],
    get_dns_record: Query[GetDNSRecordInput, DNSRecord],
    update_dns_record: Mutation[UpdateDNSRecordInput, DNSRecord],
    delete_dns_record: Mutation[DeleteDNSRecordInput, DeletedDNSRecord],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, purge_cache_by_urls, list_zones, create_dns_record, purge_entire_cache, list_dns_records, get_dns_record, update_dns_record, delete_dns_record)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.cloudflare.connection')


class CredentialMaterialError(ValueError):
    "Stored Cloudflare credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Cloudflare stored credential does not match the connector credential fields")
        if set(material) - set(('api_token',)):
            raise CredentialMaterialError("Cloudflare stored credential does not match the connector credential fields")
        api_token = material.get("api_token")
        if api_token is not None and not (isinstance(api_token, str)):
            raise CredentialMaterialError("Cloudflare credential api_token has an invalid type")
        if not api_token:
            raise CredentialMaterialError("Cloudflare credential api_token is required")
        return Credentials(SecretString(api_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Cloudflare connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Cloudflare project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Cloudflare project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.cloudflare.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Cloudflare configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Cloudflare configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Cloudflare configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Cloudflare configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
