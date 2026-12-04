# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Customer and vendor record operations for NetSuite REST Web Services."""

from __future__ import annotations

import re
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar
from urllib.parse import quote, unquote, urlsplit

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    CreateCustomerInput,
    CreateVendorInput,
    CustomerList,
    CustomerListItem,
    CustomerSummary,
    GetCustomerInput,
    GetVendorInput,
    ListCustomersInput,
    ListVendorsInput,
    UpdateCustomerInput,
    UpdateVendorInput,
    VendorList,
    VendorListItem,
    VendorSummary,
)
from .operations import _CUSTOMER_ID_PATTERN, _document

_RECORD_PATH = "/services/rest/record/v1/"
_Summary = TypeVar("_Summary", CustomerSummary, VendorSummary)
_Page = TypeVar("_Page", CustomerList, VendorList)
_Output = TypeVar("_Output")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated NetSuite client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated NetSuite client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable Call ID for the logical record write."""
        return IdempotencyKey(call_id)


class ListCustomersOperation(_Query):
    """List one page of customer IDs."""

    _definition = definitions.LIST_CUSTOMERS_DEFINITION

    async def invoke(self, call: Call, input: ListCustomersInput) -> QueryAttempt[CustomerList]:
        """Read customer IDs and pagination metadata."""
        return await _list_records(
            self.client,
            call,
            "customer",
            input.limit,
            input.offset,
            CustomerList(),
            lambda ids, total, more: CustomerList(tuple(CustomerListItem(id) for id in ids), total, more),
        )


class ListVendorsOperation(_Query):
    """List one page of vendor IDs."""

    _definition = definitions.LIST_VENDORS_DEFINITION

    async def invoke(self, call: Call, input: ListVendorsInput) -> QueryAttempt[VendorList]:
        """Read vendor IDs and pagination metadata."""
        return await _list_records(
            self.client,
            call,
            "vendor",
            input.limit,
            input.offset,
            VendorList(),
            lambda ids, total, more: VendorList(tuple(VendorListItem(id) for id in ids), total, more),
        )


class GetVendorOperation(_Query):
    """Read one vendor by internal ID."""

    _definition = definitions.GET_VENDOR_DEFINITION

    async def invoke(self, call: Call, input: GetVendorInput) -> QueryAttempt[VendorSummary]:
        """Return the stable internal ID and displayed entity ID."""
        empty = VendorSummary()
        operation = "getVendor"
        if not _valid_id(input.vendor_id):
            return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
        result = await self.client.get(call, _RECORD_PATH + "vendor/" + input.vendor_id)
        if result.error == "credential":
            return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        if result.error in ("request", "refresh") and not result.status:
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT))
        if result.status == 429:
            return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), result.retry_after)
        if result.status == 408 or result.status >= 500:
            return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), result.retry_after)
        if result.status == 404:
            return _query_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
        if result.status != 200:
            return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        if result.error == "too_large":
            return _query_branch(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
        if result.error:
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT))
        document = _document(result.body)
        if (
            not document
            or document.get("id") != input.vendor_id
            or not isinstance(document.get("entityId"), str)
            or not document["entityId"]
        ):
            return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
        return QueryAttempt.branch_result(
            "found", VendorSummary(input.vendor_id, document["entityId"]), Receipt()
        )


class CreateCustomerOperation(_Mutation):
    """Create a company customer, confirming ambiguous outcomes by external ID."""

    _definition = definitions.CREATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: CreateCustomerInput) -> MutationAttempt[CustomerSummary]:
        """Return the created customer or the fenced outcome."""
        return await _create_record(self.client, call, self._definition, "customer", input, CustomerSummary)


class CreateVendorOperation(_Mutation):
    """Create a company vendor, confirming ambiguous outcomes by external ID."""

    _definition = definitions.CREATE_VENDOR_DEFINITION

    async def invoke(self, call: Call, input: CreateVendorInput) -> MutationAttempt[VendorSummary]:
        """Return the created vendor or the fenced outcome."""
        return await _create_record(self.client, call, self._definition, "vendor", input, VendorSummary)


class UpdateCustomerOperation(_Mutation):
    """Replace a customer's displayed entity ID."""

    _definition = definitions.UPDATE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: UpdateCustomerInput) -> MutationAttempt[CustomerSummary]:
        """Return the customer identity after a confirmed replacement."""
        return await _write_record(
            self.client,
            call,
            "customer",
            input.customer_id,
            CustomerSummary,
            entity_id=input.entity_id,
        )


