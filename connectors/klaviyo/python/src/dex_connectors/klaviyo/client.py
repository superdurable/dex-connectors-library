# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Klaviyo profile reads and deduplicated event writes with Go-compatible classification."""

import hashlib
import json
import re
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from ipaddress import ip_address
from typing import Any
from urllib.parse import parse_qsl, quote, urlencode, urlsplit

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

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    ACCEPTED as ACCEPTED,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    CREATE_EVENT_DEFINITION as CREATE_EVENT_DEFINITION,
)
from ._generated.definitions import (
    CREATE_EVENT_OPERATION_ID as CREATE_EVENT_OPERATION_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_PROFILE_DEFINITION as GET_PROFILE_DEFINITION,
)
from ._generated.definitions import (
    GET_PROFILE_OPERATION_ID as GET_PROFILE_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import LIST_PROFILES_DEFINITION, LIST_PROFILES_OPERATION_ID, LISTED
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import (
    CreateEventInput,
    EventAcceptance,
    GetProfileInput,
    ListProfilesInput,
    Profile,
    ProfilesPage,
)

API_REVISION = "2026-10-15"
_DEFAULT_BASE_URL = "https://a.klaviyo.com/api"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_MAX_EVENT_PAYLOAD_BYTES = 1 << 20
_EMAIL = re.compile(r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Klaviyo configuration is required")
        if credentials is None:
            raise ValueError("Klaviyo credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Klaviyo timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def get_profile(self) -> "GetProfileOperation":
        """Bind the profile Query to this client."""
        return GetProfileOperation(self)

    def list_profiles(self) -> "ListProfilesOperation":
        """Bind the paginated profile Query."""
        return ListProfilesOperation(self)

    def create_event(self) -> "CreateEventOperation":
        """Bind the deduplicated event Mutation to this client."""
        return CreateEventOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def build_request(
        self, call: Call, operation: str, method: str, path: str, body: bytes | None
    ) -> httpx.Request | Failure:
        """Build one authenticated JSON:API request, or return the defect Failure."""
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                # AVAILABILITY tells callers to Retry; nothing was sent.
                return _failure(
                    operation, FailureKind.AVAILABILITY, "Klaviyo credentials are temporarily unavailable"
                )
            credentials = None
        try:
            key = "" if credentials is None else credentials.private_api_key.reveal()
        except AttributeError:
            key = ""
        if not isinstance(key, str) or not key or not is_header_safe_credential(key):
            return _failure(
                operation, FailureKind.AUTHENTICATION, "Klaviyo credentials are unavailable or invalid"
            )
        try:
            return self.http_client.build_request(
                method,
                self.base_url + path,
                content=body,
                headers={
                    "Authorization": "Klaviyo-API-Key " + key,
                    "Accept": "application/vnd.api+json",
                    "Content-Type": "application/vnd.api+json",
                    "revision": API_REVISION,
                },
            )
        except (httpx.HTTPError, ValueError):
            return _failure(operation, FailureKind.LOCAL_DEFECT, "Klaviyo request could not be built")


class GetProfileOperation:
    """Read one Klaviyo profile by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Klaviyo client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_PROFILE_DEFINITION

    async def invoke(self, call: Call, input: GetProfileInput) -> QueryAttempt[Profile]:
        """Validate the ID, read once, then select a branch or safe retry."""
        operation = GET_PROFILE_OPERATION_ID
        if (
            not isinstance(input, GetProfileInput)
            or not isinstance(input.id, str)
            or not input.id.strip()
            or any(character in input.id for character in "/?&#")
        ):
            return _query_branch(DEFECT, FailureKind.VALIDATION, "profile ID is invalid")
        request = await self.client.build_request(
            call, operation, "GET", "/profiles/" + quote(input.id, safe=""), None
        )
        if isinstance(request, Failure) and request.kind == FailureKind.AVAILABILITY:
            return QueryAttempt.retry(request)
        if isinstance(request, Failure):
            return QueryAttempt.branch_result(DEFECT, Profile(), Receipt(), request)
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return QueryAttempt.retry(
                _failure(operation, FailureKind.TRANSPORT, "Klaviyo profile response is unavailable")
            )
        try:
            status = response.status_code
            if _is_retry_status(status):
                return QueryAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        "Klaviyo profile lookup is temporarily unavailable",
                    ),
                    _retry_after_seconds(response),
                )
            if status == 404:
                return _query_branch(NOT_FOUND, FailureKind.NOT_FOUND, "Klaviyo profile was not found")
            if status != 200:
                return _query_branch(
                    PROVIDER_REJECTED,
                    _rejection_kind(status),
                    f"Klaviyo rejected profile lookup with HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
            except BodyTooLargeError:
                return _query_branch(
                    INVALID_RESPONSE,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Klaviyo profile response exceeded the limit",
                )
            except ProviderTransportError:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "Klaviyo profile response was interrupted")
                )
            try:
                profile = _decode_profile(json.loads(body))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _query_branch(
                    INVALID_RESPONSE, FailureKind.PROTOCOL, "Klaviyo returned an invalid profile"
                )
            return QueryAttempt.branch_result(FOUND, profile, Receipt())
        finally:
            await response.aclose()


class ListProfilesOperation:
    """Read one bounded page of profile IDs and optional email addresses."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest's listProfiles definition."""
        return LIST_PROFILES_DEFINITION

    async def invoke(self, call: Call, input: ListProfilesInput) -> QueryAttempt[ProfilesPage]:
        """Filter by exact email and return only the opaque continuation cursor."""
        operation = LIST_PROFILES_OPERATION_ID
        if (
            type(input.page_size) is not int
            or not 0 <= input.page_size <= 100
            or not isinstance(input.cursor, str)
            or len(input.cursor.encode()) > 2048
            or any(char in input.cursor for char in "\x00\r\n")
            or not isinstance(input.email, str)
            or input.email
            and (len(input.email.encode()) > 320 or not _is_profile_email(input.email))
        ):
            return _page_failure(DEFECT, FailureKind.VALIDATION, "profile page or email filter is invalid")
        query = {"fields[profile]": "email", "page[size]": str(input.page_size or 20)}
        if input.cursor:
            query["page[cursor]"] = input.cursor
        if input.email:
            quoted = "".join(
                char
                if char.isprintable()
                else f"\\u{ord(char):04x}"
                if ord(char) <= 0xFFFF
                else f"\\U{ord(char):08x}"
                for char in input.email
            )
            query["filter"] = f'equals(email,"{quoted}")'
        request = await self.client.build_request(
            call, operation, "GET", "/profiles?" + urlencode(query), None
        )
        if isinstance(request, Failure):
            return QueryAttempt.branch_result(DEFECT, ProfilesPage(), Receipt(), request)
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT, "profile list unavailable"))
        try:
            if _is_retry_status(response.status_code):
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.AVAILABILITY, "profile list temporarily unavailable"),
                    _retry_after_seconds(response),
                )
            if response.status_code != 200:
                return _page_failure(
                    PROVIDER_REJECTED,
                    _rejection_kind(response.status_code),
                    f"Klaviyo rejected profile list with HTTP {response.status_code}",
                )
            try:
                body = await read_bounded_body(response, self.client.max_response_bytes)
                page = _decode_profiles_page(body)
            except BodyTooLargeError:
                return _page_failure(
                    INVALID_RESPONSE, FailureKind.RESPONSE_TOO_LARGE, "profile list too large"
                )
            except ProviderTransportError:
                return QueryAttempt.retry(
                    _failure(operation, FailureKind.TRANSPORT, "profile list interrupted")
                )
            except (ValueError, TypeError, UnicodeError):
                return _page_failure(INVALID_RESPONSE, FailureKind.PROTOCOL, "invalid Klaviyo profile list")
            return QueryAttempt.branch_result(LISTED, page, Receipt())
        finally:
            await response.aclose()


