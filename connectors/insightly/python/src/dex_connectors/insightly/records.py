# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Queries and bounded writes for Insightly primary CRM records."""

import json
import re
from functools import partial
from typing import TYPE_CHECKING, Any, TypeGuard, TypeVar
from urllib.parse import urlencode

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
    WriteWindowTimeoutError,
)

from ._generated import definitions
from .models import (
    CreateRecordInput,
    DeletedRecord,
    DeleteRecordInput,
    GetRecordInput,
    ListRecordsInput,
    Record,
    RecordsPage,
    SearchRecordsInput,
    UpdateRecordInput,
)

if TYPE_CHECKING:
    from datetime import datetime

    from .client import Client, Exchange

_Output = TypeVar("_Output")
_RECORD_TYPES = {
    "contacts": ("/Contacts", "CONTACT_ID"),
    "leads": ("/Leads", "LEAD_ID"),
    "organisations": ("/Organisations", "ORGANISATION_ID"),
    "opportunities": ("/Opportunities", "OPPORTUNITY_ID"),
    "projects": ("/Projects", "PROJECT_ID"),
    "tasks": ("/Tasks", "TASK_ID"),
}
_FIELD_NAME = re.compile(r"[A-Z][A-Z0-9_]{0,99}")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class ListRecordsOperation:
    """List one page of a supported CRM record type."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated list Query."""
        return definitions.LIST_RECORDS_DEFINITION

    async def invoke(self, call: Call, input: ListRecordsInput) -> QueryAttempt[RecordsPage]:
        """Validate the page and keep all provider fields."""
        operation = "listRecords"
        resource = _RECORD_TYPES.get(input.record_type)
        if resource is None or not _valid_page(input.top, input.skip):
            return _query_failure(operation, "defect", RecordsPage(), FailureKind.VALIDATION)
        query = urlencode({"skip": input.skip, "top": input.top})
        return await _read_page(
            self.client, call, operation, resource[0] + "?" + query, input.record_type, "listed"
        )