class UpdateVendorOperation(_Mutation):
    """Replace a vendor's displayed entity ID."""

    _definition = definitions.UPDATE_VENDOR_DEFINITION

    async def invoke(self, call: Call, input: UpdateVendorInput) -> MutationAttempt[VendorSummary]:
        """Return the vendor identity after a confirmed replacement."""
        return await _write_record(
            self.client,
            call,
            "vendor",
            input.vendor_id,
            VendorSummary,
            entity_id=input.entity_id,
        )


class DeleteCustomerOperation(_Mutation):
    """Delete a customer by its internal ID."""

    _definition = definitions.DELETE_CUSTOMER_DEFINITION

    async def invoke(self, call: Call, input: GetCustomerInput) -> MutationAttempt[CustomerSummary]:
        """Return the deleted customer's internal ID."""
        return await _write_record(self.client, call, "customer", input.customer_id, CustomerSummary)


class DeleteVendorOperation(_Mutation):
    """Delete a vendor by its internal ID."""

    _definition = definitions.DELETE_VENDOR_DEFINITION

    async def invoke(self, call: Call, input: GetVendorInput) -> MutationAttempt[VendorSummary]:
        """Return the deleted vendor's internal ID."""
        return await _write_record(self.client, call, "vendor", input.vendor_id, VendorSummary)


async def _list_records(
    client: Client,
    call: Call,
    resource: str,
    limit: int,
    offset: int,
    empty: _Page,
    build: Callable[[list[str], int, bool], _Page],
) -> QueryAttempt[_Page]:
    operation = call.operation.operation_id
    if not 1 <= limit <= 1000 or not 0 <= offset <= (1 << 63) - 1 or offset % limit:
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION)
    result = await client.get(call, f"{_RECORD_PATH}{resource}?limit={limit}&offset={offset}")
    if result.error == "credential":
        return _query_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if _unavailable(result):
        return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), result.retry_after)
    if result.status != 200:
        return _query_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    document = _document(result.body)
    if document is None:
        return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
    items, total, more = document.get("items"), document.get("totalResults"), document.get("hasMore")
    total = 0 if total is None else total
    more = False if more is None else more
    if (
        type(total) is not int
        or not 0 <= total <= (1 << 63) - 1
        or type(more) is not bool
        or not isinstance(items, list)
        or any(not isinstance(item, dict) or not _valid_id(item.get("id")) for item in items)
    ):
        return _query_branch(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
    return QueryAttempt.branch_result("listed", build([item["id"] for item in items], total, more), Receipt())


async def _create_record(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    resource: str,
    input: CreateCustomerInput | CreateVendorInput,
    build: type[_Summary],
) -> MutationAttempt[_Summary]:
    operation, empty = call.operation.operation_id, build()
    if (
        not _valid_entity(input.entity_id)
        or not _valid_entity(input.company_name)
        or ((resource == "customer" or input.subsidiary_id != "") and not _valid_id(input.subsidiary_id))
    ):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.AVAILABILITY)
    path = _RECORD_PATH + resource
    external_id = "dex-" + str(call.id)
    if decision.kind != DecisionKind.SEND_ALLOWED:
        result = await client.get(call, path + "/eid:" + quote(external_id, safe=""))
        recovered = _resolve_create(
            result,
            empty,
            build,
            operation,
            input.entity_id,
            decision.kind == DecisionKind.READ_BACK_REQUIRED
            or decision.prior_send_upper_bound >= call.max_sends,
        )
        if recovered is not None:
            return recovered
    payload: dict[str, Any] = {
        "entityId": input.entity_id,
        "companyName": input.company_name,
        "externalId": external_id,
    }
    if input.subsidiary_id:
        payload["subsidiary"] = {"id": input.subsidiary_id}

    async def send(_: datetime) -> Exchange:
        return await client.request(call, "POST", path, payload)

    try:
        result = await fence.dispatch(send)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _retry(operation, FailureKind.TRANSPORT)
    return await _created_record(
        result, fence, decision.prior_send_upper_bound, operation, path, input.entity_id, build
    )


def _resolve_create(
    result: Exchange,
    empty: _Summary,
    build: type[_Summary],
    operation: str,
    entity_id: str,
    at_cap: bool,
) -> MutationAttempt[_Summary] | None:
    if result.status == 200:
        document = _document(result.body)
        if document and _valid_id(document.get("id")) and document.get("entityId") == entity_id:
            return _confirmed("created", build(document["id"], entity_id))
        if at_cap:
            return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.PROTOCOL), Receipt())
        return _retry(operation, FailureKind.PROTOCOL)
    if _unavailable(result):
        return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
    if at_cap:
        return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.TRANSPORT), Receipt())
    if result.status != 404:
        return _retry(operation, FailureKind.TRANSPORT, result.retry_after)
    return None


