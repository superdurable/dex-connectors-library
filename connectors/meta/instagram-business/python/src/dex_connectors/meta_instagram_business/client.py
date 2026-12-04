# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Instagram Graph API media listing with Go-compatible provider decisions."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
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

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_ACCOUNT_DEFINITION, GET_MEDIA_DEFINITION, LIST_MEDIA_DEFINITION
from ._graph_error import decode_graph_error, decode_graph_json, graph_fields
from .models import (
    GetAccountInput,
    GetMediaInput,
    InstagramAccount,
    InstagramMedia,
    ListMediaInput,
    MediaListPage,
)

Output = TypeVar("Output")
_NUMERIC_ID = re.compile(r"[0-9]{1,40}\Z")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A classified provider branch or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply this decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


def _decision(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "instagram-business", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _decision(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
    ).with_empty(empty)


def _numeric_id(value: object) -> bool:
    return isinstance(value, str) and _NUMERIC_ID.fullmatch(value) is not None


class Client:
    """Resolve a User token per call and read bounded Graph API responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Instagram Business configuration and credentials are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 0:
            raise ValueError("Meta response limit must be positive")
        if config.timeout_seconds < 0:
            raise ValueError("Meta timeout must be positive")
        self.base_url = validate_base_url(config.base_url or Config().base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or Config().timeout_seconds
        )
        self._owns_client = http_client is None

    def get_account(self) -> "GetAccountOperation":
        """Bind the professional account metadata query."""
        return GetAccountOperation(self)

    def get_media(self) -> "GetMediaOperation":
        """Bind the individual media metadata query."""
        return GetMediaOperation(self)

    def list_media(self) -> "ListMediaOperation":
        """Bind the media Query."""
        return ListMediaOperation(self)

    async def aclose(self) -> None:
        """Close the owned transport."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str) -> Any:
        """Fetch JSON or classify a provider failure without exposing its body."""
        try:
            credential = await self.credentials.resolve(call)
            access_token = credential.user_access_token.reveal()
            if not is_header_safe_credential(access_token):
                raise ValueError("invalid User token")
        except Exception:
            return _decision(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        try:
            request = self.http_client.build_request(
                "GET",
                self.base_url + path,
                headers={
                    "Accept": "application/json",
                    "Authorization": "Bearer " + access_token,
                    "User-Agent": "Dex Connector (https://superdurable.io)",
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Outcome(
                "",
                Failure(FailureKind.TRANSPORT, "instagram-business", operation, "Meta request failed"),
                True,
            )
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            body = b""
            body_error: BodyTooLargeError | ProviderTransportError | None = None
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except (BodyTooLargeError, ProviderTransportError) as error:
                body_error = error
            if access_token.encode() in body:
                return _decision(
                    operation,
                    "defect",
                    FailureKind.AUTHENTICATION,
                    "connection credentials are unavailable or invalid",
                )
            if status == 429:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.RATE_LIMIT,
                        "instagram-business",
                        operation,
                        "Meta rate limited the request",
                    ),
                    True,
                    retry_after,
                )
            if status == 408 or status >= 500:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.AVAILABILITY,
                        "instagram-business",
                        operation,
                        "Meta is temporarily unavailable",
                    ),
                    True,
                    retry_after,
                )
            if status >= 400 and body_error is None:
                graph_error = decode_graph_error(body)
                if graph_error is not None and (graph_error.is_throttled or graph_error.is_transient):
                    kind = FailureKind.RATE_LIMIT if graph_error.is_throttled else FailureKind.AVAILABILITY
                    message = (
                        "Meta rate limited the request"
                        if graph_error.is_throttled
                        else "Meta reported a transient error"
                    )
                    return _Outcome(
                        "", Failure(kind, "instagram-business", operation, message), True, retry_after
                    )
            if status == 404:
                return _decision(
                    operation, "notFound", FailureKind.NOT_FOUND, "Meta did not find the resource"
                )
            if status != 200:
                return _decision(
                    operation,
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    f"Meta rejected HTTP {status}",
                )
            if isinstance(body_error, BodyTooLargeError):
                return _decision(
                    operation,
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Meta response exceeded the configured limit",
                )
            if body_error is not None:
                return _Outcome(
                    "",
                    Failure(
                        FailureKind.TRANSPORT,
                        "instagram-business",
                        operation,
                        "Meta response was interrupted",
                    ),
                    True,
                )
            try:
                return decode_graph_json(body)
            except (ValueError, UnicodeDecodeError):
                return _decision(
                    operation, "invalidResponse", FailureKind.PROTOCOL, "Meta returned invalid JSON"
                )
        finally:
            await response.aclose()


