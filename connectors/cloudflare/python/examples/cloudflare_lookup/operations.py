# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Cloudflare read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.cloudflare import (
    CachePurge,
    Connection,
    CreateDNSRecordInput,
    DeletedDNSRecord,
    DeleteDNSRecordInput,
    DNSRecord,
    DNSRecordsPage,
    GetDNSRecordInput,
    ListDNSRecordsInput,
    PurgeEntireCacheInput,
    UpdateDNSRecordInput,
    new_create_dns_record_step,
    new_delete_dns_record_step,
    new_get_dns_record_step,
    new_list_dns_records_step,
    new_purge_entire_cache_step,
    new_update_dns_record_step,
)

CONNECTION_NAME = "cloudflare"


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the created result."
class _CreateDNSRecordCompleted(dex.Step[MutationResult[DNSRecord]]):
    def get_step_type(self) -> str:
        return "CloudflareCreateDNSRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DNSRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDNSRecordFlow(dex.Flow[CreateDNSRecordInput]):
    """Create a DNS record in a selected zone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDNSRecordCompleted()
        self._operation = new_create_dns_record_step(
            step_type="CloudflareCreateDNSRecord",
            step_input_type=CreateDNSRecordInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Create a DNS record in a selected zone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflareCreateDNSRecordPython"

    def get_steps(self) -> dex.StepList[CreateDNSRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the purged result."
class _PurgeEntireCacheCompleted(dex.Step[MutationResult[CachePurge]]):
    def get_step_type(self) -> str:
        return "CloudflarePurgeEntireCacheCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CachePurge]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PurgeEntireCacheFlow(dex.Flow[PurgeEntireCacheInput]):
    """Purge the entire cache for one explicit zone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PurgeEntireCacheCompleted()
        self._operation = new_purge_entire_cache_step(
            step_type="CloudflarePurgeEntireCache",
            step_input_type=PurgeEntireCacheInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Purge the entire cache for one explicit zone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            purged=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflarePurgeEntireCachePython"

    def get_steps(self) -> dex.StepList[PurgeEntireCacheInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the listed result."
class _ListDNSRecordsCompleted(dex.Step[QueryResult[DNSRecordsPage]]):
    def get_step_type(self) -> str:
        return "CloudflareListDNSRecordsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DNSRecordsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListDNSRecordsFlow(dex.Flow[ListDNSRecordsInput]):
    """Read a page of DNS records in a selected zone."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListDNSRecordsCompleted()
        self._operation = new_list_dns_records_step(
            step_type="CloudflareListDNSRecords",
            step_input_type=ListDNSRecordsInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Read a page of DNS records in a selected zone.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflareListDNSRecordsPython"

    def get_steps(self) -> dex.StepList[ListDNSRecordsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the found result."
class _GetDNSRecordCompleted(dex.Step[QueryResult[DNSRecord]]):
    def get_step_type(self) -> str:
        return "CloudflareGetDNSRecordCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DNSRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDNSRecordFlow(dex.Flow[GetDNSRecordInput]):
    """Read a DNS record by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDNSRecordCompleted()
        self._operation = new_get_dns_record_step(
            step_type="CloudflareGetDNSRecord",
            step_input_type=GetDNSRecordInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Read a DNS record by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflareGetDNSRecordPython"

    def get_steps(self) -> dex.StepList[GetDNSRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the updated result."
class _UpdateDNSRecordCompleted(dex.Step[MutationResult[DNSRecord]]):
    def get_step_type(self) -> str:
        return "CloudflareUpdateDNSRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DNSRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateDNSRecordFlow(dex.Flow[UpdateDNSRecordInput]):
    """Replace a DNS record by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateDNSRecordCompleted()
        self._operation = new_update_dns_record_step(
            step_type="CloudflareUpdateDNSRecord",
            step_input_type=UpdateDNSRecordInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Replace a DNS record by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflareUpdateDNSRecordPython"

    def get_steps(self) -> dex.StepList[UpdateDNSRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:cloudflare group-label:"Cloudflare"
# dex:explanation text:"Return the deleted result."
class _DeleteDNSRecordCompleted(dex.Step[MutationResult[DeletedDNSRecord]]):
    def get_step_type(self) -> str:
        return "CloudflareDeleteDNSRecordCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedDNSRecord]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDNSRecordFlow(dex.Flow[DeleteDNSRecordInput]):
    """Delete a DNS record by ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDNSRecordCompleted()
        self._operation = new_delete_dns_record_step(
            step_type="CloudflareDeleteDNSRecord",
            step_input_type=DeleteDNSRecordInput,
            annotations={
                "groupId": "cloudflare",
                "groupLabel": "Cloudflare",
                "explanation": "Delete a DNS record by ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "CloudflareDeleteDNSRecordPython"

    def get_steps(self) -> dex.StepList[DeleteDNSRecordInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
