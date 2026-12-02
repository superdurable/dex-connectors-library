# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CachePurge, CreateDNSRecordInput, DNSRecord, DNSRecordsPage, DeleteDNSRecordInput, DeletedDNSRecord, GetDNSRecordInput, ListDNSRecordsInput, ListZonesInput, PurgeCacheByURLsInput, PurgeEntireCacheInput, PurgeRequest, UpdateDNSRecordInput, Zone, ZonesPage
from .definitions import CONNECTOR_ID, CREATED, CREATE_DNS_RECORD_DEFINITION, DEFECT, DELETED, DELETE_DNS_RECORD_DEFINITION, FOUND, GET_DNS_RECORD_DEFINITION, INVALID_RESPONSE, LISTED, LIST_DNS_RECORDS_DEFINITION, LIST_ZONES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, PURGED, PURGE_CACHE_BY_URLS_DEFINITION, PURGE_ENTIRE_CACHE_DEFINITION, UNCERTAIN, UPDATED, UPDATE_DNS_RECORD_DEFINITION

def purge_cache_by_urls_purged(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(PURGED, value, failure)

setattr(purge_cache_by_urls_purged, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_not_found(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(purge_cache_by_urls_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_provider_rejected(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(purge_cache_by_urls_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_invalid_response(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(purge_cache_by_urls_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_defect(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(DEFECT, value, failure)

setattr(purge_cache_by_urls_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_retry(failure: Failure, after_seconds: float = 0) -> Case[CachePurge]:
    return Case.retry(failure, after_seconds)

setattr(purge_cache_by_urls_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_cache_by_urls_purged_default() -> Case[CachePurge]:
    return Case.branch_result(PURGED, CachePurge(success=True, result=PurgeRequest(id='purge-meridian')))

setattr(purge_cache_by_urls_purged_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_listed(value: ZonesPage, failure: Failure | None = None) -> Case[ZonesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_zones_listed, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_provider_rejected(value: ZonesPage, failure: Failure | None = None) -> Case[ZonesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_zones_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_invalid_response(value: ZonesPage, failure: Failure | None = None) -> Case[ZonesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_zones_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_defect(value: ZonesPage, failure: Failure | None = None) -> Case[ZonesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_zones_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_retry(failure: Failure, after_seconds: float = 0) -> Case[ZonesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_zones_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_zones_listed_default() -> Case[ZonesPage]:
    return Case.branch_result(LISTED, ZonesPage(success=True, result=(Zone(id='zone-meridian', name='meridian.example', status='active'),)))

setattr(list_zones_listed_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_created(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_dns_record_created, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_provider_rejected(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_dns_record_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_uncertain(value: DNSRecord, failure: Failure) -> Case[DNSRecord]:
    return Case.uncertain(value, failure)

setattr(create_dns_record_uncertain, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_defect(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_dns_record_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DNSRecord]:
    return Case.retry(failure, after_seconds)

setattr(create_dns_record_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def create_dns_record_created_default() -> Case[DNSRecord]:
    return Case.branch_result(CREATED, DNSRecord(id='dns-created-meridian', type='A', name='new.meridian.example', content='192.0.2.30', ttl=3600, proxied=False))

setattr(create_dns_record_created_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_purged(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(PURGED, value, failure)

setattr(purge_entire_cache_purged, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_not_found(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(purge_entire_cache_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_provider_rejected(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(purge_entire_cache_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_invalid_response(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(purge_entire_cache_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_defect(value: CachePurge, failure: Failure | None = None) -> Case[CachePurge]:
    return Case.branch_result(DEFECT, value, failure)

setattr(purge_entire_cache_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_retry(failure: Failure, after_seconds: float = 0) -> Case[CachePurge]:
    return Case.retry(failure, after_seconds)

setattr(purge_entire_cache_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def purge_entire_cache_purged_default() -> Case[CachePurge]:
    return Case.branch_result(PURGED, CachePurge(success=True, result=PurgeRequest(id='purge-meridian')))

setattr(purge_entire_cache_purged_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_listed(value: DNSRecordsPage, failure: Failure | None = None) -> Case[DNSRecordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_dns_records_listed, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_not_found(value: DNSRecordsPage, failure: Failure | None = None) -> Case[DNSRecordsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_dns_records_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_provider_rejected(value: DNSRecordsPage, failure: Failure | None = None) -> Case[DNSRecordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_dns_records_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_invalid_response(value: DNSRecordsPage, failure: Failure | None = None) -> Case[DNSRecordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_dns_records_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_defect(value: DNSRecordsPage, failure: Failure | None = None) -> Case[DNSRecordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_dns_records_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_retry(failure: Failure, after_seconds: float = 0) -> Case[DNSRecordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_dns_records_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def list_dns_records_listed_default() -> Case[DNSRecordsPage]:
    return Case.branch_result(LISTED, DNSRecordsPage(records=(DNSRecord(id='dns-meridian', type='A', name='meridian.example', content='192.0.2.10', ttl=3600, proxied=False),), page=1, total_pages=1))

setattr(list_dns_records_listed_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_found(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_dns_record_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_not_found(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_dns_record_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_provider_rejected(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_dns_record_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_invalid_response(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_dns_record_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_defect(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_dns_record_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DNSRecord]:
    return Case.retry(failure, after_seconds)

setattr(get_dns_record_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def get_dns_record_found_default() -> Case[DNSRecord]:
    return Case.branch_result(FOUND, DNSRecord(id='dns-meridian', type='A', name='meridian.example', content='192.0.2.10', ttl=3600, proxied=False))

setattr(get_dns_record_found_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_updated(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_dns_record_updated, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_not_found(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(update_dns_record_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_provider_rejected(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_dns_record_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_invalid_response(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_dns_record_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_defect(value: DNSRecord, failure: Failure | None = None) -> Case[DNSRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_dns_record_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DNSRecord]:
    return Case.retry(failure, after_seconds)

setattr(update_dns_record_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def update_dns_record_updated_default() -> Case[DNSRecord]:
    return Case.branch_result(UPDATED, DNSRecord(id='dns-meridian', type='A', name='meridian.example', content='192.0.2.20', ttl=3600, proxied=False))

setattr(update_dns_record_updated_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_deleted(value: DeletedDNSRecord, failure: Failure | None = None) -> Case[DeletedDNSRecord]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_dns_record_deleted, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_not_found(value: DeletedDNSRecord, failure: Failure | None = None) -> Case[DeletedDNSRecord]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(delete_dns_record_not_found, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_provider_rejected(value: DeletedDNSRecord, failure: Failure | None = None) -> Case[DeletedDNSRecord]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_dns_record_provider_rejected, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_invalid_response(value: DeletedDNSRecord, failure: Failure | None = None) -> Case[DeletedDNSRecord]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_dns_record_invalid_response, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_defect(value: DeletedDNSRecord, failure: Failure | None = None) -> Case[DeletedDNSRecord]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_dns_record_defect, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_retry(failure: Failure, after_seconds: float = 0) -> Case[DeletedDNSRecord]:
    return Case.retry(failure, after_seconds)

setattr(delete_dns_record_retry, '__module__', "dex_connectors.cloudflare.cloudflaremock")

def delete_dns_record_deleted_default() -> Case[DeletedDNSRecord]:
    return Case.branch_result(DELETED, DeletedDNSRecord(id='dns-meridian'))

setattr(delete_dns_record_deleted_default, '__module__', "dex_connectors.cloudflare.cloudflaremock")


class Mock:

    def __init__(self, connection_name: str = "cloudflare") -> None:
        self.purge_cache_by_urls_script: Mutation[PurgeCacheByURLsInput, CachePurge] = Mutation(PURGE_CACHE_BY_URLS_DEFINITION)
        self.purge_cache_by_urls_script.default(purge_cache_by_urls_purged_default())
        self.list_zones_script: Query[ListZonesInput, ZonesPage] = Query(LIST_ZONES_DEFINITION)
        self.list_zones_script.default(list_zones_listed_default())
        self.create_dns_record_script: Mutation[CreateDNSRecordInput, DNSRecord] = Mutation(CREATE_DNS_RECORD_DEFINITION)
        self.create_dns_record_script.default(create_dns_record_created_default())
        self.purge_entire_cache_script: Mutation[PurgeEntireCacheInput, CachePurge] = Mutation(PURGE_ENTIRE_CACHE_DEFINITION)
        self.purge_entire_cache_script.default(purge_entire_cache_purged_default())
        self.list_dns_records_script: Query[ListDNSRecordsInput, DNSRecordsPage] = Query(LIST_DNS_RECORDS_DEFINITION)
        self.list_dns_records_script.default(list_dns_records_listed_default())
        self.get_dns_record_script: Query[GetDNSRecordInput, DNSRecord] = Query(GET_DNS_RECORD_DEFINITION)
        self.get_dns_record_script.default(get_dns_record_found_default())
        self.update_dns_record_script: Mutation[UpdateDNSRecordInput, DNSRecord] = Mutation(UPDATE_DNS_RECORD_DEFINITION)
        self.update_dns_record_script.default(update_dns_record_updated_default())
        self.delete_dns_record_script: Mutation[DeleteDNSRecordInput, DeletedDNSRecord] = Mutation(DELETE_DNS_RECORD_DEFINITION)
        self.delete_dns_record_script.default(delete_dns_record_deleted_default())
        self._connection = new_connection_with_operations(
            purge_cache_by_urls=self.purge_cache_by_urls_script,
            list_zones=self.list_zones_script,
            create_dns_record=self.create_dns_record_script,
            purge_entire_cache=self.purge_entire_cache_script,
            list_dns_records=self.list_dns_records_script,
            get_dns_record=self.get_dns_record_script,
            update_dns_record=self.update_dns_record_script,
            delete_dns_record=self.delete_dns_record_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.cloudflare.cloudflaremock")

__all__ = [
    "Mock",
    "purge_cache_by_urls_purged",
    "purge_cache_by_urls_not_found",
    "purge_cache_by_urls_provider_rejected",
    "purge_cache_by_urls_invalid_response",
    "purge_cache_by_urls_defect",
    "purge_cache_by_urls_retry",
    "purge_cache_by_urls_purged_default",
    "list_zones_listed",
    "list_zones_provider_rejected",
    "list_zones_invalid_response",
    "list_zones_defect",
    "list_zones_retry",
    "list_zones_listed_default",
    "create_dns_record_created",
    "create_dns_record_provider_rejected",
    "create_dns_record_uncertain",
    "create_dns_record_defect",
    "create_dns_record_retry",
    "create_dns_record_created_default",
    "purge_entire_cache_purged",
    "purge_entire_cache_not_found",
    "purge_entire_cache_provider_rejected",
    "purge_entire_cache_invalid_response",
    "purge_entire_cache_defect",
    "purge_entire_cache_retry",
    "purge_entire_cache_purged_default",
    "list_dns_records_listed",
    "list_dns_records_not_found",
    "list_dns_records_provider_rejected",
    "list_dns_records_invalid_response",
    "list_dns_records_defect",
    "list_dns_records_retry",
    "list_dns_records_listed_default",
    "get_dns_record_found",
    "get_dns_record_not_found",
    "get_dns_record_provider_rejected",
    "get_dns_record_invalid_response",
    "get_dns_record_defect",
    "get_dns_record_retry",
    "get_dns_record_found_default",
    "update_dns_record_updated",
    "update_dns_record_not_found",
    "update_dns_record_provider_rejected",
    "update_dns_record_invalid_response",
    "update_dns_record_defect",
    "update_dns_record_retry",
    "update_dns_record_updated_default",
    "delete_dns_record_deleted",
    "delete_dns_record_not_found",
    "delete_dns_record_provider_rejected",
    "delete_dns_record_invalid_response",
    "delete_dns_record_defect",
    "delete_dns_record_retry",
    "delete_dns_record_deleted_default",
]
