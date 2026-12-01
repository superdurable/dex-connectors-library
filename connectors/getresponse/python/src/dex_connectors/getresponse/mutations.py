# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""GetResponse contact writes with Go-compatible provider decisions."""

import json
import re
from datetime import datetime, timedelta
from ipaddress import ip_address
from typing import Any, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    CREATE_CONTACT_DEFINITION,
    DELETE_CONTACT_DEFINITION,
    UPDATE_CONTACT_DEFINITION,
)
from .client import Client, _contact_metadata, _is_contact_id, _valid_contact, _WriteResponse
from .models import (
    ContactMetadata,
    CreateContactInput,
    CreateContactOutput,
    DeleteContactInput,
    DeleteContactOutput,
    UpdateContactInput,
)

Output = TypeVar("Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_ATOM_FORBIDDEN = re.compile(r'([\x00-\x20\x7f()<>,;:@"\\\[\]]|^\.|\.\.|\.$)')


class CreateContactOperation:
    """Queue a contact for processing with a durable send cap."""

    def __init__(self, client: Client) -> None:
        """Bind the GetResponse client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated create contract."""
        return CREATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CreateContactInput) -> IdempotencyKey:
        """Correlate possible sends using the stable Dex Call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateContactInput) -> MutationAttempt[CreateContactOutput]:
        """Validate input, then dispatch one bounded contact-creation attempt."""
        operation = "createContact"
        empty = CreateContactOutput()
        if (
            not _valid_email(input.email)
            or not _is_contact_id(input.campaign_id)
            or not _valid_name(input.name)
        ):
            return _branch(
                operation, "defect", empty, FailureKind.VALIDATION, "email, list token, or name is invalid"
            )
        try:
            fence = Fence(call, timedelta(seconds=30), max_sends=call.max_sends)
        except ValueError:
            return _branch(
                operation, "defect", empty, FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(operation, FailureKind.AVAILABILITY, "contact dispatch checkpoint is unreadable")
        output = CreateContactOutput(email=input.email, campaign_id=input.campaign_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(
                output, "an earlier contact request cannot be confirmed by a request-specific marker"
            )
        token = await self.client._resolve_api_key(call)
        prior_sends = decision.prior_send_upper_bound
        if not token:
            if prior_sends:
                return _uncertain(
                    output, "an earlier contact request may have been accepted; credentials are unavailable"
                )
            try:
                await fence.record_not_sent()
            except Exception:
                return _retry(operation, FailureKind.AVAILABILITY, "credential checkpoint is unavailable")
            return _branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )

        body = _encode_body(
            {"email": input.email, "name": input.name, "campaign": {"campaignId": input.campaign_id}}
        )

        async def send(_deadline: datetime) -> _WriteResponse:
            return await self.client._write_with_key(token, "POST", "/contacts", body)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, InsufficientAttemptTimeError):
            return _retry(operation, FailureKind.AVAILABILITY, "contact request was not dispatched")
        except TimeoutError:
            response = _WriteResponse(error="request")

        if response.status in (429, 503) or response.provably_not_sent:
            try:
                await fence.record_can_resend()
            except Exception:
                return _retry(operation, FailureKind.AVAILABILITY, "retry checkpoint is unavailable")
            if response.provably_not_sent:
                return _retry(operation, FailureKind.TRANSPORT, "GetResponse request failed before sending")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return _retry(
                operation, kind, "GetResponse asked to retry contact creation", response.retry_after
            )

        can_resend = prior_sends + 1 < call.max_sends
        if response.error or response.status == 408 or response.status >= 500:
            return _retry_or_uncertain(
                output, can_resend, "contact creation outcome is unknown", response.retry_after
            )
        if response.status in (201, 202):
            return MutationAttempt.branch_result("accepted", output, _receipt(call))
        if not _is_definite_refusal(response):
            return _retry_or_uncertain(
                output, can_resend, "contact response does not prove refusal", response.retry_after
            )
        if prior_sends:
            return _retry_or_uncertain(
                output, can_resend, "a previous contact request may have been accepted", response.retry_after
            )
        try:
            await fence.record_can_resend()
        except Exception:
            return _retry(operation, FailureKind.AVAILABILITY, "contact refusal checkpoint is unavailable")
        return _branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"GetResponse rejected HTTP {response.status}",
        )


class UpdateContactOperation:
    """Replace the supplied fields of an existing contact."""

    def __init__(self, client: Client) -> None:
        """Bind the GetResponse client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated update contract."""
        return UPDATE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: UpdateContactInput) -> IdempotencyKey:
        """Use the stable Dex Call ID for the update receipt."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateContactInput) -> MutationAttempt[ContactMetadata]:
        """Replace fields with one POST and validate the returned metadata."""
        operation = "updateContact"
        empty = ContactMetadata()
        if (
            not _is_contact_id(input.contact_id)
            or not (input.email or input.name)
            or not _valid_name(input.name)
        ):
            return _branch(
                operation,
                "defect",
                empty,
                FailureKind.VALIDATION,
                "contact ID and at least one valid field are required",
            )
        if input.email and not _valid_email(input.email):
            return _branch(operation, "defect", empty, FailureKind.VALIDATION, "email is invalid")
        token = await self.client._resolve_api_key(call)
        if not token:
            return _branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        body = _encode_body(
            {key: value for key, value in (("email", input.email), ("name", input.name)) if value}
        )
        response = await self.client._write_with_key(token, "POST", f"/contacts/{input.contact_id}", body)
        failed = _write_failure(operation, response, empty, 200)
        if failed is not None:
            return failed
        if response.error:
            return _retry(operation, FailureKind.PROTOCOL, "GetResponse returned an invalid response")
        value = _decode_json(response.body)
        if not _valid_contact(value) or value["contactId"] != input.contact_id:
            return _retry(operation, FailureKind.PROTOCOL, "GetResponse returned invalid contact JSON")
        contact = _contact_metadata(value)
        return MutationAttempt.branch_result("updated", contact, _receipt(call, contact.contact_id))


