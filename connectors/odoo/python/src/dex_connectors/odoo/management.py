# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Manage Odoo contacts, CRM opportunities, and selected model records."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime
from typing import Generic, TypeVar, cast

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

from ._generated import definitions as contracts
from ._generated import models
from .client import Client, _Exchange, _valid_name_pattern

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Row = TypeVar("_Row", models.Contact, models.Opportunity, models.Record)
_CONTACT_FIELDS = ("id", "name", "email", "phone")
_OPPORTUNITY_FIELDS = ("id", "name", "email_from", "phone")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_SENSITIVE_FIELDS = ("password", "secret", "token", "api_key", "private_key", "credential")


class _Operation(Generic[_Input, _Output]):
    operation: str

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Odoo client is required")
        self.client = client

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "odoo", self.operation, message)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return self.contract

    def _branch(self, branch: str, empty: _Output, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, empty, Receipt(), self._failure(kind, message))

    def _defect(self, empty: _Output) -> QueryAttempt[_Output]:
        return self._branch("defect", empty, FailureKind.VALIDATION, "Odoo query input is invalid")

    async def _query(
        self,
        call: Call,
        model: str,
        method: str,
        payload: dict[str, object],
        empty: _Output,
        decode: Callable[[bytes], _Output | None],
        branch: str,
    ) -> QueryAttempt[_Output]:
        exchange = await self.client._call_model(call, model, method, _encode(payload))
        if exchange.error == "credential":
            return self._branch(
                "defect", empty, FailureKind.AUTHENTICATION, "Odoo credentials are unavailable"
            )
        retry = _transient(exchange)
        if retry is not None:
            kind, message, delay = retry
            return QueryAttempt.retry(self._failure(kind, message), delay)
        if exchange.status != 200:
            return self._branch(
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"Odoo rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return self._branch(
                "invalidResponse",
                empty,
                FailureKind.RESPONSE_TOO_LARGE,
                "Odoo response exceeded the configured limit",
            )
        if exchange.error:
            return QueryAttempt.retry(self._failure(FailureKind.TRANSPORT, "Odoo response was interrupted"))
        try:
            value = decode(exchange.body)
        except (ValueError, RecursionError):
            return self._branch("invalidResponse", empty, FailureKind.PROTOCOL, "Odoo returned invalid data")
        if value is None:
            return self._branch("notFound", empty, FailureKind.NOT_FOUND, "Odoo record was not found")
        return QueryAttempt.branch_result(branch, value, Receipt())


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Keep the call identity stable across retries."""
        return IdempotencyKey(call_id)

    def _branch(
        self, branch: str, empty: _Output, kind: FailureKind, message: str
    ) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, empty, Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _defect(self, empty: _Output) -> MutationAttempt[_Output]:
        return self._branch("defect", empty, FailureKind.VALIDATION, "Odoo write input is invalid")

    async def _write(
        self,
        call: Call,
        model: str,
        method: str,
        payload: dict[str, object],
        empty: _Output,
        result: _Output,
        branch: str,
    ) -> MutationAttempt[_Output]:
        exchange = await self.client._call_model(call, model, method, _encode(payload))
        if exchange.error == "credential":
            return self._branch(
                "defect", empty, FailureKind.AUTHENTICATION, "Odoo credentials are unavailable"
            )
        retry = _transient(exchange)
        if retry is not None:
            return self._retry(*retry)
        if exchange.status != 200:
            if _definite_refusal(exchange):
                if exchange.status == 404:
                    return self._branch("notFound", empty, FailureKind.NOT_FOUND, "Odoo record was not found")
                return self._branch(
                    "providerRejected",
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"Odoo rejected HTTP {exchange.status}",
                )
            return self._retry(FailureKind.TRANSPORT, "Odoo write outcome is unknown", exchange.retry_after)
        if exchange.error == "too_large":
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Odoo response exceeded the configured limit")
        if exchange.error:
            return self._retry(FailureKind.TRANSPORT, "Odoo response was interrupted")
        if exchange.body.strip() != b"true":
            return self._retry(FailureKind.PROTOCOL, "Odoo did not confirm the write")
        return MutationAttempt.branch_result(branch, result, Receipt())

    async def _create(
        self,
        call: Call,
        model: str,
        values: dict[str, object],
        empty: _Output,
        output: Callable[[int], _Output],
    ) -> MutationAttempt[_Output]:
        body = _encode({"vals_list": [values]})
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._branch(
                "defect", empty, FailureKind.LOCAL_DEFECT, "Dispatch checkpoint is unavailable"
            )
        decision = await fence.decide()
        checkpoint = self._failure(FailureKind.AVAILABILITY, "Dispatch checkpoint is unavailable")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(checkpoint)
        prior = decision.prior_send_upper_bound
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._unknown(empty, False, FailureKind.TRANSPORT)
        api_key = await self.client._resolve_api_key(call)
        if not api_key and not prior:
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return MutationAttempt.retry(checkpoint)
            return self._branch(
                "defect", empty, FailureKind.AUTHENTICATION, "Odoo credentials are unavailable"
            )

        async def send(_: datetime) -> _Exchange:
            if not api_key:
                return _Exchange(error="credential")
            return await self.client._send_model(model, "create", body, api_key)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return MutationAttempt.retry(checkpoint)
        can_resend = prior + 1 < call.max_sends
        if exchange.error == "credential":
            return self._retry(FailureKind.AUTHENTICATION, "Odoo credentials are unavailable for resend")
        if exchange.status in (429, 503):
            if not await _record_refusal(fence):
                return MutationAttempt.retry(checkpoint)
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Odoo temporarily rejected the create", exchange.retry_after)
        if exchange.error or exchange.status >= 500:
            return self._unknown(empty, can_resend, FailureKind.AVAILABILITY, exchange.retry_after)
        if exchange.status != 200:
            if not _definite_refusal(exchange):
                return self._unknown(empty, can_resend, FailureKind.TRANSPORT, exchange.retry_after)
            if prior:
                return self._unknown(empty, can_resend, FailureKind.TRANSPORT)
            if not await _record_refusal(fence):
                return MutationAttempt.retry(checkpoint)
            return self._branch(
                "providerRejected", empty, FailureKind.PROVIDER_REJECTION, "Odoo rejected creation"
            )
        try:
            ids = _decode(exchange.body)
            if not isinstance(ids, list) or len(ids) != 1 or not _valid_id(ids[0]):
                raise ValueError("Creation ID is invalid")
        except (ValueError, RecursionError):
            return self._unknown(empty, can_resend, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result("created", output(cast(int, ids[0])), Receipt())

    def _unknown(
        self,
        empty: _Output,
        can_resend: bool,
        kind: FailureKind,
        delay: float = 0,
    ) -> MutationAttempt[_Output]:
        failure = self._failure(kind, "Odoo creation may have succeeded")
        if can_resend:
            return MutationAttempt.retry(failure, delay)
        return MutationAttempt.uncertain(empty, failure, Receipt())


async def _record_refusal(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _transient(exchange: _Exchange) -> tuple[FailureKind, str, float] | None:
    if exchange.error == "request":
        return FailureKind.TRANSPORT, "Odoo request failed", 0
    if exchange.status == 429:
        return FailureKind.RATE_LIMIT, "Odoo rate limited the request", exchange.retry_after
    if exchange.status == 408 or exchange.status >= 500:
        return FailureKind.AVAILABILITY, "Odoo is unavailable", exchange.retry_after
    return None


def _definite_refusal(exchange: _Exchange) -> bool:
    if exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        body = _decode(exchange.body)
    except (ValueError, RecursionError):
        return False
    if not isinstance(body, dict) or "result" in body or not isinstance(body.get("error"), dict):
        return False
    message = body["error"].get("message")
    return isinstance(message, str) and bool(message.strip())


def _encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def _invalid_constant(value: str) -> None:
    raise ValueError(f"Invalid JSON constant {value}")


def _decode(body: bytes) -> object:
    return cast(object, json.loads(body, parse_constant=_invalid_constant))


def _valid_id(value: object) -> bool:
    return type(value) is int and 0 < value <= 2**63 - 1


def _valid_page(limit: int, offset: int) -> bool:
    return type(limit) is int and 1 <= limit <= 100 and type(offset) is int and 0 <= offset <= 2**63 - 1


def _valid_text(value: str, length: int) -> bool:
    try:
        return (
            isinstance(value, str)
            and len(value.encode()) <= length
            and not any(character in value for character in "\x00\r\n")
        )
    except UnicodeEncodeError:
        return False


def _valid_write(name: str, email: str, phone: str) -> bool:
    return _valid_name_pattern(name) and _valid_text(email, 320) and _valid_text(phone, 64)


def _valid_model(model: str) -> bool:
    return (
        isinstance(model, str)
        and re.fullmatch(r"[a-z][a-z0-9_.]{1,127}", model) is not None
        and ".." not in model
        and not model.endswith(".")
        and (model in {"res.partner", "crm.lead", "mail.activity"} or model.startswith("x_"))
    )


def _valid_field(field: str) -> bool:
    return (
        isinstance(field, str)
        and re.fullmatch(r"[a-z][a-z0-9_]{0,127}", field) is not None
        and field != "id"
        and not any(sensitive in field for sensitive in _SENSITIVE_FIELDS)
    )


def _valid_fields(fields: tuple[str, ...] | None) -> bool:
    return (
        isinstance(fields, (tuple, list))
        and 1 <= len(fields) <= 20
        and all(_valid_field(field) for field in fields)
        and len(set(fields)) == len(fields)
    )


def _valid_values(values: dict[str, object] | None) -> bool:
    if not isinstance(values, dict) or not 1 <= len(values) <= 20:
        return False
    try:
        return all(_valid_field(field) and len(_encode(value)) <= 65536 for field, value in values.items())
    except (TypeError, ValueError, RecursionError):
        return False


def _optional_string(value: object) -> str:
    if value is None or value is False:
        return ""
    if not isinstance(value, str):
        raise ValueError("Odoo communication field is invalid")
    return value


def _named_fields(row: dict[str, object], email_field: str) -> tuple[int, str, str, str]:
    name = row.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("Odoo record name is missing")
    return (
        cast(int, row["id"]),
        name,
        _optional_string(row.get(email_field)),
        _optional_string(row.get("phone")),
    )


def _contact(row: dict[str, object]) -> models.Contact:
    return models.Contact(*_named_fields(row, "email"))


def _opportunity(row: dict[str, object]) -> models.Opportunity:
    return models.Opportunity(*_named_fields(row, "email_from"))


def _record(row: dict[str, object], fields: tuple[str, ...]) -> models.Record:
    if any(field not in row for field in fields):
        raise ValueError("Odoo omitted a selected field")
    return models.Record(cast(int, row["id"]), {field: row[field] for field in fields})


def _decode_rows(body: bytes, limit: int, decode: Callable[[dict[str, object]], _Row]) -> tuple[_Row, ...]:
    raw = _decode(body)
    if not isinstance(raw, list) or len(raw) > limit:
        raise ValueError("Odoo record page is invalid")
    rows: list[_Row] = []
    for row in raw:
        if not isinstance(row, dict) or not _valid_id(row.get("id")):
            raise ValueError("Odoo record ID is invalid")
        rows.append(decode(row))
    return tuple(rows)


def _decode_one(body: bytes, expected_id: int, decode: Callable[[dict[str, object]], _Row]) -> _Row | None:
    rows = _decode_rows(body, 1, decode)
    if not rows:
        return None
    if rows[0].id != expected_id:
        raise ValueError("Odoo returned an unexpected record ID")
    return rows[0]


class ListContactsOperation(_Query[models.ListContactsInput, models.ContactsPage]):
    """List a bounded page of Odoo contacts."""

    operation = "listContacts"
    contract = contracts.LIST_CONTACTS_DEFINITION

    async def invoke(self, call: Call, input: models.ListContactsInput) -> QueryAttempt[models.ContactsPage]:
        """List a bounded page of Odoo contacts."""
        if not (_valid_page(input.limit, input.offset)):
            return self._defect(models.ContactsPage())
        payload = {"domain": [], "fields": _CONTACT_FIELDS, "limit": input.limit, "offset": input.offset}
        return await self._query(
            call,
            "res.partner",
            "search_read",
            payload,
            models.ContactsPage(),
            lambda body: models.ContactsPage(_decode_rows(body, input.limit, _contact)),
            "listed",
        )


class GetContactOperation(_Query[models.GetContactInput, models.Contact]):
    """Read one Odoo contact by numeric ID."""

    operation = "getContact"
    contract = contracts.GET_CONTACT_DEFINITION

    async def invoke(self, call: Call, input: models.GetContactInput) -> QueryAttempt[models.Contact]:
        """Read one Odoo contact by numeric ID."""
        if not (_valid_id(input.id)):
            return self._defect(models.Contact())
        payload: dict[str, object] = {"ids": [input.id], "fields": _CONTACT_FIELDS}
        return await self._query(
            call,
            "res.partner",
            "read",
            payload,
            models.Contact(),
            lambda body: _decode_one(body, input.id, _contact),
            "found",
        )


class CreateContactOperation(_Mutation[models.CreateContactInput, models.CreatedContact]):
    """Create one Odoo contact."""

    operation = "createContact"
    contract = contracts.CREATE_CONTACT_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateContactInput
    ) -> MutationAttempt[models.CreatedContact]:
        """Create one Odoo contact."""
        if not (_valid_write(input.name, input.email, input.phone)):
            return self._defect(models.CreatedContact())
        values: dict[str, object] = {"name": input.name, "email": input.email, "phone": input.phone}
        return await self._create(call, "res.partner", values, models.CreatedContact(), models.CreatedContact)


class UpdateContactOperation(_Mutation[models.UpdateContactInput, models.UpdatedContact]):
    """Set a contact's name, email, and phone."""

    operation = "updateContact"
    contract = contracts.UPDATE_CONTACT_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpdateContactInput
    ) -> MutationAttempt[models.UpdatedContact]:
        """Set a contact's name, email, and phone."""
        if not (_valid_id(input.id) and _valid_write(input.name, input.email, input.phone)):
            return self._defect(models.UpdatedContact())
        values: dict[str, object] = {"name": input.name, "email": input.email, "phone": input.phone}
        return await self._write(
            call,
            "res.partner",
            "write",
            {"ids": [input.id], "vals": values},
            models.UpdatedContact(),
            models.UpdatedContact(input.id),
            "updated",
        )


