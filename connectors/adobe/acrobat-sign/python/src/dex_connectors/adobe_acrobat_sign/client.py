# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded AcrobatSign agreement reads with Go-compatible outcomes."""

from __future__ import annotations

import asyncio
import hashlib
import ipaddress
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import quote, urlencode, urlparse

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
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CANCEL_AGREEMENT_DEFINITION,
    CREATE_AGREEMENT_REMINDER_DEFINITION,
    GET_AGREEMENT_DEFINITION,
    LIST_AGREEMENTS_DEFINITION,
    UPDATE_AGREEMENT_VISIBILITY_DEFINITION,
)
from .models import (
    AgreementPage,
    AgreementStatus,
    AgreementVisibility,
    CancelAgreementInput,
    CancelledAgreement,
    CreateAgreementReminderInput,
    CreatedAgreementReminder,
    GetAgreementInput,
    ListAgreementsInput,
    UpdateAgreementVisibilityInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""
    discovery: bool = False


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "adobe-acrobat-sign", "getAgreement", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[AgreementStatus]:
    return QueryAttempt.branch_result(branch, AgreementStatus(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[AgreementStatus]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_agreement_id(agreement_id: object) -> bool:
    return (
        isinstance(agreement_id, str)
        and bool(agreement_id)
        and agreement_id not in (".", "..")
        and len(agreement_id.encode("utf-8")) <= 256
        and not any(ord(char) < 32 or 127 <= ord(char) <= 159 or char in "/?#" for char in agreement_id)
    )


def _decode_agreement(body: bytes, requested_agreement_id: str) -> AgreementStatus:
    raw: Any = json.loads(body)
    if (
        not isinstance(raw, dict)
        or raw.get("id") != requested_agreement_id
        or not isinstance(raw.get("name"), str)
        or not raw["name"].strip()
        or not isinstance(raw.get("status"), str)
        or not raw["status"].strip()
    ):
        raise ValueError("agreement identity or name missing")
    return AgreementStatus(raw["id"], raw["name"], raw["status"])


class Client:
    """Resolve an integration key and read selected agreement metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("AcrobatSign configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("AcrobatSign request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self._access_point_lock = asyncio.Lock()
        self._cached_key_hash = b""
        self._cached_access_point = ""

    def get_agreement(self) -> GetAgreementOperation:
        """Bind the getAgreement Query to this client."""
        return GetAgreementOperation(self)

    def cancel_agreement(self) -> CancelAgreementOperation:
        """Bind the CancelAgreement operation to this client."""
        return CancelAgreementOperation(self)

    def create_agreement_reminder(self) -> CreateAgreementReminderOperation:
        """Bind the CreateAgreementReminder operation to this client."""
        return CreateAgreementReminderOperation(self)

    def list_agreements(self) -> ListAgreementsOperation:
        """Bind the ListAgreements operation to this client."""
        return ListAgreementsOperation(self)

    def update_agreement_visibility(self) -> UpdateAgreementVisibilityOperation:
        """Bind the UpdateAgreementVisibility operation to this client."""
        return UpdateAgreementVisibilityOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _exchange(self, call: Call, method: str, path: str, payload: bytes | None = None) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            integration_key = credential.integration_key.reveal()
        except Exception:
            return _Exchange(error="credential")
        if not is_header_safe_credential(integration_key):
            return _Exchange(error="credential")
        async with self._access_point_lock:
            key_hash = hashlib.sha256(integration_key.encode()).digest()
            if self._cached_access_point and self._cached_key_hash == key_hash:
                access_point = self._cached_access_point
            else:
                discovery = await self._request(self.base_url + "/baseUris", integration_key)
                if discovery.status != 200 or discovery.error:
                    return _Exchange(
                        discovery.status, discovery.body, discovery.retry_after, discovery.error, True
                    )
                try:
                    raw: Any = json.loads(discovery.body)
                    access_point = _validate_access_point(raw["apiAccessPoint"], self.base_url)
                except (ValueError, TypeError, KeyError):
                    return _Exchange(status=200, error="invalid_access_point", discovery=True)
                self._cached_access_point = access_point
                self._cached_key_hash = key_hash
        return await self._request(access_point + "/api/rest/v6" + path, integration_key, method, payload)

    async def _request(
        self, request_url: str, integration_key: str, method: str = "GET", payload: bytes | None = None
    ) -> _Exchange:
        try:
            headers = {"Accept": "application/json", "Authorization": "Bearer " + integration_key}
            if payload is not None:
                headers["Content-Type"] = "application/json"
            request = self.http_client.build_request(method, request_url, headers=headers, content=payload)
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


def _validate_access_point(raw_access_point: object, discovery_url: str) -> str:
    if not isinstance(raw_access_point, str):
        raise ValueError("invalid Acrobat Sign access point")
    access_point = urlparse(raw_access_point)
    discovery = urlparse(discovery_url)
    if (
        not access_point.hostname
        or access_point.username
        or access_point.password
        or access_point.query
        or access_point.fragment
        or access_point.path not in ("", "/")
    ):
        raise ValueError("invalid Acrobat Sign access point")
    try:
        is_loopback = ipaddress.ip_address(discovery.hostname or "").is_loopback
    except ValueError:
        is_loopback = discovery.hostname == "localhost"
    if is_loopback:
        if access_point.scheme != discovery.scheme or access_point.netloc != discovery.netloc:
            raise ValueError("invalid local Acrobat Sign access point")
    elif (
        access_point.scheme != "https"
        or access_point.port
        or not access_point.hostname.startswith("api.")
        or not access_point.hostname.endswith((".adobesign.com", ".echosign.com"))
    ):
        raise ValueError("invalid Acrobat Sign host")
    return raw_access_point.rstrip("/")


class GetAgreementOperation:
    """Read one agreement's ID, name, and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_AGREEMENT_DEFINITION

    async def invoke(self, call: Call, input: GetAgreementInput) -> QueryAttempt[AgreementStatus]:
        """Classify agreement lookup outcomes consistently with Go."""
        if not isinstance(input, GetAgreementInput) or not _valid_agreement_id(input.agreement_id):
            return _branch(
                "defect", FailureKind.VALIDATION, "agreement ID must be 1–256 printable characters"
            )
        exchange = await self.client._exchange(call, "GET", _agreement_path(input.agreement_id))
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "AcrobatSign credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "AcrobatSign request failed")
        if exchange.status == 429:
            return _retry(
                FailureKind.RATE_LIMIT, "AcrobatSign rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "AcrobatSign is temporarily unavailable", exchange.retry_after
            )
        if exchange.error == "invalid_access_point":
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "Acrobat Sign returned an unsafe API access point"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Acrobat Sign response exceeded the configured limit",
            )
        if exchange.discovery and exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Acrobat Sign rejected discovery HTTP {exchange.status}",
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "AcrobatSign did not expose the agreement")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"AcrobatSign rejected HTTP {exchange.status}",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "AcrobatSign response was interrupted")
        try:
            agreement = _decode_agreement(exchange.body, input.agreement_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "AcrobatSign returned invalid agreement JSON"
            )
        return QueryAttempt.branch_result("found", agreement, Receipt())


