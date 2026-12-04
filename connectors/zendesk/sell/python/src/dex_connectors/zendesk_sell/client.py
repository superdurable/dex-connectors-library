# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Zendesk Sell provider operations with Go-compatible decisions."""

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import Any, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
    WriteWindowTimeoutError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CREATE_LEAD_DEFINITION,
    CREATE_RECORD_DEFINITION,
    DELETE_LEAD_DEFINITION,
    DELETE_RECORD_DEFINITION,
    GET_LEAD_DEFINITION,
    GET_RECORD_DEFINITION,
    LIST_LEADS_DEFINITION,
    LIST_RECORDS_DEFINITION,
    UPDATE_LEAD_DEFINITION,
    UPDATE_RECORD_DEFINITION,
)
from .models import (
    CreateLeadInput,
    CreateRecordInput,
    DeleteLeadInput,
    DeleteLeadOutput,
    DeleteRecordInput,
    DeleteRecordOutput,
    GetLeadInput,
    GetRecordInput,
    LeadMetadata,
    LeadsPage,
    ListLeadsInput,
    ListRecordsInput,
    RecordsPage,
    SellRecord,
    UpdateLeadInput,
    UpdateRecordInput,
)

Output = TypeVar("Output")
USER_AGENT = "Dex Connector (https://superdurable.io)"


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply a provider decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "zendesk-sell", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Zendesk Sell returned invalid JSON"
    ).with_empty(empty)


class Client:
    """Resolve the Zendesk Sell access token per call and bound provider responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Zendesk Sell configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Zendesk Sell response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Zendesk Sell timeout must be positive")
        self.base_url = validate_base_url(config.base_url or "https://api.getbase.com/v2").rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_leads(self) -> "ListLeadsOperation":
        """Bind the lead page Query."""
        return ListLeadsOperation(self)

    def get_lead(self) -> "GetLeadOperation":
        """Bind the lead metadata Query."""
        return GetLeadOperation(self)

    def list_records(self) -> "ListRecordsOperation":
        """Bind the ListRecords Query."""
        return ListRecordsOperation(self)

    def get_record(self) -> "GetRecordOperation":
        """Bind the GetRecord Query."""
        return GetRecordOperation(self)

    def create_record(self) -> "CreateRecordOperation":
        """Bind the CreateRecord Mutation."""
        return CreateRecordOperation(self)

    def update_record(self) -> "UpdateRecordOperation":
        """Bind the UpdateRecord Mutation."""
        return UpdateRecordOperation(self)

    def delete_record(self) -> "DeleteRecordOperation":
        """Bind the DeleteRecord Mutation."""
        return DeleteRecordOperation(self)

    def create_lead(self) -> "CreateLeadOperation":
        """Bind the CreateLead Mutation."""
        return CreateLeadOperation(self)

    def update_lead(self) -> "UpdateLeadOperation":
        """Bind the UpdateLead Mutation."""
        return UpdateLeadOperation(self)

    def delete_lead(self) -> "DeleteLeadOperation":
        """Bind the DeleteLead Mutation."""
        return DeleteLeadOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or classify a provider failure without retaining its body."""
        response = await self._request(call, "GET", path)
        status = response.status
        if response.error == "credential":
            return _failure(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if not status:
            return _retry_outcome(operation, FailureKind.TRANSPORT, "Zendesk Sell request failed")
        if status == 429:
            return _retry_outcome(
                operation,
                FailureKind.RATE_LIMIT,
                "Zendesk Sell rate limited the request",
                response.retry_after,
            )
        if status == 408 or status >= 500:
            return _retry_outcome(
                operation,
                FailureKind.AVAILABILITY,
                "Zendesk Sell is temporarily unavailable",
                response.retry_after,
            )
        if status == 404 and has_not_found:
            return _failure(
                operation, "notFound", FailureKind.NOT_FOUND, "Zendesk Sell did not find the resource"
            )
        if status != 200:
            return _failure(
                operation,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Zendesk Sell rejected HTTP {status}",
            )
        if response.error == "size":
            return _failure(
                operation,
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Zendesk Sell response exceeded the configured limit",
            )
        if response.error:
            return _retry_outcome(operation, FailureKind.TRANSPORT, "Zendesk Sell response was interrupted")
        if response.document is None:
            return _failure(
                operation, "invalidResponse", FailureKind.PROTOCOL, "Zendesk Sell returned invalid JSON"
            )
        return response.document

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: bytes | None = None,
    ) -> "_Response":
        try:
            credential = await self.credentials.resolve(call)
            access_token = credential.access_token.reveal()
            if not is_header_safe_credential(access_token):
                return _Response(error="credential")
        except (ValueError, LookupError, OSError, AttributeError):
            return _Response(error="credential")
        headers = {
            "Accept": "application/json",
            "Authorization": "Bearer " + access_token,
            "User-Agent": USER_AGENT,
        }
        if payload is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, content=payload
            )
            response, _ = await send_traced(self.http_client, request)
        except (httpx.HTTPError, ProviderTransportError, ValueError):
            return _Response(error="transport")
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Response(status, retry_after, error="size")
            except ProviderTransportError:
                return _Response(status, retry_after, error="transport")
            try:
                return _Response(status, retry_after, json.loads(body))
            except (ValueError, UnicodeDecodeError):
                return _Response(status, retry_after)
        finally:
            await response.aclose()