class DeleteContactOperation(_Mutation[models.DeleteContactInput, models.DeletedContact]):
    """Delete one Odoo contact."""

    operation = "deleteContact"
    contract = contracts.DELETE_CONTACT_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteContactInput
    ) -> MutationAttempt[models.DeletedContact]:
        """Delete one Odoo contact."""
        if not (_valid_id(input.id)):
            return self._defect(models.DeletedContact())
        return await self._write(
            call,
            "res.partner",
            "unlink",
            {"ids": [input.id]},
            models.DeletedContact(),
            models.DeletedContact(input.id),
            "deleted",
        )


class ListOpportunitiesOperation(_Query[models.ListOpportunitiesInput, models.OpportunitiesPage]):
    """List a bounded page of CRM opportunities."""

    operation = "listOpportunities"
    contract = contracts.LIST_OPPORTUNITIES_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListOpportunitiesInput
    ) -> QueryAttempt[models.OpportunitiesPage]:
        """List a bounded page of CRM opportunities."""
        if not (_valid_page(input.limit, input.offset)):
            return self._defect(models.OpportunitiesPage())
        payload = {
            "domain": [["type", "=", "opportunity"]],
            "fields": _OPPORTUNITY_FIELDS,
            "limit": input.limit,
            "offset": input.offset,
        }
        return await self._query(
            call,
            "crm.lead",
            "search_read",
            payload,
            models.OpportunitiesPage(),
            lambda body: models.OpportunitiesPage(_decode_rows(body, input.limit, _opportunity)),
            "listed",
        )