class ListAgreementsOperation:
    """Read one page of agreement identities and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return LIST_AGREEMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListAgreementsInput) -> QueryAttempt[AgreementPage]:
        """List one bounded page using the provider's opaque cursor."""
        operation = "listAgreements"
        if (
            not 0 <= input.page_size <= 100
            or len(input.cursor.encode()) > 2048
            or "\r" in input.cursor
            or "\n" in input.cursor
        ):
            return _list_failure("defect", FailureKind.VALIDATION, "page size or cursor is invalid")
        params = {
            key: str(value)
            for key, value in (("cursor", input.cursor), ("pageSize", input.page_size))
            if value
        }
        path = "/agreements" + ("?" + urlencode(params) if params else "")
        reply = await self.client._exchange(call, "GET", path)
        problem = _retry_failure(operation, reply)
        if problem:
            return QueryAttempt.retry(problem, reply.retry_after)
        if reply.error == "credential":
            return _list_failure("defect", FailureKind.AUTHENTICATION, "Acrobat Sign credentials are invalid")
        if reply.error == "invalid_access_point":
            return _list_failure(
                "invalidResponse", FailureKind.PROTOCOL, "Acrobat Sign returned an unsafe API access point"
            )
        if reply.error == "too_large":
            return _list_failure(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Acrobat Sign response exceeded the limit"
            )
        if reply.status != 200:
            return _list_failure(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Acrobat Sign rejected HTTP {reply.status}",
            )
        if reply.error:
            return QueryAttempt.retry(
                _operation_failure(operation, FailureKind.TRANSPORT, "Acrobat Sign response was interrupted")
            )
        try:
            document = _json_object(reply.body)
            agreements = document.get("userAgreementList")
            paging = document.get("page")
            if not isinstance(agreements, list) or (paging is not None and not isinstance(paging, dict)):
                raise ValueError("invalid agreement page")
            cursor = paging.get("nextCursor") if paging else None
            if cursor is not None and not isinstance(cursor, str):
                raise ValueError("invalid continuation cursor")
            return QueryAttempt.branch_result(
                "listed",
                AgreementPage(tuple(_agreement_summary(item) for item in agreements), cursor or ""),
                Receipt(),
            )
        except ValueError:
            return _list_failure(
                "invalidResponse", FailureKind.PROTOCOL, "Acrobat Sign returned invalid agreement list JSON"
            )