class ListLeadsOperation:
    """List one bounded page of Zendesk Sell lead identities."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_LEADS_DEFINITION

    async def invoke(self, call: Call, input: ListLeadsInput) -> QueryAttempt[LeadsPage]:
        """Read a lead page or select a Go-compatible optional branch."""
        empty = LeadsPage()
        if (
            not isinstance(input, ListLeadsInput)
            or type(input.page) is not int
            or input.page < 1
            or type(input.per_page) is not int
            or not 1 <= input.per_page <= 100
        ):
            return _failure(
                "listLeads",
                "defect",
                FailureKind.VALIDATION,
                "lead page number or size is invalid",
            ).with_empty(empty)
        response = await self.client.get(
            call, "listLeads", f"/leads?page={input.page}&per_page={input.per_page}", False
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        items = response.get("items") if isinstance(response, dict) else None
        if not isinstance(items, list):
            return _invalid("listLeads", empty)
        leads = []
        for item in items:
            lead = _lead_metadata(item.get("data") if isinstance(item, dict) else None)
            if lead is None:
                return _invalid("listLeads", empty)
            leads.append(lead)
        return QueryAttempt.branch_result(
            "listed", LeadsPage(tuple(leads), input.page, input.per_page), Receipt()
        )


class GetLeadOperation:
    """Read one Zendesk Sell lead's identity."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_LEAD_DEFINITION

    async def invoke(self, call: Call, input: GetLeadInput) -> QueryAttempt[LeadMetadata]:
        """Read a lead after validating its positive decimal ID."""
        empty = LeadMetadata()
        if not isinstance(input, GetLeadInput) or not _valid_lead_id(input.lead_id):
            return _failure(
                "getLead",
                "defect",
                FailureKind.VALIDATION,
                "lead ID must be a positive decimal identifier",
            ).with_empty(empty)
        response = await self.client.get(call, "getLead", f"/leads/{input.lead_id}", True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        lead = _lead_metadata(response.get("data") if isinstance(response, dict) else None)
        if lead is None:
            return _invalid("getLead", empty)
        return QueryAttempt.branch_result("found", lead, Receipt())


def _valid_lead_id(lead_id: str) -> bool:
    return (
        isinstance(lead_id, str)
        and re.fullmatch(r"[0-9]+", lead_id) is not None
        and len(lead_id.lstrip("0")) <= 19
        and 0 < int(lead_id.lstrip("0") or "0") <= (1 << 63) - 1
    )


def _lead_metadata(value: Any) -> LeadMetadata | None:
    if not isinstance(value, dict) or type(value.get("id")) is not int or value["id"] <= 0:
        return None
    for key in ("first_name", "last_name", "email", "organization_name"):
        if value.get(key) is not None and not isinstance(value[key], str):
            return None
    return LeadMetadata(
        value["id"],
        value.get("first_name") or "",
        value.get("last_name") or "",
        value.get("email") or "",
        value.get("organization_name") or "",
    )


@dataclass(frozen=True, slots=True)
class _Response:
    status: int = 0
    retry_after: float = 0
    document: Any = None
    error: str = ""


_RECORD_FIELDS = {
    "contacts": (
        "name first_name last_name is_organization contact_id parent_organization_id "
        "owner_id customer_status prospect_status title description industry website email phone mobile "
        "tags custom_fields"
    ).split(),
    "deals": (
        "name value currency hot stage_id source_id loss_reason_id unqualified_reason_id "
        "contact_id owner_id estimated_close_date customized_win_likelihood tags custom_fields"
    ).split(),
    "tasks": "content due_date owner_id resource_type resource_id completed remind_at".split(),
    "notes": "resource_type resource_id content is_important tags type".split(),
}

_LEAD_FIELDS = {
    "first_name": "first_name",
    "last_name": "last_name",
    "organization_name": "organization_name",
    "email_address": "email",
    "phone": "phone",
    "status": "status",
    "owner_id": "owner_id",
}

_CREDENTIAL_MESSAGE = "connection credentials are unavailable or invalid"


def _retry_outcome(operation: str, kind: FailureKind, message: str, retry_after: float = 0) -> _Outcome:
    return _Outcome("", Failure(kind, "zendesk-sell", operation, message), True, retry_after)


async def _list_records(client: Client, call: Call, input: ListRecordsInput) -> QueryAttempt[RecordsPage]:
    empty = RecordsPage("")
    if (
        not isinstance(input, ListRecordsInput)
        or not _valid_resource(input.resource)
        or type(input.page) is not int
        or input.page < 1
        or type(input.per_page) is not int
        or not 1 <= input.per_page <= 100
    ):
        return _failure(
            "listRecords", "defect", FailureKind.VALIDATION, "resource, page, or page size is invalid"
        ).with_empty(empty)
    document = await client.get(
        call,
        "listRecords",
        f"/{input.resource}?page={input.page}&per_page={input.per_page}",
        False,
    )
    if isinstance(document, _Outcome):
        return document.with_empty(empty)
    items = document.get("items") if isinstance(document, dict) else None
    if not isinstance(items, list):
        return _invalid("listRecords", empty)
    records = []
    for item in items:
        record = _decode_record(item, input.resource)
        if record is None:
            return _invalid("listRecords", empty)
        records.append(record)
    return QueryAttempt.branch_result(
        "listed", RecordsPage(input.resource, tuple(records), input.page, input.per_page), Receipt()
    )


async def _get_record(client: Client, call: Call, input: GetRecordInput) -> QueryAttempt[SellRecord]:
    empty = SellRecord(resource="")
    if (
        not isinstance(input, GetRecordInput)
        or not _valid_resource(input.resource)
        or not _valid_lead_id(input.record_id)
    ):
        return _failure(
            "getRecord", "defect", FailureKind.VALIDATION, "resource or record ID is invalid"
        ).with_empty(empty)
    document = await client.get(call, "getRecord", f"/{input.resource}/{input.record_id}", True)
    if isinstance(document, _Outcome):
        return document.with_empty(empty)
    record = _decode_record(document, input.resource)
    if record is None:
        return _invalid("getRecord", empty)
    return QueryAttempt.branch_result("found", record, Receipt())


async def _create_record(client: Client, call: Call, input: CreateRecordInput) -> MutationAttempt[SellRecord]:
    empty = SellRecord(resource="")
    payload = _record_payload(input.resource, input.fields, create=True)
    if payload is None:
        return _write_defect(call, "createRecord", empty, "record fields or resource are invalid")
    return await _limited_create(
        client,
        call,
        "createRecord",
        f"/{input.resource}",
        payload,
        empty,
        partial(_decode_record, resource=input.resource),
        CREATE_RECORD_DEFINITION,
    )


async def _update_record(client: Client, call: Call, input: UpdateRecordInput) -> MutationAttempt[SellRecord]:
    empty = SellRecord(resource="")
    payload = _record_payload(input.resource, input.fields, create=False)
    if not _valid_lead_id(input.record_id) or payload is None:
        return _write_defect(call, "updateRecord", empty, "record ID, fields, or resource are invalid")
    return await _safe_write(
        client,
        call,
        "updateRecord",
        "PUT",
        f"/{input.resource}/{input.record_id}",
        input.record_id,
        empty,
        partial(_decode_record, resource=input.resource),
        payload,
    )


async def _delete_record(
    client: Client, call: Call, input: DeleteRecordInput
) -> MutationAttempt[DeleteRecordOutput]:
    empty = DeleteRecordOutput("")
    if not _valid_resource(input.resource) or not _valid_lead_id(input.record_id):
        return _write_defect(call, "deleteRecord", empty, "resource or record ID is invalid")
    return await _safe_write(
        client,
        call,
        "deleteRecord",
        "DELETE",
        f"/{input.resource}/{input.record_id}",
        input.record_id,
        empty,
        lambda _: DeleteRecordOutput(input.resource, input.record_id),
    )


async def _create_lead(client: Client, call: Call, input: CreateLeadInput) -> MutationAttempt[LeadMetadata]:
    empty = LeadMetadata()
    fields = _lead_fields(input)
    if fields is None or not (_nonempty_text(input.last_name) or _nonempty_text(input.organization_name)):
        return _write_defect(
            call,
            "createLead",
            empty,
            "a last name or organization name and a nonnegative owner ID are required",
        )
    payload = _encode_fields(fields)
    assert payload is not None
    return await _limited_create(
        client,
        call,
        "createLead",
        "/leads",
        payload,
        empty,
        _decode_lead,
        CREATE_LEAD_DEFINITION,
    )


async def _update_lead(client: Client, call: Call, input: UpdateLeadInput) -> MutationAttempt[LeadMetadata]:
    empty = LeadMetadata()
    fields = _lead_fields(input)
    if not fields or not _valid_lead_id(input.lead_id):
        return _write_defect(
            call, "updateLead", empty, "positive lead ID and at least one valid field are required"
        )
    payload = _encode_fields(fields)
    assert payload is not None
    return await _safe_write(
        client,
        call,
        "updateLead",
        "PUT",
        f"/leads/{input.lead_id}",
        input.lead_id,
        empty,
        _decode_lead,
        payload,
    )


async def _delete_lead(
    client: Client, call: Call, input: DeleteLeadInput
) -> MutationAttempt[DeleteLeadOutput]:
    empty = DeleteLeadOutput()
    if not _valid_lead_id(input.lead_id):
        return _write_defect(call, "deleteLead", empty, "positive lead ID is required")
    return await _safe_write(
        client,
        call,
        "deleteLead",
        "DELETE",
        f"/leads/{input.lead_id}",
        input.lead_id,
        empty,
        lambda _: DeleteLeadOutput(input.lead_id),
    )


Created = TypeVar("Created", SellRecord, LeadMetadata)


async def _limited_create(
    client: Client,
    call: Call,
    operation: str,
    path: str,
    payload: bytes,
    empty: Created,
    decode: Callable[[Any], Created | None],
    definition: MutationDefinition,
) -> MutationAttempt[Created]:
    checkpoint_message = "Zendesk Sell create dispatch checkpoint is unavailable"
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _write_branch(
            call,
            operation,
            "defect",
            empty,
            FailureKind.LOCAL_DEFECT,
            "dispatch fence could not be constructed",
        )
    decision = await fence.decide()
    if decision.marker and decision.marker.provider_id and decision.marker.call_id == call.id:
        provider_id = decision.marker.provider_id
        response = await client._request(call, "GET", f"{path}/{provider_id}")
        value = decode(response.document) if not response.error and response.status == 200 else None
        if value is not None:
            return MutationAttempt.branch_result("created", value, _receipt(call, provider_id))
        return _write_retry(operation, FailureKind.AVAILABILITY, "created record read-back is unavailable")
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _write_retry(operation, FailureKind.AVAILABILITY, checkpoint_message)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            empty,
            Failure(
                FailureKind.TRANSPORT,
                "zendesk-sell",
                operation,
                "an earlier Zendesk Sell create may have succeeded",
            ),
            _receipt(call),
        )
    try:
        response = await fence.dispatch(lambda _deadline: client._request(call, "POST", path, payload))
        if response.error == "credential":
            if decision.prior_send_upper_bound:
                return _write_retry(
                    operation,
                    FailureKind.AUTHENTICATION,
                    "created record read-back credentials are unavailable",
                )
            await fence.record_not_sent()
            return _write_branch(
                call, operation, "defect", empty, FailureKind.AUTHENTICATION, _CREDENTIAL_MESSAGE
            )
        if response.status in (429, 503):
            await fence.record_can_resend()
            return _write_retry(
                operation, FailureKind.RATE_LIMIT, "Zendesk Sell deferred the create", response.retry_after
            )
        if response.status in (200, 201) and not response.error:
            value = decode(response.document)
            if value is not None:
                provider_id = str(value.id)
                try:
                    await fence.record_provider_id(provider_id)
                except CheckpointError:
                    # The provider already confirmed creation.
                    pass
                return MutationAttempt.branch_result("created", value, _receipt(call, provider_id))
        if not decision.prior_send_upper_bound and _definite_refusal(response):
            await fence.record_can_resend()
            return _write_branch(
                call,
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                "Zendesk Sell rejected the create",
            )
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, WriteWindowTimeoutError):
        return _write_retry(operation, FailureKind.AVAILABILITY, checkpoint_message)
    return _write_retry(
        operation, FailureKind.TRANSPORT, "Zendesk Sell create response is unconfirmed", response.retry_after
    )