class GetOpportunityOperation(_Query[models.GetOpportunityInput, models.Opportunity]):
    """Read one CRM opportunity."""

    operation = "getOpportunity"
    contract = contracts.GET_OPPORTUNITY_DEFINITION

    async def invoke(self, call: Call, input: models.GetOpportunityInput) -> QueryAttempt[models.Opportunity]:
        """Read one CRM opportunity."""
        if not (_valid_id(input.id)):
            return self._defect(models.Opportunity())
        payload: dict[str, object] = {"ids": [input.id], "fields": _OPPORTUNITY_FIELDS}
        return await self._query(
            call,
            "crm.lead",
            "read",
            payload,
            models.Opportunity(),
            lambda body: _decode_one(body, input.id, _opportunity),
            "found",
        )


class CreateOpportunityOperation(_Mutation[models.CreateOpportunityInput, models.CreatedOpportunity]):
    """Create one CRM opportunity."""

    operation = "createOpportunity"
    contract = contracts.CREATE_OPPORTUNITY_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateOpportunityInput
    ) -> MutationAttempt[models.CreatedOpportunity]:
        """Create one CRM opportunity."""
        if not (_valid_write(input.name, input.email_from, input.phone)):
            return self._defect(models.CreatedOpportunity())
        values: dict[str, object] = {
            "type": "opportunity",
            "name": input.name,
            "email_from": input.email_from,
            "phone": input.phone,
        }
        return await self._create(
            call, "crm.lead", values, models.CreatedOpportunity(), models.CreatedOpportunity
        )


