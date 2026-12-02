# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import timedelta

from dex_connectors.sdk import (
    BranchDefinition,
    MutationDefinition,
    OperationRef,
    QueryDefinition,
    RepeatOnUnknown,
    RetryPolicy,
    StepDefaults,
    default_connector_step_execute_retry_policy,
)

CONNECTOR_ID = "cloudflare"
PROVIDER = "cloudflare"
PURGE_CACHE_BY_URLS_OPERATION_ID = "purgeCacheByURLs"
LIST_ZONES_OPERATION_ID = "listZones"
CREATE_DNS_RECORD_OPERATION_ID = "createDNSRecord"
PURGE_ENTIRE_CACHE_OPERATION_ID = "purgeEntireCache"
LIST_DNS_RECORDS_OPERATION_ID = "listDNSRecords"
GET_DNS_RECORD_OPERATION_ID = "getDNSRecord"
UPDATE_DNS_RECORD_OPERATION_ID = "updateDNSRecord"
DELETE_DNS_RECORD_OPERATION_ID = "deleteDNSRecord"
CREATED = "created"
DEFECT = "defect"
DELETED = "deleted"
FOUND = "found"
INVALID_RESPONSE = "invalidResponse"
LISTED = "listed"
NOT_FOUND = "notFound"
PROVIDER_REJECTED = "providerRejected"
PURGED = "purged"
UNCERTAIN = "uncertain"
UPDATED = "updated"

PURGE_CACHE_BY_URLS_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PURGE_CACHE_BY_URLS_OPERATION_ID),
    (
        BranchDefinition(PURGED, "Purge specific URLs from a Cloudflare zone; repeating the same purge has the same cache-removal effect.", False),
        BranchDefinition(NOT_FOUND, "The requested resource does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_ZONES_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_ZONES_OPERATION_ID),
    (
        BranchDefinition(LISTED, "List the first page of Cloudflare zones.", False),
        BranchDefinition(PROVIDER_REJECTED, "The provider rejected the request.", True),
        BranchDefinition(INVALID_RESPONSE, "The provider returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

CREATE_DNS_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, CREATE_DNS_RECORD_OPERATION_ID),
    (
        BranchDefinition(CREATED, "Cloudflare returned the created DNS record.", False),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected creation.", True),
        BranchDefinition(UNCERTAIN, "The record may exist but its identity cannot be confirmed.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        1,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.LIMITED,
    max_sends=3,
)

PURGE_ENTIRE_CACHE_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, PURGE_ENTIRE_CACHE_OPERATION_ID),
    (
        BranchDefinition(PURGED, "Cloudflare accepted the zone-wide purge.", False),
        BranchDefinition(NOT_FOUND, "The zone does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected the purge.", True),
        BranchDefinition(INVALID_RESPONSE, "Cloudflare returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

LIST_DNS_RECORDS_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, LIST_DNS_RECORDS_OPERATION_ID),
    (
        BranchDefinition(LISTED, "Cloudflare returned the DNS record page.", False),
        BranchDefinition(NOT_FOUND, "The zone does not exist or is inaccessible.", True),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Cloudflare returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

GET_DNS_RECORD_DEFINITION = QueryDefinition(
    OperationRef(CONNECTOR_ID, GET_DNS_RECORD_OPERATION_ID),
    (
        BranchDefinition(FOUND, "Cloudflare returned the DNS record.", False),
        BranchDefinition(NOT_FOUND, "The DNS record does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected the read.", True),
        BranchDefinition(INVALID_RESPONSE, "Cloudflare returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
)

UPDATE_DNS_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, UPDATE_DNS_RECORD_OPERATION_ID),
    (
        BranchDefinition(UPDATED, "Cloudflare returned the updated DNS record.", False),
        BranchDefinition(NOT_FOUND, "The DNS record does not exist.", True),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected the update.", True),
        BranchDefinition(INVALID_RESPONSE, "Cloudflare returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)

DELETE_DNS_RECORD_DEFINITION = MutationDefinition(
    OperationRef(CONNECTOR_ID, DELETE_DNS_RECORD_OPERATION_ID),
    (
        BranchDefinition(DELETED, "Cloudflare confirmed the DNS record is absent.", False),
        BranchDefinition(NOT_FOUND, "The DNS record was already absent.", True),
        BranchDefinition(PROVIDER_REJECTED, "Cloudflare conclusively rejected the deletion.", True),
        BranchDefinition(INVALID_RESPONSE, "Cloudflare returned malformed or oversized JSON.", True),
        BranchDefinition(DEFECT, "Local input or connection credentials are invalid.", True),
    ),
    StepDefaults(
        timedelta(seconds=30),
        2,
        execute_retry=default_connector_step_execute_retry_policy(),
    ),
    repeat_on_unknown=RepeatOnUnknown.SAFE,
)
