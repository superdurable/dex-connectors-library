# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Segment source reads with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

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
    CREATE_SOURCE_DEFINITION,
    DELETE_SOURCE_DEFINITION,
    GET_SOURCE_DEFINITION,
    LIST_SOURCES_DEFINITION,
    UPDATE_SOURCE_DEFINITION,
)
from .models import (
    CreateSourceInput,
    DeletedSource,
    DeleteSourceInput,
    GetSourceInput,
    ListSourcesInput,
    SourcePage,
    SourceProfile,
    UpdateSourceInput,
)


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "segment", "getSource", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[SourceProfile]:
    return QueryAttempt.branch_result(branch, SourceProfile(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[SourceProfile]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_source_id(source_id: object) -> bool:
    return (
        isinstance(source_id, str)
        and 0 < len(source_id) <= 255
        and all(
            character in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
            for character in source_id
        )
    )


def _decode_source(body: bytes, requested_source_id: str) -> SourceProfile:
    result = _source_profile(_response_data(body).get("source"))
    if result.id != requested_source_id:
        raise ValueError("unexpected source ID")
    return result


def _source_profile(data: object) -> SourceProfile:
    if (
        not isinstance(data, dict)
        or not _valid_source_id(data.get("id"))
        or not isinstance(data.get("slug"), str)
        or not data["slug"].strip()
        or not isinstance(data.get("name"), str)
    ):
        raise ValueError("source identity, slug, or name missing")
    return SourceProfile(data["id"], data["slug"], data["name"])


class Client:
    """Resolve an API key per call and read selected source metadata."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Segment configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Segment request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_source(self) -> GetSourceOperation:
        """Bind the getSource Query to this client."""
        return GetSourceOperation(self)

    def create_source(self) -> CreateSourceOperation:
        """Bind the CreateSource operation to this client."""
        return CreateSourceOperation(self)

    def delete_source(self) -> DeleteSourceOperation:
        """Bind the DeleteSource operation to this client."""
        return DeleteSourceOperation(self)

    def list_sources(self) -> ListSourcesOperation:
        """Bind the ListSources operation to this client."""
        return ListSourcesOperation(self)

    def update_source(self) -> UpdateSourceOperation:
        """Bind the UpdateSource operation to this client."""
        return UpdateSourceOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _api_key(self, call: Call) -> str:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
        except Exception:
            return ""
        return api_key if is_header_safe_credential(api_key) else ""

    async def _request(
        self, call: Call, method: str, path: str, body: bytes | None = None, *, api_key: str | None = None
    ) -> _Exchange:
        api_key = await self._api_key(call) if api_key is None else api_key
        if not api_key:
            return _Exchange(error="credential")
        try:
            headers = {"Accept": "application/json", "Authorization": "Bearer " + api_key}
            if body is not None:
                headers["Content-Type"] = "application/json"
            request = self.http_client.build_request(
                method, self.base_url + path, headers=headers, content=body
            )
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


class GetSourceOperation:
    """Read one Source's ID, slug, and display name."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_SOURCE_DEFINITION

    async def invoke(self, call: Call, input: GetSourceInput) -> QueryAttempt[SourceProfile]:
        """Classify source lookup outcomes consistently with Go."""
        if not isinstance(input, GetSourceInput) or not _valid_source_id(input.source_id):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "sourceId must contain 1–255 URL-safe characters",
            )
        exchange = await self.client._request(call, "GET", f"/sources/{input.source_id}")
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Segment credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Segment request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Segment rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY,
                "Segment is temporarily unavailable",
                exchange.retry_after,
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Segment did not expose the source")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Segment rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Segment response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Segment response was interrupted")
        try:
            source_profile = _decode_source(exchange.body, input.source_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Segment returned invalid source JSON")
        return QueryAttempt.branch_result("found", source_profile, Receipt())


class ListSourcesOperation:
    """Read a page of public source identities."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return LIST_SOURCES_DEFINITION

    async def invoke(self, call: Call, input: ListSourcesInput) -> QueryAttempt[SourcePage]:
        """Read one page, preserving the provider's opaque cursor."""
        operation = "listSources"
        if type(input.count) is not int or not 0 <= input.count <= 1000 or not _valid_cursor(input.cursor):
            failure = _operation_failure(operation, FailureKind.VALIDATION, "source pagination is invalid")
            return QueryAttempt.branch_result("defect", SourcePage(), Receipt(), failure)
        params = {}
        if input.count:
            params["pagination.count"] = str(input.count)
        if input.cursor:
            params["pagination.cursor"] = input.cursor
        path = "/sources" + ("?" + urlencode(params) if params else "")
        exchange = await self.client._request(call, "GET", path)
        retry = _retry_reason(exchange)
        if retry:
            return QueryAttempt.retry(_operation_failure(operation, retry[0], retry[1]), retry[2])
        if exchange.error == "credential":
            branch, kind, message = "defect", FailureKind.AUTHENTICATION, "Segment credentials are invalid"
        elif exchange.status != 200:
            branch, kind, message = (
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Segment rejected the source list",
            )
        elif exchange.error == "too_large":
            branch, kind, message = (
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Segment source list exceeded the limit",
            )
        elif exchange.error:
            failure = _operation_failure(operation, FailureKind.TRANSPORT, "Segment response was interrupted")
            return QueryAttempt.retry(failure)
        else:
            try:
                page = _source_page(exchange.body)
                return QueryAttempt.branch_result("listed", page, Receipt())
            except ValueError:
                branch, kind, message = (
                    "invalidResponse",
                    FailureKind.PROTOCOL,
                    "Segment returned invalid source list JSON",
                )
        return QueryAttempt.branch_result(
            branch, SourcePage(), Receipt(), _operation_failure(operation, kind, message)
        )


class CreateSourceOperation:
    """Create a Source with a durable bound on possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return CREATE_SOURCE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateSourceInput) -> IdempotencyKey:
        """Use the stable Dex call ID for checkpoint correlation."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateSourceInput) -> MutationAttempt[SourceProfile]:
        """Claim one create attempt and confirm the returned public Source."""
        operation = "createSource"
        empty = SourceProfile()
        if (
            not _valid_source_id(input.slug)
            or not _valid_source_id(input.metadata_id)
            or type(input.enabled) is not bool
        ):
            return _branch_for(
                operation, "defect", empty, FailureKind.VALIDATION, "source slug or metadata ID is invalid"
            )
        try:
            fence = Fence(
                call, CREATE_SOURCE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _branch_for(
                operation, "defect", empty, FailureKind.LOCAL_DEFECT, "source dispatch fence is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry(FailureKind.AVAILABILITY, "create checkpoint unavailable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _unknown_create(
                False, FailureKind.TRANSPORT, "an earlier source creation may have succeeded"
            )
        can_resend = decision.prior_send_upper_bound + 1 < call.max_sends
        api_key = await self.client._api_key(call)
        if not api_key:
            if decision.prior_send_upper_bound:
                return _create_retry(
                    FailureKind.AUTHENTICATION, "earlier creation cannot be confirmed without credentials"
                )
            try:
                await fence.record_not_sent()
            except Exception:
                return _create_retry(FailureKind.AVAILABILITY, "source no-send checkpoint failed")
            return _branch_for(
                operation, "defect", empty, FailureKind.AUTHENTICATION, "Segment credentials are invalid"
            )
        body = _encode_body({"slug": input.slug, "metadataId": input.metadata_id, "enabled": input.enabled})

        async def send(_deadline: datetime) -> _Exchange:
            return await self.client._request(call, "POST", "/sources", body, api_key=api_key)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, InsufficientAttemptTimeError):
            return _create_retry(FailureKind.AVAILABILITY, "source dispatch checkpoint is unavailable")
        except TimeoutError:
            return _unknown_create(
                can_resend, FailureKind.TRANSPORT, "Segment source creation outcome is unknown"
            )
        if exchange.status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return _create_retry(FailureKind.AVAILABILITY, "source resend checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return _create_retry(kind, "Segment temporarily rejected source creation", exchange.retry_after)
        if exchange.error or exchange.status == 408 or exchange.status >= 500:
            return _unknown_create(
                can_resend, FailureKind.TRANSPORT, "Segment source creation outcome is unknown"
            )
        if exchange.status not in (200, 201):
            if not decision.prior_send_upper_bound and _is_definite_refusal(exchange):
                try:
                    await fence.record_can_resend()
                except Exception:
                    return _create_retry(FailureKind.AVAILABILITY, "source refusal checkpoint is unavailable")
                return _branch_for(
                    operation,
                    "providerRejected",
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    "Segment rejected source creation",
                )
            return _unknown_create(
                can_resend,
                FailureKind.AVAILABILITY,
                "Segment source creation outcome is unknown",
                exchange.retry_after,
            )
        try:
            profile = _source_profile(_response_data(exchange.body).get("source"))
            if profile.slug != input.slug:
                raise ValueError("unexpected source slug")
        except ValueError:
            return _unknown_create(
                can_resend, FailureKind.PROTOCOL, "Segment returned invalid created source JSON"
            )
        try:
            await fence.record_provider_id(profile.id)
        except Exception:
            return _create_retry(FailureKind.AVAILABILITY, "source result checkpoint is unavailable")
        return MutationAttempt.branch_result("created", profile, Receipt(provider_object_id=profile.id))


class UpdateSourceOperation:
    """Replace supplied public Source fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return UPDATE_SOURCE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateSourceInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this repeat-safe patch."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateSourceInput) -> MutationAttempt[SourceProfile]:
        """Patch an existing Source without losing explicit empty or false values."""
        operation = "updateSource"
        empty = SourceProfile()
        if (
            not _valid_source_id(input.source_id)
            or input.name is None
            and input.enabled is None
            or input.name is not None
            and (not isinstance(input.name, str) or _utf8_length(input.name) > 255)
            or input.enabled is not None
            and type(input.enabled) is not bool
        ):
            return _branch_for(
                operation, "defect", empty, FailureKind.VALIDATION, "source ID or update fields are invalid"
            )
        body = _encode_body(
            {k: v for k, v in (("name", input.name), ("enabled", input.enabled)) if v is not None}
        )
        exchange = await self.client._request(call, "PATCH", f"/sources/{input.source_id}", body)
        retry = _retry_reason(exchange)
        if retry:
            return MutationAttempt.retry(_operation_failure(operation, retry[0], retry[1]), retry[2])
        if exchange.error == "credential":
            return _branch_for(
                operation, "defect", empty, FailureKind.AUTHENTICATION, "Segment credentials are invalid"
            )
        if exchange.status != 200:
            if _is_definite_refusal(exchange):
                if exchange.status == 404:
                    return _branch_for(
                        operation,
                        "notFound",
                        empty,
                        FailureKind.NOT_FOUND,
                        "Segment did not expose the source",
                    )
                return _branch_for(
                    operation,
                    "providerRejected",
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    "Segment rejected the source update",
                )
            failure = _operation_failure(
                operation, FailureKind.AVAILABILITY, "Segment source update outcome is unknown"
            )
            return MutationAttempt.retry(failure, exchange.retry_after)
        if exchange.error:
            return MutationAttempt.retry(
                _operation_failure(
                    operation, FailureKind.TRANSPORT, "Segment update response was interrupted"
                )
            )
        try:
            profile = _decode_source(exchange.body, input.source_id)
        except ValueError:
            return MutationAttempt.retry(
                _operation_failure(operation, FailureKind.PROTOCOL, "Segment returned invalid source JSON")
            )
        return MutationAttempt.branch_result("updated", profile, Receipt())


class DeleteSourceOperation:
    """Delete a Source by stable ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation contract."""
        return DELETE_SOURCE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteSourceInput) -> IdempotencyKey:
        """Use the stable Dex call ID for this repeat-safe deletion."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteSourceInput) -> MutationAttempt[DeletedSource]:
        """Confirm deletion or an explicit absence response."""
        operation = "deleteSource"
        empty = DeletedSource()
        if not _valid_source_id(input.source_id):
            return _branch_for(operation, "defect", empty, FailureKind.VALIDATION, "source ID is invalid")
        exchange = await self.client._request(call, "DELETE", f"/sources/{input.source_id}")
        retry = _retry_reason(exchange)
        if retry:
            return MutationAttempt.retry(_operation_failure(operation, retry[0], retry[1]), retry[2])
        if exchange.error == "credential":
            return _branch_for(
                operation, "defect", empty, FailureKind.AUTHENTICATION, "Segment credentials are invalid"
            )
        if _is_definite_refusal(exchange):
            if exchange.status != 404:
                return _branch_for(
                    operation,
                    "providerRejected",
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    "Segment rejected the source deletion",
                )
            return MutationAttempt.branch_result("deleted", DeletedSource(input.source_id), Receipt())
        if _is_delete_success(exchange):
            return MutationAttempt.branch_result("deleted", DeletedSource(input.source_id), Receipt())
        failure = _operation_failure(
            operation, FailureKind.AVAILABILITY, "Segment source delete outcome is unknown"
        )
        return MutationAttempt.retry(failure, exchange.retry_after)


Output = TypeVar("Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _operation_failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "segment", operation, message)


def _branch_for(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, value, Receipt(), _operation_failure(operation, kind, message)
    )


def _create_retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[SourceProfile]:
    return MutationAttempt.retry(_operation_failure("createSource", kind, message), delay)


def _unknown_create(
    can_resend: bool, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[SourceProfile]:
    if can_resend:
        return _create_retry(kind, message, delay)
    return MutationAttempt.uncertain(
        SourceProfile(), _operation_failure("createSource", kind, message), Receipt()
    )


def _retry_reason(exchange: _Exchange) -> tuple[FailureKind, str, float] | None:
    if exchange.error == "request":
        return FailureKind.TRANSPORT, "Segment request failed", 0
    if exchange.status == 429:
        return FailureKind.RATE_LIMIT, "Segment rate limited the request", exchange.retry_after
    if exchange.status == 408 or exchange.status >= 500:
        return FailureKind.AVAILABILITY, "Segment is temporarily unavailable", exchange.retry_after
    return None


def _is_definite_refusal(exchange: _Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = json.loads(exchange.body)
    except ValueError:
        return False
    return (
        isinstance(document, dict)
        and isinstance(document.get("message"), str)
        and document["message"] != ""
        and "data" not in document
    )


def _is_delete_success(exchange: _Exchange) -> bool:
    if exchange.error:
        return False
    if exchange.status == 204:
        return not exchange.body
    if exchange.status != 200:
        return False
    try:
        return _response_data(exchange.body).get("status") == "SUCCESS"
    except ValueError:
        return False


def _response_data(body: bytes) -> dict[str, Any]:
    document = json.loads(body)
    data = document.get("data") if isinstance(document, dict) else None
    if not isinstance(data, dict):
        raise ValueError("source data missing")
    return data


def _source_page(body: bytes) -> SourcePage:
    data = _response_data(body)
    pagination = data.get("pagination")
    if pagination is None:
        pagination = {}
    sources = data.get("sources")
    if not isinstance(pagination, dict) or not isinstance(sources, list):
        raise ValueError("source page is invalid")
    cursor = pagination.get("current")
    count = pagination.get("totalEntries")
    cursor = "" if cursor is None else cursor
    count = 0 if count is None else count
    if not isinstance(cursor, str) or type(count) is not int or not 0 <= count < 1 << 63:
        raise ValueError("source pagination is invalid")
    return SourcePage(tuple(_source_profile(source) for source in sources), cursor, count)


def _valid_cursor(value: object) -> bool:
    return isinstance(value, str) and _utf8_length(value) <= 512 and "\r" not in value and "\n" not in value


def _utf8_length(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return 1 << 30


def _encode_body(fields: dict[str, object]) -> bytes:
    return json.dumps(fields, separators=(",", ":"), ensure_ascii=False).encode()
