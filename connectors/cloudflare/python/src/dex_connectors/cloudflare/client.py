# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Cloudflare zone listing and URL cache purges with Go-compatible branch classification."""

import ipaddress
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from functools import partial
from typing import Any, Never, TypeVar
from urllib.parse import quote, urlsplit

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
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
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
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
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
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
from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_ZONES_DEFINITION as LIST_ZONES_DEFINITION,
)
from ._generated.definitions import (
    LIST_ZONES_OPERATION_ID as LIST_ZONES_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    PURGE_CACHE_BY_URLS_DEFINITION as PURGE_CACHE_BY_URLS_DEFINITION,
)
from ._generated.definitions import (
    PURGE_CACHE_BY_URLS_OPERATION_ID as PURGE_CACHE_BY_URLS_OPERATION_ID,
)
from ._generated.definitions import (
    PURGED as PURGED,
)
from .models import (
    CachePurge,
    CreateDNSRecordInput,
    DeletedDNSRecord,
    DeleteDNSRecordInput,
    DNSRecord,
    DNSRecordsPage,
    GetDNSRecordInput,
    ListDNSRecordsInput,
    ListZonesInput,
    PurgeCacheByURLsInput,
    PurgeEntireCacheInput,
    PurgeRequest,
    UpdateDNSRecordInput,
    Zone,
    ZonesPage,
)

_DEFAULT_BASE_URL = "https://api.cloudflare.com/client/v4"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_MAX_PURGE_URLS = 30
_PATH_SEGMENT_SAFE = "$&+:=@"
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    404: FailureKind.NOT_FOUND,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A terminal or retry attempt whose empty value the calling operation supplies."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0
    status: int = 0

    def as_query(self, empty: Output) -> QueryAttempt[Output]:
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)

    def as_mutation(self, empty: Output) -> MutationAttempt[Output]:
        if self.is_retry:
            return MutationAttempt.retry(self.failure, self.retry_after_seconds)
        return MutationAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


@dataclass(frozen=True, slots=True)
class _Success:
    """A decoded happy-branch value."""

    value: Any


@dataclass(frozen=True, slots=True)
class _Response:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Cloudflare configuration is required")
        if credentials is None:
            raise ValueError("Cloudflare credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Cloudflare timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_zones(self) -> "ListZonesOperation":
        """Bind the listZones Query to this client."""
        return ListZonesOperation(self)

    def purge_cache_by_urls(self) -> "PurgeCacheByURLsOperation":
        """Bind the purgeCacheByURLs Mutation to this client."""
        return PurgeCacheByURLsOperation(self)

    def create_dns_record(self) -> "CreateDNSRecordOperation":
        """Bind the create dns record operation."""
        return CreateDNSRecordOperation(self)

    def purge_entire_cache(self) -> "PurgeEntireCacheOperation":
        """Bind the purge entire cache operation."""
        return PurgeEntireCacheOperation(self)

    def list_dns_records(self) -> "ListDNSRecordsOperation":
        """Bind the list dns records operation."""
        return ListDNSRecordsOperation(self)

    def get_dns_record(self) -> "GetDNSRecordOperation":
        """Bind the get dns record operation."""
        return GetDNSRecordOperation(self)

    def update_dns_record(self) -> "UpdateDNSRecordOperation":
        """Bind the update dns record operation."""
        return UpdateDNSRecordOperation(self)

    def delete_dns_record(self) -> "DeleteDNSRecordOperation":
        """Bind the delete dns record operation."""
        return DeleteDNSRecordOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def execute(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        body: bytes | None,
        has_not_found: bool,
        decode: Callable[[Any], Any],
    ) -> _Success | _Outcome:
        """Send one request and classify it exactly like the Go executeQuery and executeMutation helpers."""
        token = await self._resolve_token(call, operation)
        if isinstance(token, _Outcome):
            if (
                operation in _DNS_SAFE_WRITES
                and getattr(call.context, "attempt", 1) > 1
                and not token.is_retry
            ):
                return _outcome(
                    "",
                    operation,
                    FailureKind.TRANSPORT,
                    "an earlier Cloudflare write remains unconfirmed",
                    True,
                )
            return token
        response = await self._request(token, method, path, body)
        return _classify_response(call, operation, response, has_not_found, decode)

    async def _resolve_token(self, call: Call, operation: str) -> str | _Outcome:
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                return _outcome(
                    "",
                    operation,
                    FailureKind.AVAILABILITY,
                    "connection credentials are temporarily unavailable; nothing was sent",
                    True,
                )
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        token = credentials.api_token.reveal()
        if not token or not is_header_safe_credential(token):
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        return token

    async def _request(self, token: str, method: str, path: str, body: bytes | None) -> _Response:
        headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, content=body, headers=headers
            )
        except (httpx.HTTPError, ValueError):
            return _Response(error="build")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _Response(error="request")
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status in (408, 409, 429) or status >= 500:
                return _Response(status=status, retry_after=retry_after)
            try:
                response_body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Response(status=status, retry_after=retry_after, error="size")
            except ProviderTransportError:
                return _Response(status=status, error="read")
            return _Response(status=status, body=response_body, retry_after=retry_after)
        finally:
            await response.aclose()