def _is_profile_email(value: str) -> bool:
    local, separator, domain = value.partition("@")
    atom = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~\-\u0080-\U0010ffff]+"
    dot_atom = rf"{atom}(?:\.{atom})*"
    if not separator or not re.fullmatch(dot_atom, local):
        return False
    if domain.startswith("[") and domain.endswith("]") and "%" not in domain:
        try:
            ip_address(domain[1:-1])
            return True
        except ValueError:
            return False
    return re.fullmatch(dot_atom, domain) is not None


def _page_failure(branch: str, kind: FailureKind, message: str) -> QueryAttempt[ProfilesPage]:
    return QueryAttempt.branch_result(
        branch, ProfilesPage(), Receipt(), _failure(LIST_PROFILES_OPERATION_ID, kind, message)
    )


def _decode_profiles_page(body: bytes) -> ProfilesPage:
    def invalid_constant(_: str) -> None:
        raise ValueError("invalid JSON number")

    document = _object(
        json.loads(
            body.decode("utf-8", errors="replace"),
            object_pairs_hook=lambda pairs: {key.lower(): value for key, value in pairs},
            parse_constant=invalid_constant,
        )
    )
    rows = document.get("data")
    if not isinstance(rows, list):
        raise ValueError("profile list missing")
    profiles = []
    for row in rows:
        profile = _object(row)
        if profile.get("attributes") is not None:
            _object(profile["attributes"])
        profiles.append(_decode_profile({"data": profile}))
    links = document.get("links")
    next_link = None if links is None else _object(links).get("next")
    if next_link is None or next_link == "":
        return ProfilesPage(tuple(profiles))
    if not isinstance(next_link, str) or re.search(r"[\x00-\x1f\x7f]", next_link):
        raise ValueError("invalid pagination link")
    url = urlsplit(next_link)
    authority = url.netloc.rsplit("@", 1)[-1]
    port = authority.rsplit("]", 1)[-1].partition(":")[2]
    if (
        url.scheme not in ("http", "https")
        or not url.hostname
        or " " in authority
        or (port and not re.fullmatch(r"[0-9]+", port))
        or re.search(r"%(?![a-fA-F0-9]{2})", url.path)
    ):
        raise ValueError("invalid pagination link")
    cursor = next(
        (
            value
            for part in url.query.split("&")
            if ";" not in part and not re.search(r"%(?![a-fA-F0-9]{2})", part)
            for key, value in parse_qsl(part, keep_blank_values=True)
            if key == "page[cursor]"
        ),
        "",
    )
    if not cursor or len(cursor.encode()) > 2048:
        raise ValueError("pagination cursor missing")
    return ProfilesPage(tuple(profiles), cursor)