async def _safe_write(
    client: Client,
    call: Call,
    operation: str,
    method: str,
    path: str,
    identifier: str,
    empty: Output,
    decode: Callable[[Any], Output | None],
    payload: bytes | None = None,
) -> MutationAttempt[Output]:
    response = await client._request(call, method, path, payload)
    status = response.status
    is_delete = method == "DELETE"
    expected_status = 204 if is_delete else 200
    if response.error == "credential":
        return _write_branch(
            call, operation, "defect", empty, FailureKind.AUTHENTICATION, _CREDENTIAL_MESSAGE
        )
    if (response.error and (is_delete or response.error != "size")) or status in (408, 429) or status >= 500:
        return _write_retry(
            operation,
            FailureKind.TRANSPORT,
            "Zendesk Sell write is temporarily unavailable",
            response.retry_after,
        )
    if status != expected_status:
        if not _definite_refusal(response):
            return _write_retry(
                operation,
                FailureKind.AVAILABILITY,
                "Zendesk Sell write outcome is unconfirmed",
                response.retry_after,
            )
        if status == 404:
            return _write_branch(
                call, operation, "notFound", empty, FailureKind.NOT_FOUND, "record does not exist"
            )
        return _write_branch(
            call,
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            "Zendesk Sell rejected the write",
        )
    if response.error:
        return _write_retry(
            operation, FailureKind.RESPONSE_TOO_LARGE, "record response exceeded the configured limit"
        )
    value = decode(response.document)
    if value is None:
        return _write_retry(operation, FailureKind.PROTOCOL, "Zendesk Sell returned invalid record JSON")
    return MutationAttempt.branch_result(
        "deleted" if is_delete else "updated", value, _receipt(call, identifier)
    )