class ListZonesOperation:
    """List the first page of Cloudflare zones."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ZONES_DEFINITION

    async def invoke(self, call: Call, input: ListZonesInput) -> QueryAttempt[ZonesPage]:
        """Read the first zone page once, then select a branch or safe retry."""
        result = await self.client.execute(
            call, LIST_ZONES_OPERATION_ID, "GET", "/zones", None, False, _decode_zones
        )
        if isinstance(result, _Outcome):
            return result.as_query(ZonesPage())
        return QueryAttempt.branch_result(LISTED, result.value, Receipt())


class PurgeCacheByURLsOperation:
    """Purge specific URLs from one zone; repeating the same purge has the same effect."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return PURGE_CACHE_BY_URLS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PurgeCacheByURLsInput) -> IdempotencyKey:
        """Identify the Dex call; purging the same URLs is repeat safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PurgeCacheByURLsInput) -> MutationAttempt[CachePurge]:
        """Validate, purge once, then select a branch or safe retry."""
        operation = PURGE_CACHE_BY_URLS_OPERATION_ID
        message = _purge_validation_message(input)
        if message:
            return MutationAttempt.branch_result(
                DEFECT,
                CachePurge(),
                Receipt(),
                Failure(FailureKind.VALIDATION, CONNECTOR_ID, operation, message),
            )
        body = json.dumps({"files": list(input.urls)}, separators=(",", ":")).encode()
        path = "/zones/" + quote(input.zone_id, safe=_PATH_SEGMENT_SAFE) + "/purge_cache"
        result = await self.client.execute(call, operation, "POST", path, body, True, _decode_cache_purge)
        return _write_result(result, CachePurge(), PURGED)


def _purge_validation_message(input: PurgeCacheByURLsInput) -> str:
    if (
        not isinstance(input, PurgeCacheByURLsInput)
        or not isinstance(input.zone_id, str)
        or not input.zone_id.strip()
        or not 1 <= len(input.urls) <= _MAX_PURGE_URLS
    ):
        return "zoneId and 1 to 30 URLs are required"
    if not all(_is_absolute_http_url(raw_url) for raw_url in input.urls):
        return "each URL must be an absolute HTTP or HTTPS URL"
    return ""


def _is_absolute_http_url(raw_url: object) -> bool:
    if not isinstance(raw_url, str) or any(
        ord(character) < 0x20 or character == "\x7f" for character in raw_url
    ):
        return False
    try:
        parsed = urlsplit(raw_url)
    except ValueError:
        return False
    return (
        parsed.scheme in ("http", "https")
        and bool(parsed.netloc)
        and "@" not in parsed.netloc
        and " " not in parsed.netloc
    )


def _decode_zones(document: Any) -> ZonesPage:
    if not isinstance(document, dict):
        raise ValueError
    result = document.get("result")
    if _optional(document, "success", False) is not True or not isinstance(result, list):
        raise ValueError
    return ZonesPage(True, tuple(_decode_zone(zone) for zone in result))


def _decode_zone(document: Any) -> Zone:
    if document is None:
        return Zone()
    if not isinstance(document, dict):
        raise ValueError
    fields = tuple(_optional(document, name, "") for name in ("id", "name", "status"))
    if not all(isinstance(value, str) for value in fields):
        raise ValueError
    return Zone(*fields)


def _decode_cache_purge(document: Any) -> CachePurge:
    if not isinstance(document, dict) or _optional(document, "success", False) is not True:
        raise ValueError
    result = _optional(document, "result", {})
    if not isinstance(result, dict):
        raise ValueError
    purge_id = _optional(result, "id", "")
    if not isinstance(purge_id, str):
        raise ValueError
    return CachePurge(True, PurgeRequest(purge_id))


def _optional(document: dict[str, Any], name: str, default: Any) -> Any:
    """Return a JSON field, treating absent or null like Go's zero value."""
    value = document.get(name)
    return default if value is None else value