class CreateEventOperation:
    """Submit one event; Klaviyo deduplicates repeats by the stable unique_id."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Klaviyo client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return CREATE_EVENT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateEventInput) -> IdempotencyKey:
        """Use the SHA-256 hex digest of the call ID as the event unique_id."""
        return IdempotencyKey(hashlib.sha256(str(call_id).encode()).hexdigest())

    async def invoke(self, call: Call, input: CreateEventInput) -> MutationAttempt[EventAcceptance]:
        """Validate, send one event, then select a branch or safe retry."""
        operation = CREATE_EVENT_OPERATION_ID
        if (
            not isinstance(input, CreateEventInput)
            or not _is_event_email(input.email)
            or not isinstance(input.metric_name, str)
            or not input.metric_name.strip()
            or not call.idempotency_key
        ):
            return _mutation_branch(
                DEFECT, FailureKind.VALIDATION, "email, metric name, and stable call identity are required"
            )
        try:
            body = json.dumps(_event_document(input, str(call.idempotency_key))).encode()
        except (TypeError, ValueError):
            body = b""
        if not body or len(body) > _MAX_EVENT_PAYLOAD_BYTES:
            return _mutation_branch(DEFECT, FailureKind.VALIDATION, "event payload is invalid or too large")
        request = await self.client.build_request(call, operation, "POST", "/events", body)
        if isinstance(request, Failure) and request.kind == FailureKind.AVAILABILITY:
            return MutationAttempt.retry(request)
        if isinstance(request, Failure):
            return MutationAttempt.branch_result(DEFECT, EventAcceptance(), Receipt(), request)
        try:
            response, _ = await send_traced(self.client.http_client, request)
        except ProviderTransportError:
            return MutationAttempt.retry(
                _failure(operation, FailureKind.TRANSPORT, "Klaviyo event response is unavailable")
            )
        try:
            status = response.status_code
            if _is_retry_status(status):
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        "Klaviyo event submission is temporarily unavailable",
                    ),
                    _retry_after_seconds(response),
                )
            if status == 202:
                return MutationAttempt.branch_result(ACCEPTED, EventAcceptance(True), Receipt())
            if status not in _DEFINITE_REFUSAL_STATUSES:
                # The unique_id deduplicates a resend, so an unknown answer retries.
                return MutationAttempt.retry(
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        f"Klaviyo answered event submission with HTTP {status}, so its outcome is unknown",
                    )
                )
            return _mutation_branch(
                PROVIDER_REJECTED,
                _rejection_kind(status),
                f"Klaviyo rejected event submission with HTTP {status}",
            )
        finally:
            await response.aclose()


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure no later attempt clears; every other resolve error is transient."""
    # Imported here because the generated connection module imports this client.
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


def _event_document(input: CreateEventInput, unique_id: str) -> dict[str, Any]:
    properties: dict[str, str] | None = dict(input.properties) if input.properties else None
    return {
        "data": {
            "type": "event",
            "attributes": {
                "properties": properties,
                "metric": {"data": {"type": "metric", "attributes": {"name": input.metric_name}}},
                "profile": {"data": {"type": "profile", "attributes": {"email": input.email}}},
                "unique_id": unique_id,
            },
        }
    }


def _decode_profile(document: Any) -> Profile:
    data = _object(_object(document).get("data") or {})
    attributes = _object(data.get("attributes") or {})
    profile_type = data.get("type")
    profile_id = data.get("id")
    email = attributes.get("email")
    email = "" if email is None else email
    if (
        profile_type != "profile"
        or not isinstance(profile_id, str)
        or not profile_id
        or not isinstance(email, str)
    ):
        raise ValueError
    return Profile(profile_id, email)


def _is_event_email(value: object) -> bool:
    return isinstance(value, str) and _EMAIL.fullmatch(value) is not None


def _is_retry_status(status: int) -> bool:
    return status in (408, 409, 429) or status >= 500


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _retry_after_seconds(response: httpx.Response) -> float:
    return parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _query_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[Profile]:
    return QueryAttempt.branch_result(
        branch, Profile(), Receipt(), _failure(GET_PROFILE_OPERATION_ID, kind, message)
    )


def _mutation_branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[EventAcceptance]:
    return MutationAttempt.branch_result(
        branch, EventAcceptance(), Receipt(), _failure(CREATE_EVENT_OPERATION_ID, kind, message)
    )


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return value


Config.__doc__ = "Klaviyo HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Klaviyo private API key, resolved anew for every provider attempt."