class GetRecordOperation:
    """Read one primary CRM record by ID."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated record Query."""
        return definitions.GET_RECORD_DEFINITION

    async def invoke(self, call: Call, input: GetRecordInput) -> QueryAttempt[Record]:
        """Read a record with its provider field graph."""
        from .client import _Outcome

        operation = "getRecord"
        empty = Record("", fields={})
        resource = _RECORD_TYPES.get(input.record_type)
        if resource is None or not _valid_id(input.id):
            return _query_failure(operation, "defect", empty, FailureKind.VALIDATION)
        result = await self.client.get(call, operation, f"{resource[0]}/{input.id}", True)
        if isinstance(result, _Outcome):
            return result.with_empty(empty)
        record = _record(input.record_type, result)
        if record is None:
            return _query_failure(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
        return QueryAttempt.branch_result("found", record, Receipt())


class SearchRecordsOperation:
    """Search one CRM resource for a matching field."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated search Query."""
        return definitions.SEARCH_RECORDS_DEFINITION

    async def invoke(self, call: Call, input: SearchRecordsInput) -> QueryAttempt[RecordsPage]:
        """Return one page of exact matches."""
        operation = "searchRecords"
        resource = _RECORD_TYPES.get(input.record_type)
        if (
            resource is None
            or not _FIELD_NAME.fullmatch(input.field_name)
            or not input.field_value
            or not _valid_page(input.top, input.skip)
        ):
            return _query_failure(operation, "defect", RecordsPage(), FailureKind.VALIDATION)
        query = urlencode(
            {
                "field_name": input.field_name,
                "field_value": input.field_value,
                "skip": input.skip,
                "top": input.top,
            }
        )
        return await _read_page(
            self.client, call, operation, resource[0] + "/Search?" + query, input.record_type, "searched"
        )


class CreateRecordOperation:
    """Create a CRM record with a durable send cap."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated bounded create Mutation."""
        return definitions.CREATE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateRecordInput) -> IdempotencyKey:
        """Use the stable Dex call ID."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateRecordInput) -> MutationAttempt[Record]:
        """Dispatch once in this attempt and recover any recorded provider ID."""
        operation = "createRecord"
        resource = _RECORD_TYPES.get(input.record_type)
        if resource is None or not _valid_fields(input.fields, resource[1]):
            return _write_failure(operation, "defect", Record("", fields={}), FailureKind.VALIDATION)
        body = _encode(input.fields)
        if body is None:
            return _write_failure(operation, "defect", Record("", fields={}), FailureKind.LOCAL_DEFECT)
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _write_failure(operation, "defect", Record("", fields={}), FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(operation, FailureKind.TRANSPORT)
        if decision.marker is not None and decision.marker.provider_id:
            provider_id = decision.marker.provider_id
            result = await self.client.request(call, "GET", f"{resource[0]}/{provider_id}")
            if result.status == 200 and not result.error:
                record = _record(input.record_type, _decode(result.body))
                if record is not None and str(record.id) == provider_id:
                    return MutationAttempt.branch_result("created", record, Receipt())
            if decision.kind != DecisionKind.READ_BACK_REQUIRED:
                return _retry(operation, FailureKind.TRANSPORT)
            return _uncertain(FailureKind.TRANSPORT)
        if decision.kind not in (DecisionKind.SEND_ALLOWED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            return _uncertain(FailureKind.TRANSPORT)
        prior_sends = decision.prior_send_upper_bound
        try:
            result = await fence.dispatch(partial(self._send, call, resource[0], body))
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _retry(operation, FailureKind.AVAILABILITY)
        except WriteWindowTimeoutError:
            return _unknown_create(call, prior_sends, FailureKind.TRANSPORT)
        return await self._accepted(call, input, fence, prior_sends, result)

    async def _send(self, call: Call, path: str, body: bytes, deadline: "datetime") -> "Exchange":
        return await self.client.request(call, "POST", path, body)

    async def _accepted(
        self,
        call: Call,
        input: CreateRecordInput,
        fence: Fence,
        prior_sends: int,
        result: "Exchange",
    ) -> MutationAttempt[Record]:
        operation = "createRecord"
        if result.status in (429, 503) or (result.error == "request" and result.before_dispatch):
            if not await _record_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
            if result.error == "request":
                kind = FailureKind.TRANSPORT
            return _retry(operation, kind, result.retry_after)
        if result.status == 408 or result.status >= 500 or result.error == "request":
            return _unknown_create(call, prior_sends, FailureKind.AVAILABILITY, result.retry_after)
        if result.error == "credential":
            if not await _record_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            if prior_sends:
                return _retry(operation, FailureKind.AUTHENTICATION)
            return _write_failure(operation, "defect", Record("", fields={}), FailureKind.AUTHENTICATION)
        if not 200 <= result.status < 300:
            if prior_sends or not _definite_refusal(result):
                return _unknown_create(call, prior_sends, FailureKind.TRANSPORT)
            if not await _record_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            return _write_failure(
                operation, "providerRejected", Record("", fields={}), FailureKind.PROVIDER_REJECTION
            )
        if result.error or result.status != 201:
            return _unknown_create(call, prior_sends, FailureKind.PROTOCOL)
        record = _record(input.record_type, _decode(result.body))
        if record is None:
            return _unknown_create(call, prior_sends, FailureKind.PROTOCOL)
        try:
            await fence.record_provider_id(str(record.id))
        except CheckpointError:
            # The provider already confirmed creation.
            pass
        return MutationAttempt.branch_result("created", record, Receipt())


class UpdateRecordOperation:
    """Set selected fields on an existing CRM record."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update Mutation."""
        return definitions.UPDATE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateRecordInput) -> IdempotencyKey:
        """Use the stable Dex call ID."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateRecordInput) -> MutationAttempt[Record]:
        """Repeat the same field values and verify the returned record ID."""
        operation = "updateRecord"
        empty = Record("", fields={})
        resource = _RECORD_TYPES.get(input.record_type)
        if resource is None or not _valid_id(input.id) or not _valid_fields(input.fields, resource[1]):
            return _write_failure(operation, "defect", empty, FailureKind.VALIDATION)
        body = _encode({**(input.fields or {}), resource[1]: input.id})
        if body is None:
            return _write_failure(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        result = await self.client.request(call, "PUT", resource[0], body)
        failed = _classify_write(operation, empty, result, has_not_found=True)
        if failed is not None:
            return failed
        if result.error:
            return _retry(operation, FailureKind.TRANSPORT)
        record = _record(input.record_type, _decode(result.body))
        if record is None or record.id != input.id:
            return _retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result("updated", record, Receipt())


class DeleteRecordOperation:
    """Delete a CRM record or confirm that it is already absent."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated delete Mutation."""
        return definitions.DELETE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteRecordInput) -> IdempotencyKey:
        """Use the stable Dex call ID."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteRecordInput) -> MutationAttempt[DeletedRecord]:
        """Treat only evidenced absence as a successful delete."""
        operation = "deleteRecord"
        empty = DeletedRecord("")
        resource = _RECORD_TYPES.get(input.record_type)
        if resource is None or not _valid_id(input.id):
            return _write_failure(operation, "defect", empty, FailureKind.VALIDATION)
        result = await self.client.request(call, "DELETE", f"{resource[0]}/{input.id}")
        if (result.status == 404 and _definite_refusal(result)) or (
            200 <= result.status < 300 and not result.error
        ):
            return MutationAttempt.branch_result(
                "deleted", DeletedRecord(input.record_type, input.id), Receipt()
            )
        failed = _classify_write(operation, empty, result)
        return failed if failed is not None else _retry(operation, FailureKind.TRANSPORT)


async def _read_page(
    client: "Client",
    call: Call,
    operation: str,
    path: str,
    record_type: str,
    branch: str,
) -> QueryAttempt[RecordsPage]:
    from .client import _Outcome

    response = await client.get(call, operation, path, False)
    empty = RecordsPage()
    if isinstance(response, _Outcome):
        return response.with_empty(empty)
    invalid = _query_failure(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
    if not isinstance(response, list):
        return invalid
    records = []
    for value in response:
        record = _record(record_type, value)
        if record is None:
            return invalid
        records.append(record)
    return QueryAttempt.branch_result(branch, RecordsPage(tuple(records)), Receipt())


def _record(record_type: str, document: Any) -> Record | None:
    if not isinstance(document, dict):
        return None
    record_id = document.get(_RECORD_TYPES[record_type][1])
    return Record(record_type, record_id, document) if _valid_id(record_id) else None


def _valid_id(value: Any) -> TypeGuard[int]:
    return type(value) is int and 0 < value <= (1 << 63) - 1


def _valid_page(top: int, skip: int) -> bool:
    return type(top) is int and 1 <= top <= 500 and type(skip) is int and 0 <= skip <= (1 << 63) - 1


def _valid_fields(fields: dict[str, Any] | None, id_field: str) -> bool:
    return (
        fields is not None
        and 1 <= len(fields) <= 100
        and all(name != id_field and _FIELD_NAME.fullmatch(name) for name in fields)
    )


def _encode(value: Any) -> bytes | None:
    try:
        return json.dumps(value, allow_nan=False, separators=(",", ":")).encode()
    except (TypeError, ValueError, RecursionError):
        return None


def _decode(body: bytes) -> Any:
    try:
        return json.loads(body)
    except (ValueError, RecursionError):
        return None


def _definite_refusal(result: "Exchange") -> bool:
    if result.error or result.status not in _REFUSAL_STATUSES:
        return False
    body = _decode(result.body)
    if not isinstance(body, dict) or len(body) != 1:
        return False
    errors = next(iter(body.values())) if next(iter(body)).lower() == "errors" else None
    if not isinstance(errors, list) or not errors:
        return False
    first_message = ""
    for index, entry in enumerate(errors):
        if entry is None:
            continue
        if not isinstance(entry, dict):
            return False
        for key, message in entry.items():
            if key.lower() != "message" or message is None:
                continue
            if not isinstance(message, str):
                return False
            if index == 0:
                first_message = message
    return bool(first_message)


def _classify_write(
    operation: str,
    empty: _Output,
    result: "Exchange",
    *,
    has_not_found: bool = False,
) -> MutationAttempt[_Output] | None:
    if result.error == "credential":
        return _write_failure(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if result.error == "request":
        return _retry(operation, FailureKind.TRANSPORT)
    if result.status == 429:
        return _retry(operation, FailureKind.RATE_LIMIT, result.retry_after)
    if result.status == 408 or result.status >= 500:
        return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
    if 200 <= result.status < 300:
        return None
    if not _definite_refusal(result):
        return _retry(operation, FailureKind.AVAILABILITY, result.retry_after)
    if has_not_found and result.status == 404:
        return _write_failure(operation, "notFound", empty, FailureKind.NOT_FOUND)
    return _write_failure(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _unknown_create(
    call: Call, prior_sends: int, kind: FailureKind, delay: float = 0
) -> MutationAttempt[Record]:
    if prior_sends + 1 < call.max_sends:
        return _retry("createRecord", kind, delay)
    return _uncertain(kind)


def _uncertain(kind: FailureKind) -> MutationAttempt[Record]:
    return MutationAttempt.uncertain(
        Record("", fields={}),
        Failure(kind, "insightly", "createRecord", "create could not be confirmed"),
        Receipt(),
    )


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)


def _query_failure(operation: str, branch: str, empty: _Output, kind: FailureKind) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _write_failure(
    operation: str, branch: str, empty: _Output, kind: FailureKind
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _failure(operation: str, kind: FailureKind) -> Failure:
    messages = {
        FailureKind.VALIDATION: "CRM record input is invalid",
        FailureKind.LOCAL_DEFECT: "CRM record request could not be prepared",
        FailureKind.AUTHENTICATION: "connection credentials are unavailable",
        FailureKind.TRANSPORT: "Insightly request could not be confirmed",
        FailureKind.PROTOCOL: "Insightly returned invalid record JSON",
        FailureKind.RATE_LIMIT: "Insightly rate limited the request",
        FailureKind.AVAILABILITY: "Insightly is temporarily unavailable",
        FailureKind.NOT_FOUND: "Insightly did not find the record",
        FailureKind.PROVIDER_REJECTION: "Insightly rejected the operation",
    }
    return Failure(kind, "insightly", operation, messages[kind])