def _is_terminal_credential_error(error: Exception) -> bool:
    """Report a credential failure that no later attempt resolves without a person."""
    # The generated connection module imports this module, so its predicate loads lazily.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _outcome(
    branch: str,
    operation: str,
    kind: FailureKind,
    message: str,
    is_retry: bool = False,
    retry_after_seconds: float = 0,
) -> _Outcome:
    return _Outcome(branch, Failure(kind, CONNECTOR_ID, operation, message), is_retry, retry_after_seconds)


Config.__doc__ = "Cloudflare HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Cloudflare API token, resolved anew for every provider attempt."


class CreateDNSRecordOperation:
    """Create a DNS record in a selected zone."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.CREATE_DNS_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateDNSRecordInput) -> IdempotencyKey:
        """Correlate retries with the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateDNSRecordInput) -> MutationAttempt[DNSRecord]:
        """Validate the request and classify its outcome."""
        operation = "createDNSRecord"
        if not _valid_id(input.zone_id) or not _valid_record(input):
            return _mutation_defect(operation, DNSRecord(), "zone or DNS record is invalid")
        body = _record_body(input)
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _outcome(
                DEFECT, operation, FailureKind.LOCAL_DEFECT, "dispatch fence could not be initialized"
            ).as_mutation(DNSRecord())
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry(FailureKind.TRANSPORT, "dispatch checkpoint could not be trusted")
        prior_sends = decision.prior_send_upper_bound
        token = await self.client._resolve_token(call, operation)
        if isinstance(token, _Outcome):
            if prior_sends:
                return _create_retry(FailureKind.TRANSPORT, "earlier possible write remains unconfirmed")
            return _outcome(
                DEFECT, operation, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            ).as_mutation(DNSRecord())
        path = _records_path(input.zone_id)
        if decision.marker is not None and decision.marker.provider_id:
            record_id = decision.marker.provider_id
            if not _valid_id(record_id):
                return _create_uncertain(FailureKind.PROTOCOL, "saved provider identity is invalid")
            read_back = await self._read_back(call, path, record_id)
            if read_back is not None:
                return read_back
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _create_uncertain(FailureKind.TRANSPORT, "earlier creation cannot be confirmed")
        can_resend = prior_sends + 1 < call.max_sends
        try:
            response = await fence.dispatch(partial(self._dispatch, token, path, body))
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _create_retry(FailureKind.AVAILABILITY, "creation was not dispatched")
        except WriteWindowTimeoutError:
            return _unknown_creation(FailureKind.TRANSPORT, "creation outcome is unknown", can_resend)
        return await _resolve_creation(response, fence, prior_sends, can_resend)

    async def _dispatch(self, token: str, path: str, body: bytes, deadline: datetime) -> _Response:
        return await self.client._request(token, "POST", path, body)

    async def _read_back(self, call: Call, path: str, record_id: str) -> MutationAttempt[DNSRecord] | None:
        token = await self.client._resolve_token(call, "createDNSRecord")
        if not isinstance(token, _Outcome):
            response = await self.client._request(token, "GET", path + "/" + record_id, None)
            if response.status == 404:
                return None
            if response.status == 200 and not response.error:
                try:
                    record = _decode_dns_record(_json_body(response.body))
                except (ValueError, TypeError, RecursionError):
                    pass
                else:
                    return MutationAttempt.branch_result("created", record, Receipt())
        return _create_retry(FailureKind.AVAILABILITY, "creation read-back unavailable")


class PurgeEntireCacheOperation:
    """Purge the entire cache for one explicit zone."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.PURGE_ENTIRE_CACHE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PurgeEntireCacheInput) -> IdempotencyKey:
        """Correlate retries with the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PurgeEntireCacheInput) -> MutationAttempt[CachePurge]:
        """Validate the request and classify its outcome."""
        operation = "purgeEntireCache"
        empty = CachePurge()
        if not _valid_id(input.zone_id):
            return _mutation_defect(operation, empty, "zoneId is invalid")
        result = await self.client.execute(
            call,
            operation,
            "POST",
            "/zones/" + input.zone_id + "/purge_cache",
            b'{"purge_everything":true}',
            True,
            _decode_cache_purge,
        )
        return _write_result(result, empty, "purged")