class UpdateOpportunityOperation(_Mutation[models.UpdateOpportunityInput, models.UpdatedOpportunity]):
    """Set an opportunity's title, email, and phone."""

    operation = "updateOpportunity"
    contract = contracts.UPDATE_OPPORTUNITY_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpdateOpportunityInput
    ) -> MutationAttempt[models.UpdatedOpportunity]:
        """Set an opportunity's title, email, and phone."""
        if not (_valid_id(input.id) and _valid_write(input.name, input.email_from, input.phone)):
            return self._defect(models.UpdatedOpportunity())
        values: dict[str, object] = {"name": input.name, "email_from": input.email_from, "phone": input.phone}
        return await self._write(
            call,
            "crm.lead",
            "write",
            {"ids": [input.id], "vals": values},
            models.UpdatedOpportunity(),
            models.UpdatedOpportunity(input.id),
            "updated",
        )


class DeleteOpportunityOperation(_Mutation[models.DeleteOpportunityInput, models.DeletedOpportunity]):
    """Delete one CRM opportunity."""

    operation = "deleteOpportunity"
    contract = contracts.DELETE_OPPORTUNITY_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteOpportunityInput
    ) -> MutationAttempt[models.DeletedOpportunity]:
        """Delete one CRM opportunity."""
        if not (_valid_id(input.id)):
            return self._defect(models.DeletedOpportunity())
        return await self._write(
            call,
            "crm.lead",
            "unlink",
            {"ids": [input.id]},
            models.DeletedOpportunity(),
            models.DeletedOpportunity(input.id),
            "deleted",
        )