async def _created_record(
    result: Exchange,
    fence: Fence,
    prior_sends: int,
    operation: str,
    path: str,
    entity_id: str,
    build: type[_Summary],
) -> MutationAttempt[_Summary]:
    try:
        if result.error == "credential":
            if prior_sends or result.status:
                return _retry(operation, FailureKind.AUTHENTICATION)
            await fence.record_not_sent()
            return _mutation_branch(operation, "defect", build(), FailureKind.AUTHENTICATION)
        if result.status in (429, 503):
            await fence.record_can_resend()
            return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
        if _unavailable(result):
            return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
        if result.status != 204:
            if not _definite_refusal(result):
                return _retry(operation, FailureKind.TRANSPORT, result.retry_after)
            if prior_sends:
                return _retry(operation, FailureKind.TRANSPORT)
            await fence.record_can_resend()
            return _mutation_branch(operation, "providerRejected", build(), FailureKind.PROVIDER_REJECTION)
    except (CheckpointError, DispatchNotAllowedError):
        return _retry(operation, FailureKind.AVAILABILITY)
    created_id = _location_id(result.location, path)
    if result.body or not created_id:
        return _retry(operation, FailureKind.PROTOCOL)
    try:
        await fence.record_provider_id(created_id)
    except CheckpointError:
        pass  # The validated Location already confirms creation.
    return _confirmed("created", build(created_id, entity_id))


async def _write_record(
    client: Client,
    call: Call,
    resource: str,
    record_id: str,
    build: type[_Summary],
    *,
    entity_id: str | None = None,
) -> MutationAttempt[_Summary]:
    operation, empty = call.operation.operation_id, build()
    if not _valid_id(record_id) or (entity_id is not None and not _valid_entity(entity_id)):
        return _mutation_branch(operation, "defect", empty, FailureKind.VALIDATION)
    path = _RECORD_PATH + resource + "/" + record_id
    if entity_id is None:
        result = await client.request(call, "DELETE", path)
    else:
        result = await client.request(call, "PATCH", path, {"entityId": entity_id})
    if result.error == "credential":
        if result.status:
            return _retry(operation, FailureKind.AUTHENTICATION)
        return _mutation_branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if _unavailable(result):
        return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
    if result.status != 204:
        if not _definite_refusal(result):
            return _retry(operation, FailureKind.TRANSPORT, result.retry_after)
        if result.status == 404:
            return _mutation_branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
        return _mutation_branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if result.body:
        return _retry(operation, FailureKind.PROTOCOL)
    return _confirmed("deleted" if entity_id is None else "updated", build(record_id, entity_id or ""))


def _unavailable(result: Exchange) -> bool:
    return (
        (bool(result.error) and result.error != "credential")
        or result.status in (408, 429)
        or result.status >= 500
    )


def _definite_refusal(result: Exchange) -> bool:
    if result.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    fields = _document(result.body)
    return bool(
        fields
        and fields.get("id") in (None, "")
        and fields.get("externalId") in (None, "")
        and isinstance(fields.get("detail"), str)
        and fields["detail"].strip()
    )


def _valid_id(value: object) -> bool:
    return isinstance(value, str) and _CUSTOMER_ID_PATTERN.fullmatch(value) is not None


def _valid_entity(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 256


def _location_id(location: str, path: str) -> str:
    try:
        encoded = urlsplit(location).path
        if re.search(r"%(?![0-9A-Fa-f]{2})", encoded):
            return ""
        record_id = unquote(encoded, errors="strict").removeprefix(path + "/")
    except (ValueError, UnicodeError):
        return ""
    return record_id if _valid_id(record_id) else ""


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "oracle-netsuite", operation, "Oracle NetSuite record request failed: " + kind.value)


def _query_branch(operation: str, branch: str, value: _Output, kind: FailureKind) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind))


def _mutation_branch(
    operation: str, branch: str, value: _Summary, kind: FailureKind
) -> MutationAttempt[_Summary]:
    return MutationAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)


def _confirmed(branch: str, output: _Summary) -> MutationAttempt[_Summary]:
    return MutationAttempt.branch_result(branch, output, Receipt(provider_object_id=output.id))