class DeleteContactOperation:
    """Remove one contact by stable GetResponse ID."""

    def __init__(self, client: Client) -> None:
        """Bind the GetResponse client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return DELETE_CONTACT_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteContactInput) -> IdempotencyKey:
        """Use the stable Dex Call ID for the deletion receipt."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteContactInput) -> MutationAttempt[DeleteContactOutput]:
        """Delete one contact and confirm the HTTP 204."""
        operation = "deleteContact"
        empty = DeleteContactOutput()
        if not _is_contact_id(input.contact_id):
            return _branch(operation, "defect", empty, FailureKind.VALIDATION, "contact ID is invalid")
        token = await self.client._resolve_api_key(call)
        if not token:
            return _branch(
                operation,
                "defect",
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        response = await self.client._write_with_key(token, "DELETE", f"/contacts/{input.contact_id}")
        failed = _write_failure(operation, response, empty, 204)
        if failed is not None:
            return failed
        return MutationAttempt.branch_result(
            "deleted", DeleteContactOutput(input.contact_id), _receipt(call, input.contact_id)
        )


def _write_failure(
    operation: str, response: _WriteResponse, empty: Output, expected_status: int
) -> MutationAttempt[Output] | None:
    if response.error == "request":
        return _retry(operation, FailureKind.TRANSPORT, "GetResponse request failed")
    if response.status in (408, 429) or response.status >= 500:
        return _retry(
            operation,
            FailureKind.AVAILABILITY,
            "GetResponse is temporarily unavailable",
            response.retry_after,
        )
    if response.status == expected_status:
        return None
    if response.error or not _is_definite_refusal(response):
        return _retry(
            operation,
            FailureKind.AVAILABILITY,
            "contact response does not prove refusal",
            response.retry_after,
        )
    if response.status == 404:
        return _branch(operation, "notFound", empty, FailureKind.NOT_FOUND, "contact was not found")
    return _branch(
        operation,
        "providerRejected",
        empty,
        FailureKind.PROVIDER_REJECTION,
        f"GetResponse rejected HTTP {response.status}",
    )


def _is_definite_refusal(response: _WriteResponse) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    value = _decode_json(response.body)
    return (
        isinstance(value, dict)
        and value.get("contactId") is None
        and isinstance(value.get("codeDescription"), str)
        and bool(value["codeDescription"])
        and isinstance(value.get("message"), str)
        and bool(value["message"])
    )


def _encode_body(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()


def _decode_json(body: bytes) -> Any:
    try:
        return json.loads(body)
    except ValueError:
        return None


def _valid_email(value: str) -> bool:
    parts = value.split("@")
    if len(parts) != 2 or not all(parts):
        return False
    local, domain = parts
    try:
        value.encode()
        if _ATOM_FORBIDDEN.search(local):
            return False
        if domain.startswith("[") and domain.endswith("]") and "%" not in domain:
            ip_address(domain[1:-1])
            return True
        return not _ATOM_FORBIDDEN.search(domain)
    except ValueError:
        return False


def _valid_name(value: str) -> bool:
    try:
        return len(value.encode()) <= 128
    except UnicodeEncodeError:
        return False


def _branch(
    operation: str, branch: str, empty: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, empty, Receipt(), Failure(kind, "getresponse", operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(Failure(kind, "getresponse", operation, message), delay)


def _retry_or_uncertain(
    output: CreateContactOutput, can_resend: bool, message: str, retry_after: float
) -> MutationAttempt[CreateContactOutput]:
    if can_resend:
        return _retry("createContact", FailureKind.AVAILABILITY, message, retry_after)
    return _uncertain(output, message)


def _uncertain(output: CreateContactOutput, message: str) -> MutationAttempt[CreateContactOutput]:
    return MutationAttempt.uncertain(
        output, Failure(FailureKind.TRANSPORT, "getresponse", "createContact", message), Receipt()
    )


def _receipt(call: Call, contact_id: str = "") -> Receipt:
    return Receipt(
        call_id=call.id,
        provider="getresponse",
        idempotency_key=call.idempotency_key,
        provider_object_id=contact_id,
    )