def _definite_refusal(response: _Response) -> bool:
    document = response.document
    return (
        not response.error
        and response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422)
        and isinstance(document, dict)
        and "id" not in document
        and document.get("data") is None
        and isinstance(document.get("error"), str)
        and bool(document["error"])
    )


def _receipt(call: Call, provider_id: str = "") -> Receipt:
    return Receipt(call.id, "zendesk-sell", datetime.now(UTC), call.idempotency_key, provider_id)


def _write_branch(
    call: Call,
    operation: str,
    branch: str,
    empty: Output,
    kind: FailureKind,
    message: str,
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, empty, _receipt(call), Failure(kind, "zendesk-sell", operation, message)
    )


def _write_defect(call: Call, operation: str, empty: Output, message: str) -> MutationAttempt[Output]:
    return _write_branch(call, operation, "defect", empty, FailureKind.VALIDATION, message)


def _write_retry(
    operation: str, kind: FailureKind, message: str, retry_after: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(Failure(kind, "zendesk-sell", operation, message), retry_after)


def _valid_resource(resource: str) -> bool:
    return isinstance(resource, str) and resource in _RECORD_FIELDS


def _record_payload(resource: str, fields: dict[str, Any] | None, *, create: bool) -> bytes | None:
    if not _valid_resource(resource) or not isinstance(fields, dict) or not 1 <= len(fields) <= 32:
        return None
    if not all(field in _RECORD_FIELDS[resource] for field in fields):
        return None
    if create:
        if resource == "contacts" and not (
            _nonempty_text(fields.get("last_name")) or _nonempty_text(fields.get("name"))
        ):
            return None
        if resource == "deals" and not _nonempty_text(fields.get("name")):
            return None
        if resource in ("tasks", "notes") and not _nonempty_text(fields.get("content")):
            return None
        if resource == "notes" and (
            not _nonempty_text(fields.get("resource_type")) or "resource_id" not in fields
        ):
            return None
    return _encode_fields(fields)


def _nonempty_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _lead_fields(input: CreateLeadInput | UpdateLeadInput) -> dict[str, Any] | None:
    fields = {}
    is_create = isinstance(input, CreateLeadInput)
    for attribute, provider_name in _LEAD_FIELDS.items():
        value = getattr(input, attribute)
        if value is None and not is_create:
            continue
        if attribute == "owner_id":
            if type(value) is not int or not (0 if is_create else 1) <= value <= (1 << 63) - 1:
                return None
        elif not isinstance(value, str):
            return None
        if value or not is_create:
            fields[provider_name] = value
    return fields


def _encode_fields(fields: dict[str, Any]) -> bytes | None:
    try:
        return json.dumps({"data": fields}, allow_nan=False, separators=(",", ":")).encode()
    except (TypeError, ValueError, RecursionError):
        return None


def _decode_lead(document: Any) -> LeadMetadata | None:
    return _lead_metadata(document.get("data") if isinstance(document, dict) else None)


def _decode_record(document: Any, resource: str) -> SellRecord | None:
    value = document.get("data") if isinstance(document, dict) else None
    if (
        not isinstance(value, dict)
        or type(value.get("id")) is not int
        or not 0 < value["id"] <= (1 << 63) - 1
    ):
        return None
    for key in ("name", "first_name", "last_name", "email", "content", "status", "resource_type"):
        if value.get(key) is not None and not isinstance(value[key], str):
            return None
    completed = value.get("completed")
    if completed is not None and not isinstance(completed, bool):
        return None
    related_resource_id = value.get("resource_id")
    if related_resource_id is not None and (
        type(related_resource_id) is not int or not -(1 << 63) <= related_resource_id < (1 << 63)
    ):
        return None
    first_name, last_name = value.get("first_name") or "", value.get("last_name") or ""
    return SellRecord(
        value["id"],
        resource=resource,
        name=value.get("name") or f"{first_name} {last_name}".strip(),
        email_address=value.get("email") or "",
        content=value.get("content") or "",
        status=value.get("status") or "",
        completed=completed,
        related_resource_type=value.get("resource_type") or "",
        related_resource_id=related_resource_id or 0,
    )


class ListRecordsOperation:
    """List a page of Sell contacts, deals, tasks, or notes."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return LIST_RECORDS_DEFINITION

    async def invoke(self, call: Call, input: ListRecordsInput) -> QueryAttempt[RecordsPage]:
        """List a page of Sell contacts, deals, tasks, or notes."""
        return await _list_records(self._client, call, input)


class GetRecordOperation:
    """Read a Sell contact, deal, task, or note."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_RECORD_DEFINITION

    async def invoke(self, call: Call, input: GetRecordInput) -> QueryAttempt[SellRecord]:
        """Read a Sell contact, deal, task, or note."""
        return await _get_record(self._client, call, input)


class CreateRecordOperation:
    """Create a Sell contact, deal, task, or note."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateRecordInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateRecordInput) -> MutationAttempt[SellRecord]:
        """Create a Sell contact, deal, task, or note."""
        return await _create_record(self._client, call, input)


class UpdateRecordOperation:
    """Set fields on an existing Sell record."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return UPDATE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateRecordInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateRecordInput) -> MutationAttempt[SellRecord]:
        """Set fields on an existing Sell record."""
        return await _update_record(self._client, call, input)


class DeleteRecordOperation:
    """Delete an existing Sell record."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteRecordInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteRecordInput) -> MutationAttempt[DeleteRecordOutput]:
        """Delete an existing Sell record."""
        return await _delete_record(self._client, call, input)


class CreateLeadOperation:
    """Create a Sell lead."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_LEAD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateLeadInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateLeadInput) -> MutationAttempt[LeadMetadata]:
        """Create a Sell lead."""
        return await _create_lead(self._client, call, input)


class UpdateLeadOperation:
    """Set fields on an existing Sell lead."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return UPDATE_LEAD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateLeadInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateLeadInput) -> MutationAttempt[LeadMetadata]:
        """Set fields on an existing Sell lead."""
        return await _update_lead(self._client, call, input)


class DeleteLeadOperation:
    """Delete an existing Sell lead."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_LEAD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteLeadInput) -> IdempotencyKey:
        """Correlate retries of the same Dex call."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteLeadInput) -> MutationAttempt[DeleteLeadOutput]:
        """Delete an existing Sell lead."""
        return await _delete_lead(self._client, call, input)