class ListDNSRecordsOperation:
    """Read a page of DNS records in a selected zone."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return definitions.LIST_DNS_RECORDS_DEFINITION

    async def invoke(self, call: Call, input: ListDNSRecordsInput) -> QueryAttempt[DNSRecordsPage]:
        """Validate the request and classify its outcome."""
        operation = "listDNSRecords"
        empty = DNSRecordsPage()
        if (
            not _valid_id(input.zone_id)
            or type(input.page) is not int
            or type(input.per_page) is not int
            or input.page < 0
            or not 0 <= input.per_page <= 100
        ):
            return _outcome(
                DEFECT, operation, FailureKind.VALIDATION, "zoneId or pagination is invalid"
            ).as_query(empty)
        path = _records_path(input.zone_id) + f"?page={input.page or 1}&per_page={input.per_page or 100}"
        result = await self.client.execute(call, operation, "GET", path, None, True, _decode_dns_page)
        if isinstance(result, _Outcome):
            return result.as_query(empty)
        return QueryAttempt.branch_result("listed", result.value, Receipt())


class GetDNSRecordOperation:
    """Read a DNS record by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return definitions.GET_DNS_RECORD_DEFINITION

    async def invoke(self, call: Call, input: GetDNSRecordInput) -> QueryAttempt[DNSRecord]:
        """Validate the request and classify its outcome."""
        operation = "getDNSRecord"
        empty = DNSRecord()
        if not _valid_id(input.zone_id) or not _valid_id(input.record_id):
            return _outcome(
                DEFECT, operation, FailureKind.VALIDATION, "zoneId or recordId is invalid"
            ).as_query(empty)
        path = _records_path(input.zone_id) + "/" + input.record_id
        result = await self.client.execute(call, operation, "GET", path, None, True, _decode_dns_record)
        if isinstance(result, _Outcome):
            return result.as_query(empty)
        return QueryAttempt.branch_result("found", result.value, Receipt())


class UpdateDNSRecordOperation:
    """Replace a DNS record by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.UPDATE_DNS_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateDNSRecordInput) -> IdempotencyKey:
        """Correlate retries with the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateDNSRecordInput) -> MutationAttempt[DNSRecord]:
        """Validate the request and classify its outcome."""
        operation = "updateDNSRecord"
        empty = DNSRecord()
        if not _valid_id(input.zone_id) or not _valid_id(input.record_id) or not _valid_record(input):
            return _mutation_defect(operation, empty, "zone or DNS record is invalid")
        path = _records_path(input.zone_id) + "/" + input.record_id
        result = await self.client.execute(
            call, operation, "PUT", path, _record_body(input), True, _decode_dns_record
        )
        return _write_result(result, empty, "updated")


class DeleteDNSRecordOperation:
    """Delete a DNS record by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        if client is None:
            raise ValueError("Cloudflare client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return definitions.DELETE_DNS_RECORD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteDNSRecordInput) -> IdempotencyKey:
        """Correlate retries with the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteDNSRecordInput) -> MutationAttempt[DeletedDNSRecord]:
        """Validate the request and classify its outcome."""
        operation = "deleteDNSRecord"
        empty = DeletedDNSRecord()
        if not _valid_id(input.zone_id) or not _valid_id(input.record_id):
            return _mutation_defect(operation, empty, "zoneId or recordId is invalid")
        path = _records_path(input.zone_id) + "/" + input.record_id
        result = await self.client.execute(
            call, operation, "DELETE", path, None, True, _decode_deleted_record
        )
        return _write_result(result, empty, "deleted")


_DNS_SAFE_WRITES = {"purgeEntireCache", "updateDNSRecord", "deleteDNSRecord"}
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_CLOUDFLARE_ID = re.compile(r"[A-Za-z0-9_-]{1,32}")