class CancelAgreementOperation:
    """Move an active agreement to the cancelled state."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return CANCEL_AGREEMENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CancelAgreementInput) -> IdempotencyKey:
        """Correlate repeat-safe state changes by Dex call identity."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CancelAgreementInput) -> MutationAttempt[CancelledAgreement]:
        """Check the current state before sending cancellation."""
        operation = "cancelAgreement"
        empty = CancelledAgreement()
        if not _valid_agreement_id(input.agreement_id):
            return _mutation_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "agreement ID is invalid"
            )
        path = _agreement_path(input.agreement_id)
        reply = await self.client._exchange(call, "GET", path)
        failure = _safe_write_failure(call, operation, empty, reply, lookup=True)
        if failure is not None:
            return failure
        try:
            agreement = _json_object(reply.body)
            status = agreement.get("status")
            if agreement.get("id") != input.agreement_id or not isinstance(status, str) or not status:
                raise ValueError("agreement metadata is incomplete")
        except ValueError:
            return _mutation_retry(
                operation, FailureKind.PROTOCOL, "Acrobat Sign returned invalid agreement metadata"
            )
        if status not in ("ABORTED", "CANCELLED"):
            reply = await self.client._exchange(call, "PUT", path + "/state", b'{"state":"CANCELLED"}')
            failure = _safe_write_failure(call, operation, empty, reply)
            if failure is not None:
                return failure
        result = CancelledAgreement(input.agreement_id, "CANCELLED")
        return MutationAttempt.branch_result("cancelled", result, _receipt(call, input.agreement_id))


class UpdateAgreementVisibilityOperation:
    """Set the authenticated caller's agreement visibility."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return UPDATE_AGREEMENT_VISIBILITY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateAgreementVisibilityInput) -> IdempotencyKey:
        """Correlate repeat-safe visibility changes by Dex call identity."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: UpdateAgreementVisibilityInput
    ) -> MutationAttempt[AgreementVisibility]:
        """Send an absolute SHOW or HIDE update."""
        operation = "updateAgreementVisibility"
        empty = AgreementVisibility()
        if not _valid_agreement_id(input.agreement_id) or input.visibility not in ("SHOW", "HIDE"):
            return _mutation_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "agreement ID or visibility is invalid"
            )
        body = json.dumps({"visibility": input.visibility}, separators=(",", ":")).encode()
        reply = await self.client._exchange(
            call, "PUT", _agreement_path(input.agreement_id) + "/me/visibility", body
        )
        failure = _safe_write_failure(call, operation, empty, reply)
        if failure is not None:
            return failure
        return MutationAttempt.branch_result(
            "updated",
            AgreementVisibility(input.agreement_id, input.visibility),
            _receipt(call, input.agreement_id),
        )