class ListRecordsOperation(_Query[models.ListRecordsInput, models.RecordsPage]):
    """List a bounded page of selected Odoo records."""

    operation = "listRecords"
    contract = contracts.LIST_RECORDS_DEFINITION

    async def invoke(self, call: Call, input: models.ListRecordsInput) -> QueryAttempt[models.RecordsPage]:
        """List a bounded page of selected Odoo records."""
        if not (
            _valid_model(input.model)
            and _valid_page(input.limit, input.offset)
            and _valid_fields(input.fields)
        ):
            return self._defect(models.RecordsPage())
        payload = {
            "domain": [],
            "fields": ("id", *input.fields),
            "limit": input.limit,
            "offset": input.offset,
        }
        return await self._query(
            call,
            input.model,
            "search_read",
            payload,
            models.RecordsPage(),
            lambda body: models.RecordsPage(
                _decode_rows(body, input.limit, lambda row: _record(row, input.fields))
            ),
            "listed",
        )


class GetRecordOperation(_Query[models.GetRecordInput, models.Record]):
    """Read selected fields from one Odoo record."""

    operation = "getRecord"
    contract = contracts.GET_RECORD_DEFINITION

    async def invoke(self, call: Call, input: models.GetRecordInput) -> QueryAttempt[models.Record]:
        """Read selected fields from one Odoo record."""
        if not (_valid_model(input.model) and _valid_id(input.id) and _valid_fields(input.fields)):
            return self._defect(models.Record(fields={}))
        payload: dict[str, object] = {"ids": [input.id], "fields": ("id", *input.fields)}
        return await self._query(
            call,
            input.model,
            "read",
            payload,
            models.Record(fields={}),
            lambda body: _decode_one(body, input.id, lambda row: _record(row, input.fields)),
            "found",
        )