def _classify_response(
    call: Call,
    operation: str,
    response: _Response,
    has_not_found: bool,
    decode: Callable[[Any], Any],
) -> _Success | _Outcome:
    expanded = operation in _DNS_SAFE_WRITES
    prior = expanded and getattr(call.context, "attempt", 1) > 1
    if response.error == "build":
        if prior:
            return _outcome("", operation, FailureKind.TRANSPORT, "earlier write remains unconfirmed", True)
        return _outcome(DEFECT, operation, FailureKind.LOCAL_DEFECT, "request could not be built")
    if response.error == "request":
        return _outcome("", operation, FailureKind.AVAILABILITY, "Cloudflare request failed", True)
    status = response.status
    if status in (408, 409, 429) or status >= 500:
        return _status_retry(operation, response)
    if status != 200:
        if (expanded or operation == "purgeCacheByURLs" and status != 404) and (
            prior or not _definite_refusal(status, response.body)
        ):
            return _outcome(
                "", operation, FailureKind.AVAILABILITY, "Cloudflare write outcome is unknown", True
            )
        return _status_outcome(operation, status, has_not_found)
    if response.error == "size":
        return _outcome(
            INVALID_RESPONSE,
            operation,
            FailureKind.RESPONSE_TOO_LARGE,
            "response exceeded the configured limit",
        )
    if response.error:
        return _outcome("", operation, FailureKind.AVAILABILITY, "response was interrupted", True)
    try:
        document = _json_body(response.body)
        if _rejection(document):
            if expanded:
                return _outcome(
                    "", operation, FailureKind.PROTOCOL, "Cloudflare write outcome is unknown", True
                )
            return _outcome(
                PROVIDER_REJECTED,
                operation,
                FailureKind.PROVIDER_REJECTION,
                "Cloudflare rejected the request",
            )
        return _Success(decode(document))
    except (ValueError, TypeError, RecursionError):
        return _outcome(INVALID_RESPONSE, operation, FailureKind.PROTOCOL, "response was malformed")


def _status_retry(operation: str, response: _Response) -> _Outcome:
    kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
    return _outcome(
        "", operation, kind, f"Cloudflare returned HTTP {response.status}", True, response.retry_after
    )


def _status_outcome(operation: str, status: int, has_not_found: bool = False) -> _Outcome:
    branch = NOT_FOUND if has_not_found and status == 404 else PROVIDER_REJECTED
    return _outcome(
        branch,
        operation,
        _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION),
        f"Cloudflare returned HTTP {status}",
    )


def _json_body(body: bytes) -> Any:
    return json.loads(body, parse_constant=_invalid_number)


def _invalid_number(value: str) -> Never:
    raise ValueError("Cloudflare returned a non-JSON number")


def _rejection(document: Any) -> bool:
    return _field(document, "success") is False


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        return _rejection(_json_body(body))
    except (ValueError, RecursionError):
        return False


def _field(document: Any, name: str) -> object:
    result: object = None
    if isinstance(document, dict):
        for key, value in document.items():
            if key.lower() == name:
                result = value
    return result


def _decode_record(record: Any) -> DNSRecord:
    identifier, record_type, name, content = (
        _field(record, key) for key in ("id", "type", "name", "content")
    )
    ttl = _field(record, "ttl")
    proxied = _field(record, "proxied")
    if (
        not isinstance(identifier, str)
        or not _valid_id(identifier)
        or not all(isinstance(value, str) and value for value in (record_type, name, content))
    ):
        raise ValueError("incomplete DNS record")
    if ttl is not None and (type(ttl) is not int or not -(1 << 63) <= ttl < (1 << 63)):
        raise ValueError("invalid DNS TTL")
    if proxied is not None and type(proxied) is not bool:
        raise ValueError("invalid DNS proxy status")
    return DNSRecord(identifier, str(record_type), str(name), str(content), ttl or 0, proxied or False)


def _decode_dns_record(document: Any) -> DNSRecord:
    if _field(document, "success") is not True:
        raise ValueError("missing DNS record")
    return _decode_record(_field(document, "result"))


def _decode_dns_page(document: Any) -> DNSRecordsPage:
    result = _field(document, "result")
    info = _field(document, "result_info")
    page = _field(info, "page")
    total = _field(info, "total_pages")
    if (
        _field(document, "success") is not True
        or not isinstance(result, list)
        or type(page) is not int
        or type(total) is not int
        or not 1 <= page < (1 << 63)
        or not 1 <= total < (1 << 63)
    ):
        raise ValueError("invalid DNS record page")
    return DNSRecordsPage(tuple(_decode_record(record) for record in result), page, total)


def _decode_deleted_record(document: Any) -> DeletedDNSRecord:
    identifier = _field(_field(document, "result"), "id")
    if (
        _field(document, "success") is not True
        or not isinstance(identifier, str)
        or not _valid_id(identifier)
    ):
        raise ValueError("missing deleted record")
    return DeletedDNSRecord(identifier)


def _valid_id(value: str) -> bool:
    return _CLOUDFLARE_ID.fullmatch(value) is not None


def _records_path(zone_id: str) -> str:
    return "/zones/" + zone_id + "/dns_records"