class CreateAgreementReminderOperation:
    """Send an immediate signing reminder with a durable send limit."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract."""
        return CREATE_AGREEMENT_REMINDER_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateAgreementReminderInput) -> IdempotencyKey:
        """Correlate bounded sends by Dex call identity."""
        return IdempotencyKey(str(call_id))

    async def invoke(
        self, call: Call, input: CreateAgreementReminderInput
    ) -> MutationAttempt[CreatedAgreementReminder]:
        """Claim one possible send and validate the reminder ID."""
        operation = "createAgreementReminder"
        empty = CreatedAgreementReminder()
        recipients = input.recipient_participant_ids
        if (
            not _valid_agreement_id(input.agreement_id)
            or not recipients
            or len(recipients) > 50
            or any(not _valid_agreement_id(member) or member.strip() != member for member in recipients)
        ):
            return _mutation_failure(
                operation, "defect", empty, FailureKind.VALIDATION, "agreement or participant IDs are invalid"
            )
        try:
            fence = Fence(
                call,
                CREATE_AGREEMENT_REMINDER_DEFINITION.step_defaults.execute_method_timeout,
                max_sends=call.max_sends,
            )
        except ValueError:
            return _mutation_failure(
                operation, "defect", empty, FailureKind.LOCAL_DEFECT, "reminder checkpoint is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _mutation_retry(operation, FailureKind.AVAILABILITY, "reminder checkpoint is unavailable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _reminder_unknown(call, False)
        can_resend = decision.prior_send_upper_bound + 1 < call.max_sends
        path = _agreement_path(input.agreement_id) + "/reminders"
        body = json.dumps(
            {"recipientParticipantIds": recipients, "status": "ACTIVE"}, separators=(",", ":")
        ).encode()

        async def send(_deadline: datetime) -> _Exchange:
            return await self.client._exchange(call, "POST", path, body)

        try:
            reply = await fence.dispatch(send)
        except (CheckpointError, InsufficientAttemptTimeError, TimeoutError):
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "reminder dispatch checkpoint is unavailable"
            )
        if reply.error in ("credential", "invalid_access_point") or reply.status in (429, 503):
            if not await _record_can_resend(fence):
                return _mutation_retry(
                    operation, FailureKind.AVAILABILITY, "reminder retry checkpoint is unavailable"
                )
            if reply.error == "credential":
                return _mutation_failure(
                    operation,
                    "defect",
                    empty,
                    FailureKind.AUTHENTICATION,
                    "Acrobat Sign credentials are invalid",
                )
            if reply.error == "invalid_access_point":
                return _mutation_failure(
                    operation,
                    "defect",
                    empty,
                    FailureKind.PROTOCOL,
                    "Acrobat Sign returned an unsafe API access point",
                )
            kind = FailureKind.RATE_LIMIT if reply.status == 429 else FailureKind.AVAILABILITY
            return _mutation_retry(
                operation, kind, "Acrobat Sign temporarily rejected the reminder", reply.retry_after
            )
        if reply.error:
            return _reminder_unknown(call, can_resend)
        if not 200 <= reply.status < 300:
            if decision.prior_send_upper_bound or not _definite_refusal(reply):
                return _reminder_unknown(call, can_resend)
            if not await _record_can_resend(fence):
                return _mutation_retry(
                    operation, FailureKind.AVAILABILITY, "reminder refusal checkpoint is unavailable"
                )
            return _mutation_failure(
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                "Acrobat Sign rejected the reminder",
            )
        try:
            reminder_id = _json_object(reply.body).get("id")
            if not isinstance(reminder_id, str) or not _valid_agreement_id(reminder_id):
                raise ValueError("invalid reminder ID")
        except ValueError:
            return _reminder_unknown(call, can_resend)
        try:
            await fence.record_provider_id(reminder_id)
        except Exception:
            pass  # The returned receipt also carries the provider ID.
        return MutationAttempt.branch_result(
            "created", CreatedAgreementReminder(reminder_id), _receipt(call, reminder_id)
        )


Output = TypeVar("Output")
_PROVIDER = "adobe-acrobat-sign"
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _agreement_path(agreement_id: str) -> str:
    return "/agreements/" + quote(agreement_id, safe="$&+:=@")


def _json_object(body: bytes) -> dict[str, Any]:
    document = json.loads(body)
    if not isinstance(document, dict):
        raise ValueError("expected JSON object")
    return document