class CreateRecordOperation(_Mutation[models.CreateRecordInput, models.CreatedRecord]):
    """Create one selected Odoo record."""

    operation = "createRecord"
    contract = contracts.CREATE_RECORD_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateRecordInput
    ) -> MutationAttempt[models.CreatedRecord]:
        """Create one selected Odoo record."""
        if not (_valid_model(input.model) and _valid_values(input.values)):
            return self._defect(models.CreatedRecord())
        values = cast(dict[str, object], input.values)
        return await self._create(call, input.model, values, models.CreatedRecord(), models.CreatedRecord)


class UpdateRecordOperation(_Mutation[models.UpdateRecordInput, models.UpdatedRecord]):
    """Set selected fields on one Odoo record."""

    operation = "updateRecord"
    contract = contracts.UPDATE_RECORD_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpdateRecordInput
    ) -> MutationAttempt[models.UpdatedRecord]:
        """Set selected fields on one Odoo record."""
        if not (_valid_model(input.model) and _valid_id(input.id) and _valid_values(input.values)):
            return self._defect(models.UpdatedRecord())
        values = cast(dict[str, object], input.values)
        return await self._write(
            call,
            input.model,
            "write",
            {"ids": [input.id], "vals": values},
            models.UpdatedRecord(),
            models.UpdatedRecord(input.id),
            "updated",
        )


class DeleteRecordOperation(_Mutation[models.DeleteRecordInput, models.DeletedRecord]):
    """Delete one selected Odoo record."""

    operation = "deleteRecord"
    contract = contracts.DELETE_RECORD_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteRecordInput
    ) -> MutationAttempt[models.DeletedRecord]:
        """Delete one selected Odoo record."""
        if not (_valid_model(input.model) and _valid_id(input.id)):
            return self._defect(models.DeletedRecord())
        return await self._write(
            call,
            input.model,
            "unlink",
            {"ids": [input.id]},
            models.DeletedRecord(),
            models.DeletedRecord(input.id),
            "deleted",
        )