def _valid_record(data: CreateDNSRecordInput | UpdateDNSRecordInput) -> bool:
    if (
        not _valid_dns_text(data.name, 255)
        or data.name.strip() != data.name
        or not _valid_dns_text(data.content, 2048)
        or type(data.ttl) is not int
        or (data.ttl != 1 and not 60 <= data.ttl <= 86400)
    ):
        return False
    if data.type in ("A", "AAAA"):
        try:
            address = ipaddress.ip_address(data.content)
        except ValueError:
            return False
        ipv4 = (
            address.version == 4
            or isinstance(address, ipaddress.IPv6Address)
            and address.ipv4_mapped is not None
        )
        return "%" not in data.content and ipv4 == (data.type == "A")
    if data.type == "CNAME":
        return not any(character in data.content for character in " /:@")
    return data.type == "TXT" and not data.proxied


def _valid_dns_text(value: str, limit: int) -> bool:
    try:
        return 0 < len(value.encode()) <= limit and not any(
            ord(char) < 32 or 127 <= ord(char) <= 159 for char in value
        )
    except UnicodeEncodeError:
        return False


def _record_body(data: CreateDNSRecordInput | UpdateDNSRecordInput) -> bytes:
    return json.dumps(
        {
            "type": data.type,
            "name": data.name,
            "content": data.content,
            "ttl": data.ttl,
            "proxied": data.proxied,
        },
        separators=(",", ":"),
    ).encode()


def _write_result(outcome: _Success | _Outcome, empty: Output, branch: str) -> MutationAttempt[Output]:
    if isinstance(outcome, _Outcome):
        if outcome.branch == INVALID_RESPONSE:
            return MutationAttempt.retry(outcome.failure)
        return outcome.as_mutation(empty)
    return MutationAttempt.branch_result(branch, outcome.value, Receipt())


def _mutation_defect(operation: str, empty: Output, message: str) -> MutationAttempt[Output]:
    return _outcome(DEFECT, operation, FailureKind.VALIDATION, message).as_mutation(empty)


async def _resolve_creation(
    response: _Response,
    fence: Fence,
    prior_sends: int,
    can_resend: bool,
) -> MutationAttempt[DNSRecord]:
    operation = "createDNSRecord"
    if response.error in ("build", "request"):
        return _unknown_creation(FailureKind.TRANSPORT, "creation outcome is unknown", can_resend)
    if response.status in (429, 503):
        if not await _record_resend(fence):
            return _create_retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
        return _status_retry(operation, response).as_mutation(DNSRecord())
    if response.status >= 500 or response.status == 408:
        return _unknown_creation(FailureKind.AVAILABILITY, "creation outcome is unknown", can_resend)
    if response.status != 200:
        if (
            prior_sends
            or not _definite_refusal(response.status, response.body)
            or not await _record_resend(fence)
        ):
            return _create_retry(FailureKind.TRANSPORT, "provider write outcome is unknown")
        return _status_outcome(operation, response.status).as_mutation(DNSRecord())
    if response.error:
        return _unknown_creation(FailureKind.TRANSPORT, "creation response was incomplete", can_resend)
    try:
        document = _json_body(response.body)
        if _rejection(document):
            if prior_sends or not await _record_resend(fence):
                return _create_retry(FailureKind.TRANSPORT, "earlier possible write remains unconfirmed")
            return _outcome(
                PROVIDER_REJECTED,
                operation,
                FailureKind.PROVIDER_REJECTION,
                "Cloudflare rejected the request",
            ).as_mutation(DNSRecord())
        record = _decode_dns_record(document)
    except (ValueError, TypeError, RecursionError):
        return _unknown_creation(FailureKind.PROTOCOL, "creation response identity is invalid", can_resend)
    try:
        await fence.record_provider_id(record.id)
    except CheckpointError:
        # The response already confirms creation.
        pass
    return MutationAttempt.branch_result("created", record, Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _create_retry(kind: FailureKind, message: str) -> MutationAttempt[DNSRecord]:
    return MutationAttempt.retry(Failure(kind, "cloudflare", "createDNSRecord", message))


def _create_uncertain(kind: FailureKind, message: str) -> MutationAttempt[DNSRecord]:
    return MutationAttempt.uncertain(
        DNSRecord(), Failure(kind, "cloudflare", "createDNSRecord", message), Receipt()
    )


def _unknown_creation(kind: FailureKind, message: str, can_resend: bool) -> MutationAttempt[DNSRecord]:
    return _create_retry(kind, message) if can_resend else _create_uncertain(kind, message)