def _agreement_summary(item: object) -> AgreementStatus:
    if not isinstance(item, dict):
        raise ValueError("expected agreement summary")
    agreement_id = item.get("id")
    name = item.get("name")
    status = item.get("status")
    if (
        not isinstance(agreement_id, str)
        or not _valid_agreement_id(agreement_id)
        or not isinstance(name, str)
        or not name.strip()
        or (status is not None and not isinstance(status, str))
    ):
        raise ValueError("invalid agreement summary")
    return AgreementStatus(agreement_id, name, status or "")


def _receipt(call: Call, object_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider=_PROVIDER,
        provider_object_id=object_id,
        observed_at=datetime.now(UTC),
    )


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, _PROVIDER, operation, message)


def _retry_failure(operation: str, reply: _Exchange) -> Failure | None:
    if reply.error == "request":
        return _operation_failure(operation, FailureKind.TRANSPORT, "Acrobat Sign request failed")
    if reply.status == 429:
        return _operation_failure(operation, FailureKind.RATE_LIMIT, "Acrobat Sign rate limited the request")
    if reply.status == 408 or reply.status >= 500:
        return _operation_failure(
            operation, FailureKind.AVAILABILITY, "Acrobat Sign is temporarily unavailable"
        )
    return None


def _list_failure(branch: str, kind: FailureKind, message: str) -> QueryAttempt[AgreementPage]:
    return QueryAttempt.branch_result(
        branch, AgreementPage(), Receipt(), _operation_failure("listAgreements", kind, message)
    )


def _mutation_failure(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, value, Receipt(), _operation_failure(operation, kind, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_operation_failure(operation, kind, message), delay)


def _safe_write_failure(
    call: Call, operation: str, empty: Output, reply: _Exchange, *, lookup: bool = False
) -> MutationAttempt[Output] | None:
    problem = _retry_failure(operation, reply)
    if problem:
        return MutationAttempt.retry(problem, reply.retry_after)
    if reply.error == "credential":
        return _mutation_failure(
            operation, "defect", empty, FailureKind.AUTHENTICATION, "Acrobat Sign credentials are invalid"
        )
    first_attempt = call.context is None or call.context.attempt == 1
    if reply.error == "invalid_access_point" or reply.error == "too_large":
        if operation == "updateAgreementVisibility":
            if reply.error == "too_large":
                return _mutation_retry(
                    operation, FailureKind.RESPONSE_TOO_LARGE, "Acrobat Sign response exceeded the limit"
                )
            if first_attempt:
                return _mutation_failure(
                    operation,
                    "invalidResponse",
                    empty,
                    FailureKind.PROTOCOL,
                    "Acrobat Sign returned an unsafe API access point",
                )
        return _mutation_retry(operation, FailureKind.PROTOCOL, "Acrobat Sign response is inconclusive")
    if (
        (lookup and reply.status != 200)
        or (reply.discovery and reply.status != 200)
        or not 200 <= reply.status < 300
    ):
        if first_attempt and _definite_refusal(reply):
            if (
                reply.status == 404
                and not reply.discovery
                and (lookup or operation == "updateAgreementVisibility")
            ):
                return _mutation_failure(
                    operation,
                    "notFound",
                    empty,
                    FailureKind.NOT_FOUND,
                    "Acrobat Sign did not expose the agreement",
                )
            return _mutation_failure(
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"Acrobat Sign rejected HTTP {reply.status}",
            )
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Acrobat Sign response is inconclusive")
    if reply.error:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Acrobat Sign response was interrupted")
    return None


def _definite_refusal(reply: _Exchange) -> bool:
    if reply.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = _json_object(reply.body)
    except ValueError:
        return False
    return all(isinstance(document.get(key), str) and document[key] for key in ("code", "message"))


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except Exception:
        return False
    return True


def _reminder_unknown(call: Call, can_resend: bool) -> MutationAttempt[CreatedAgreementReminder]:
    failure = _operation_failure(
        "createAgreementReminder", FailureKind.TRANSPORT, "Acrobat Sign reminder outcome is unknown"
    )
    if can_resend:
        return MutationAttempt.retry(failure)
    return MutationAttempt.uncertain(CreatedAgreementReminder(), failure, _receipt(call, ""))