class ListMediaOperation:
    """Read one Instagram media page without comments or reactions."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated media listing contract."""
        return LIST_MEDIA_DEFINITION

    async def invoke(self, call: Call, input: ListMediaInput) -> QueryAttempt[MediaListPage]:
        """Read one bounded media page or select an optional branch."""
        empty = MediaListPage()
        if (
            not isinstance(input, ListMediaInput)
            or not _numeric_id(input.ig_user_id)
            or not isinstance(input.after, str)
            or len(input.after.encode("utf-8")) > 4096
            or any(char in input.after for char in "\r\n\x00")
        ):
            return _decision(
                "listMedia", "defect", FailureKind.VALIDATION, "Instagram account ID or cursor is invalid"
            ).with_empty(empty)
        query = {"fields": "id,caption,media_type,timestamp,permalink", "limit": "100"}
        if input.after:
            query["after"] = input.after
        response = await self.client.get(call, "listMedia", f"/{input.ig_user_id}/media?{urlencode(query)}")
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        response = graph_fields(response)
        if (
            not isinstance(response, dict)
            or not isinstance(response.get("data"), list)
            or len(response["data"]) > 100
        ):
            return _invalid("listMedia", empty)
        paging = {} if response.get("paging") is None else graph_fields(response["paging"])
        if not isinstance(paging, dict):
            return _invalid("listMedia", empty)
        cursors = {} if paging.get("cursors") is None else graph_fields(paging["cursors"])
        if not isinstance(cursors, dict):
            return _invalid("listMedia", empty)
        after = "" if cursors.get("after") is None else cursors["after"]
        if not isinstance(after, str) or len(after.encode("utf-8")) > 4096:
            return _invalid("listMedia", empty)
        media = []
        for item in response["data"]:
            media_item = _project_media(item)
            if media_item is None:
                return _invalid("listMedia", empty)
            media.append(media_item)
        return QueryAttempt.branch_result("listed", MediaListPage(tuple(media), after), Receipt())


def _project_media(payload: object) -> InstagramMedia | None:
    value = graph_fields(payload)
    if value is None or not _numeric_id(value.get("id")):
        return None
    caption = "" if value.get("caption") is None else value["caption"]
    media_type = value.get("media_type")
    timestamp = value.get("timestamp")
    permalink = "" if value.get("permalink") is None else value["permalink"]
    if (
        not isinstance(caption, str)
        or not isinstance(media_type, str)
        or not media_type
        or not isinstance(timestamp, str)
        or not timestamp
        or not isinstance(permalink, str)
        or (permalink and not permalink.startswith("https://"))
    ):
        return None
    return InstagramMedia(value["id"], caption, timestamp, permalink, media_type)


class GetAccountOperation:
    """Read public identity and media count for a professional Instagram account."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client used to resolve each request's credentials."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated account query definition."""
        return GET_ACCOUNT_DEFINITION

    async def invoke(self, call: Call, input: GetAccountInput) -> QueryAttempt[InstagramAccount]:
        """Read one account or classify the Graph failure with an empty account result."""
        empty = InstagramAccount()
        if not isinstance(input, GetAccountInput) or not _numeric_id(input.ig_user_id):
            return _decision(
                "getAccount", "defect", FailureKind.VALIDATION, "Instagram account ID is invalid"
            ).with_empty(empty)
        response = await self.client.get(
            call, "getAccount", f"/{input.ig_user_id}?" + urlencode({"fields": "id,username,media_count"})
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        fields = graph_fields(response)
        if fields is None:
            return _invalid("getAccount", empty)
        count, username = fields.get("media_count"), fields.get("username")
        if (
            not _numeric_id(fields.get("id"))
            or not isinstance(username, str)
            or not username
            or type(count) is not int
            or not 0 <= count < 1 << 63
        ):
            return _invalid("getAccount", empty)
        return QueryAttempt.branch_result("found", InstagramAccount(fields["id"], username, count), Receipt())


class GetMediaOperation:
    """Read one accessible media object, projecting its public fields."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client used to resolve each request's credentials."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated individual media query definition."""
        return GET_MEDIA_DEFINITION

    async def invoke(self, call: Call, input: GetMediaInput) -> QueryAttempt[InstagramMedia]:
        """Read one media object or classify the Graph failure with an empty media result."""
        empty = InstagramMedia()
        if not isinstance(input, GetMediaInput) or not _numeric_id(input.media_id):
            return _decision(
                "getMedia", "defect", FailureKind.VALIDATION, "Instagram media ID is invalid"
            ).with_empty(empty)
        response = await self.client.get(
            call,
            "getMedia",
            f"/{input.media_id}?" + urlencode({"fields": "id,caption,media_type,timestamp,permalink"}),
        )
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        media = _project_media(response)
        if media is None:
            return _invalid("getMedia", empty)
        return QueryAttempt.branch_result("found", media, Receipt())
