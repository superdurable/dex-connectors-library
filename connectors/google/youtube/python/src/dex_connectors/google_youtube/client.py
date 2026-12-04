# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""YouTube Data API transport and Go-compatible provider classification."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from typing import Any, Generic, Literal, TypeVar, overload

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
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk.projectconfig import (
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
    ObjectNotFoundError,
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
)

from ._generated import definitions as management_contracts
from ._generated import models as management_models
from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    ADD_PLAYLIST_ITEM_DEFINITION,
    ADDED,
    DEFECT,
    FOUND,
    GET_CHANNEL_DEFINITION,
    GET_VIDEO_DEFINITION,
    INVALID_RESPONSE,
    LIST_PLAYLIST_ITEMS_DEFINITION,
    LISTED,
    NOT_FOUND,
    PROVIDER_REJECTED,
    QUOTA_EXHAUSTED,
    SEARCH_VIDEOS_DEFINITION,
    SEARCHED,
)
from .json_values import strict_json_loads
from .models import (
    AddedPlaylistItem,
    AddPlaylistItemInput,
    Channel,
    GetChannelInput,
    GetVideoInput,
    ListPlaylistItemsInput,
    PlaylistItem,
    PlaylistItemPage,
    SearchVideosInput,
    Video,
    VideoSearchPage,
    VideoSearchResult,
)
from .query_values import encode_query_values

# Resolve failures that only reconnection repairs; any other resolve failure is transient.
TERMINAL_CREDENTIAL_ERRORS = (
    ReauthorizationRequiredError,
    ObjectNotFoundError,
    ConnectionNotSelectedError,
    CredentialBrokerRejectedError,
)


def is_terminal_credential_error(error: BaseException) -> bool:
    """Report a resolve failure that only reconnection repairs, including malformed stored material."""
    # The generated connection module imports this module, so import it lazily.
    from ._generated.connection import is_credential_material_error

    return isinstance(error, TERMINAL_CREDENTIAL_ERRORS) or is_credential_material_error(error)


_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
_CHANNEL_ID = re.compile(r"UC[A-Za-z0-9_-]{22}\Z")
_PLAYLIST_ID = re.compile(r"[A-Za-z0-9_-]{2,64}\Z")
_HANDLE = re.compile(r"@?[A-Za-z0-9._-]{3,30}\Z")
_PAGE_TOKEN = re.compile(r"[A-Za-z0-9_-]+\Z")
_TIMESTAMP = re.compile(r"(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:\d{2})\Z")
_DOCUMENTED_REASONS = {
    "quotaExceeded",
    "dailyLimitExceeded",
    "rateLimitExceeded",
    "userRateLimitExceeded",
    "forbidden",
    "insufficientPermissions",
    "authError",
    "invalidCredentials",
    "badRequest",
    "invalidParameter",
    "videoNotFound",
    "playlistNotFound",
    "channelNotFound",
    "playlistItemsNotAccessible",
    "playlistContainsMaximumNumberOfVideos",
    "manualSortRequired",
    "videoAlreadyInPlaylist",
    "backendError",
    "notFound",
    "youtubeSignupRequired",
}
_Output = TypeVar("_Output")


@dataclass(frozen=True)
class _Outcome:
    disposition: str
    failure: Failure
    receipt: Receipt
    retry_after: float = 0
    # Credentials could not be resolved or refreshed, without a revoked grant.
    is_transient_credential_failure: bool = False
    status: int = 0
    is_unknown_write_outcome: bool = False


# The checkpoint provider ID of an insert YouTube accepted without a usable item ID; a saved
# provider ID makes later attempts only list the playlist, never insert.
ACCEPTED_INSERT_WITHOUT_ITEM_ID = "dex:acceptedWithoutItemId"

# Only these statuses prove YouTube refused a write; every other status is an unknown outcome.
_DEFINITE_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "youtube", operation, message)


def _inserted_item_id(body: bytes) -> str:
    """Return the playlist item ID an error response still carries, whatever its other fields hold."""
    try:
        value: Any = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return ""
    if isinstance(value, dict) and isinstance(value.get("id"), str):
        return str(value["id"])
    return ""


def _empty_receipt() -> Receipt:
    return Receipt()


@overload
def _branch(
    operation: str,
    branch: str,
    output: _Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
    *,
    mutation: Literal[False] = False,
) -> QueryAttempt[_Output]: ...


@overload
def _branch(
    operation: str,
    branch: str,
    output: _Output,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
    *,
    mutation: Literal[True],
) -> MutationAttempt[_Output]: ...


def _branch(
    operation: str,
    branch: str,
    output: Any,
    kind: FailureKind,
    message: str,
    receipt: Receipt | None = None,
    *,
    mutation: bool = False,
) -> Any:
    attempt_type = MutationAttempt if mutation else QueryAttempt
    return attempt_type.branch_result(
        branch, output, receipt or _empty_receipt(), _failure(operation, kind, message)
    )


def _as_object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("YouTube returned a malformed response")
    return value


def _object(value: dict[str, Any], key: str) -> dict[str, Any]:
    field = value.get(key, {})
    if field is None:
        return {}
    return _as_object(field)


def _text(value: dict[str, Any], key: str) -> str:
    field = value.get(key, "")
    if field is None:
        return ""
    if not isinstance(field, str):
        raise ValueError("YouTube returned a malformed response")
    return field


def _integer(value: dict[str, Any], key: str) -> int:
    field = value.get(key, 0)
    if field is None:
        return 0
    if type(field) is not int:
        raise ValueError("YouTube returned a malformed response")
    return field


def _items(value: dict[str, Any], *, required: bool) -> list[Any]:
    field = value.get("items")
    if field is None and not required:
        return []
    if not isinstance(field, list):
        raise ValueError("YouTube returned an incomplete page")
    return field


def _decode(body: bytes) -> dict[str, Any]:
    try:
        return _as_object(strict_json_loads(body))
    except (UnicodeError, json.JSONDecodeError, TypeError) as error:
        raise ValueError("YouTube returned a malformed response") from error


def _time(value: str, *, required: bool = False) -> datetime | None:
    if not value.strip():
        if required:
            raise ValueError("YouTube returned an invalid timestamp")
        return None
    match = _TIMESTAMP.fullmatch(value)
    if match is None:
        raise ValueError("YouTube returned an invalid timestamp")
    year, month, day, hour, minute, second = (int(part) for part in match.groups()[:6])
    if hour > 23 or minute > 59 or second > 59:
        raise ValueError("YouTube returned an invalid timestamp")
    fraction = (match.group(7) or "")[:6].ljust(6, "0")
    try:
        result = datetime(year, month, day, hour, minute, second, int(fraction), tzinfo=UTC)
        zone = match.group(8)
        if zone != "Z":
            offset_hour, offset_minute = int(zone[1:3]), int(zone[4:6])
            if offset_minute > 59:
                raise ValueError("invalid offset")
            offset = timedelta(hours=offset_hour, minutes=offset_minute)
            result += offset if zone[0] == "-" else -offset
        return result
    except ValueError as error:
        raise ValueError("YouTube returned an invalid timestamp") from error


def _count(value: dict[str, Any], key: str) -> int | None:
    field = value.get(key)
    if field is None:
        return None
    if not isinstance(field, str) or not re.fullmatch(r"[+]?[0-9]+", field):
        raise ValueError("YouTube returned an invalid statistic")
    result = int(field)
    if result > 2**63 - 1:
        raise ValueError("YouTube returned an invalid statistic")
    return result


def _page_token(value: str) -> str:
    if value and (len(value) > 256 or not _PAGE_TOKEN.fullmatch(value)):
        raise ValueError("YouTube returned an invalid nextPageToken")
    return value


def _page_query(max_results: int, page_token: str) -> dict[str, str]:
    if type(max_results) is not int or max_results < 0 or max_results > 50:
        raise ValueError("maxResults must be from 1 through 50, or zero for YouTube's default of 5")
    query: dict[str, str] = {}
    if max_results:
        query["maxResults"] = str(max_results)
    if page_token:
        if not isinstance(page_token, str) or len(page_token) > 256 or not _PAGE_TOKEN.fullmatch(page_token):
            raise ValueError("pageToken must be a nextPageToken returned by YouTube")
        query["pageToken"] = page_token
    return query


def _reason(body: bytes) -> str:
    try:
        errors = _object(_decode(body), "error").get("errors")
        if isinstance(errors, list) and errors:
            reason = _text(_as_object(errors[0]), "reason")
            return reason if reason in _DOCUMENTED_REASONS else ""
    except ValueError:
        pass
    return ""


class Client:
    """Execute authenticated YouTube requests through a call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("YouTube configuration and credential source are required")
        self.endpoint = validate_base_url(config.endpoint or Config().endpoint)
        self.max_response_bytes = config.max_response_bytes or Config().max_response_bytes
        if self.max_response_bytes <= 0:
            raise ValueError("YouTube maxResponseBytes must be positive")
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(25)

    def search_videos(self) -> SearchVideosOperation:
        """Return the video search Query."""
        return SearchVideosOperation(self)

    def get_video(self) -> GetVideoOperation:
        """Return the video read Query."""
        return GetVideoOperation(self)

    def get_channel(self) -> GetChannelOperation:
        """Return the channel read Query."""
        return GetChannelOperation(self)

    def list_playlist_items(self) -> ListPlaylistItemsOperation:
        """Return the playlist page Query."""
        return ListPlaylistItemsOperation(self)

    def add_playlist_item(self) -> AddPlaylistItemOperation:
        """Return the at-most-once playlist Mutation."""
        return AddPlaylistItemOperation(self)

    def list_channels(self) -> ListChannelsOperation:
        """Bind the listChannels operation."""
        return ListChannelsOperation(self)

    def update_channel(self) -> UpdateChannelOperation:
        """Bind the updateChannel operation."""
        return UpdateChannelOperation(self)

    def list_videos(self) -> ListVideosOperation:
        """Bind the listVideos operation."""
        return ListVideosOperation(self)

    def list_video_categories(self) -> ListVideoCategoriesOperation:
        """Bind the listVideoCategories operation."""
        return ListVideoCategoriesOperation(self)

    def rate_video(self) -> RateVideoOperation:
        """Bind the rateVideo operation."""
        return RateVideoOperation(self)

    def delete_video(self) -> DeleteVideoOperation:
        """Bind the deleteVideo operation."""
        return DeleteVideoOperation(self)

    def update_video(self) -> UpdateVideoOperation:
        """Bind the updateVideo operation."""
        return UpdateVideoOperation(self)

    def create_playlist(self) -> CreatePlaylistOperation:
        """Bind the createPlaylist operation."""
        return CreatePlaylistOperation(self)

    def get_playlist_item(self) -> GetPlaylistItemOperation:
        """Bind the getPlaylistItem operation."""
        return GetPlaylistItemOperation(self)

    def delete_playlist_item(self) -> DeletePlaylistItemOperation:
        """Bind the deletePlaylistItem operation."""
        return DeletePlaylistItemOperation(self)

    def get_playlist(self) -> GetPlaylistOperation:
        """Bind the getPlaylist operation."""
        return GetPlaylistOperation(self)

    def list_playlists(self) -> ListPlaylistsOperation:
        """Bind the listPlaylists operation."""
        return ListPlaylistsOperation(self)

    def update_playlist(self) -> UpdatePlaylistOperation:
        """Bind the updatePlaylist operation."""
        return UpdatePlaylistOperation(self)

    def delete_playlist(self) -> DeletePlaylistOperation:
        """Bind the deletePlaylist operation."""
        return DeletePlaylistOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP transport after Worker shutdown."""
        await self.http_client.aclose()

    def _receipt(self, call: Call, object_id: str, headers: httpx.Headers | None = None) -> Receipt:
        request_id = headers.get("X-Goog-Request-Id", "") if headers is not None else ""
        if len(request_id) > 128 or not _PAGE_TOKEN.fullmatch(request_id):
            request_id = ""
        return Receipt(call.id, "youtube", datetime.now(UTC), call.idempotency_key, object_id, request_id)

    async def _exchange(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        query: dict[str, str],
        object_id: str,
        body: bytes | None = None,
        requires_manage: bool = False,
        write_fence: Fence | None = None,
        expected_status: int | None = None,
    ) -> tuple[bytes, Receipt, _Outcome | None]:
        try:
            credential = await self.credentials.resolve(call)
        except Exception as error:
            if is_terminal_credential_error(error):
                failure = _failure(
                    operation, FailureKind.AUTHENTICATION, "the YouTube connection must be authorized again"
                )
                return b"", _empty_receipt(), _Outcome("rejected", failure, _empty_receipt())
            failure = _failure(
                operation,
                FailureKind.AUTHENTICATION,
                "YouTube connection credentials are temporarily unavailable",
            )
            return (
                b"",
                _empty_receipt(),
                _Outcome("retry", failure, _empty_receipt(), is_transient_credential_failure=True),
            )
        token = credential.access_token.reveal() if credential.access_token is not None else ""
        if not is_header_safe_credential(token):
            failure = _failure(
                operation,
                FailureKind.AUTHENTICATION,
                "YouTube connection credentials are unavailable or invalid",
            )
            return b"", _empty_receipt(), _Outcome("defect", failure, _empty_receipt())
        if requires_manage and credential.auth_method_id != "google-oauth-manage":
            receipt = self._receipt(call, object_id)
            failure = _failure(
                operation,
                FailureKind.AUTHORIZATION,
                f"{operation} requires a YouTube connection authorized with the "
                "google-oauth-manage method and its youtube scope",
            )
            return b"", receipt, _Outcome("rejected", failure, receipt)
        url = self.endpoint + path
        if query:
            url += "?" + encode_query_values(query)
        if write_fence is None:
            return await self._send_and_classify(
                call,
                operation,
                method,
                url,
                object_id,
                body,
                credential,
                token,
                is_fenced_write=False,
                expected_status=expected_status,
            )
        observed_statuses: list[int] = []
        try:
            return await write_fence.dispatch(
                lambda _: self._send_and_classify(
                    call,
                    operation,
                    method,
                    url,
                    object_id,
                    body,
                    credential,
                    token,
                    is_fenced_write=True,
                    observed_statuses=observed_statuses,
                )
            )
        except (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError):
            receipt = self._receipt(call, object_id)
            failure = _failure(operation, FailureKind.TRANSPORT, "the YouTube insert was not started")
            return b"", receipt, _Outcome("retry", failure, receipt)
        except TimeoutError:
            receipt = self._receipt(call, object_id)
            if any(200 <= status < 300 for status in observed_statuses):
                # The write window cut the body after 2xx headers, so the insert was accepted.
                failure = _failure(
                    operation,
                    FailureKind.TRANSPORT,
                    "YouTube accepted the insert but its response body could not be read",
                )
                return b"", receipt, _Outcome("acceptedUnreadable", failure, receipt)
            failure = _failure(operation, FailureKind.TRANSPORT, "YouTube did not return a complete response")
            return b"", receipt, _Outcome("writeUnconfirmed", failure, receipt)

    async def _send_and_classify(
        self,
        call: Call,
        operation: str,
        method: str,
        url: str,
        object_id: str,
        body: bytes | None,
        credential: Credentials,
        token: str,
        *,
        is_fenced_write: bool,
        observed_statuses: list[int] | None = None,
        expected_status: int | None = None,
    ) -> tuple[bytes, Receipt, _Outcome | None]:
        """Send once, resending after one refreshed 401, and classify the response.

        A fenced write retries as unprocessed only after a rate-limit refusal, HTTP 503, or a
        connection that never opened; any other failure after the claim may have applied the
        write. A 2xx whose body cannot be read is accepted and never resent. `observed_statuses`
        receives each status as its headers arrive, so a caller whose wait is cancelled during
        the body read still knows YouTube answered.
        """
        transport_disposition = "writeUnconfirmed" if is_fenced_write else "retry"
        for request_attempt in range(2):
            try:
                headers = {"Accept": "application/json", "Authorization": f"Bearer {token}"}
                if body is not None:
                    headers["Content-Type"] = "application/json"
                request = self.http_client.build_request(method, url, content=body, headers=headers)
            except (httpx.HTTPError, ValueError):
                receipt = self._receipt(call, object_id)
                failure = _failure(operation, FailureKind.LOCAL_DEFECT, "YouTube request could not be built")
                return b"", receipt, _Outcome("defect", failure, receipt)
            try:
                response, _ = await send_traced(self.http_client, request)
            except ProviderTransportError as error:
                receipt = self._receipt(call, object_id)
                if is_fenced_write and error.provably_not_sent:
                    failure = _failure(
                        operation, FailureKind.TRANSPORT, "YouTube could not be reached before sending"
                    )
                    return b"", receipt, _Outcome("retryUnprocessed", failure, receipt)
                failure = _failure(
                    operation, FailureKind.TRANSPORT, "YouTube did not return a complete response"
                )
                return b"", receipt, _Outcome(transport_disposition, failure, receipt)
            if observed_statuses is not None:
                observed_statuses.append(response.status_code)
            if (
                response.status_code == 401
                and request_attempt == 0
                and operation != "createPlaylist"
                and hasattr(self.credentials, "resolve_after_rejection")
            ):
                await response.aclose()
                try:
                    credential = await self.credentials.resolve_after_rejection(call)
                    token = credential.access_token.reveal() if credential.access_token is not None else ""
                    if is_header_safe_credential(token):
                        continue
                    failure = _failure(
                        operation,
                        FailureKind.AUTHENTICATION,
                        "YouTube connection credentials are unavailable or invalid",
                    )
                    return b"", _empty_receipt(), _Outcome("defect", failure, _empty_receipt())
                except Exception as error:
                    if is_terminal_credential_error(error):
                        failure = _failure(
                            operation,
                            FailureKind.AUTHENTICATION,
                            "the YouTube connection must be authorized again",
                        )
                        return b"", _empty_receipt(), _Outcome("rejected", failure, _empty_receipt())
                    failure = _failure(
                        operation,
                        FailureKind.AUTHENTICATION,
                        "YouTube connection credentials are temporarily unavailable",
                    )
                    return (
                        b"",
                        _empty_receipt(),
                        _Outcome("retry", failure, _empty_receipt(), is_transient_credential_failure=True),
                    )
            break
        receipt = self._receipt(call, object_id, response.headers)
        is_success = 200 <= response.status_code < 300
        is_error_body_too_large = False
        try:
            response_body = await read_bounded_body(
                response, self.max_response_bytes if is_success else 65536
            )
        except BodyTooLargeError:
            if is_success:
                failure = _failure(
                    operation,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "YouTube response exceeds the configured size limit",
                )
                disposition = "acceptedUnreadable" if is_fenced_write else "invalidResponse"
                return b"", receipt, _Outcome(disposition, failure, receipt)
            response_body, is_error_body_too_large = b"", True
        except ProviderTransportError:
            if is_fenced_write and is_success:
                failure = _failure(
                    operation,
                    FailureKind.TRANSPORT,
                    "YouTube accepted the insert but its response body could not be read",
                )
                return b"", receipt, _Outcome("acceptedUnreadable", failure, receipt)
            failure = _failure(operation, FailureKind.TRANSPORT, "YouTube did not return a complete response")
            return b"", receipt, _Outcome(transport_disposition, failure, receipt)
        if is_success:
            if expected_status is not None and response.status_code != expected_status:
                failure = _failure(
                    operation, FailureKind.PROTOCOL, "YouTube returned an unexpected success status"
                )
                return b"", receipt, _Outcome("retry", failure, receipt)
            return response_body, receipt, None
        reason = _reason(response_body)
        suffix = f", {reason}" if reason else ""
        status = response.status_code
        delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        if reason in {"quotaExceeded", "dailyLimitExceeded"}:
            disposition, kind, message = (
                "quotaExhausted",
                FailureKind.QUOTA_EXHAUSTED,
                f"the project's daily YouTube Data API quota is spent (HTTP {status}{suffix})",
            )
        elif status == 429 or reason in {"rateLimitExceeded", "userRateLimitExceeded"}:
            disposition, kind, message = (
                "retry",
                FailureKind.RATE_LIMIT,
                f"YouTube rate limited the request (HTTP {status}{suffix})",
            )
        elif status == 408 or status >= 500 and status != 501:
            disposition, kind, message = (
                "retry",
                FailureKind.AVAILABILITY,
                f"YouTube is temporarily unavailable (HTTP {status}{suffix})",
            )
        elif status == 401:
            disposition, kind, message = (
                "rejected",
                FailureKind.AUTHENTICATION,
                f"Google rejected the access token after one refresh (HTTP 401{suffix})",
            )
        elif status == 404:
            disposition, kind, message = (
                "notFound",
                FailureKind.NOT_FOUND,
                f"YouTube found no such video, channel, or playlist (HTTP 404{suffix})",
            )
        elif status == 403:
            disposition, kind, message = (
                "rejected",
                FailureKind.AUTHORIZATION,
                "YouTube denied access: check the youtube scope and that the account owns "
                f"the playlist (HTTP 403{suffix})",
            )
        elif status in (400, 409):
            disposition, kind, message = (
                "rejected",
                FailureKind.VALIDATION,
                f"YouTube rejected the request as invalid (HTTP {status}{suffix})",
            )
        elif 300 <= status < 400:
            disposition, kind, message = (
                "rejected",
                FailureKind.PROTOCOL,
                f"YouTube redirected the request (HTTP {status})",
            )
        else:
            disposition, kind, message = (
                "rejected",
                FailureKind.PROVIDER_REJECTION,
                f"YouTube rejected the request (HTTP {status}{suffix})",
            )
        failure = _failure(operation, kind, message)
        if is_fenced_write and _inserted_item_id(response_body):
            # An item ID contradicts any other status, so YouTube stored the insert; it is never resent.
            return response_body, receipt, _Outcome("acceptedUnreadable", failure, receipt)
        if disposition == "retry" and is_fenced_write:
            is_proven_refusal = kind == FailureKind.RATE_LIMIT or status == 503
            disposition = "retryUnprocessed" if is_proven_refusal else "writeUnconfirmed"
        is_retry = disposition in ("retry", "retryUnprocessed", "writeUnconfirmed")
        if (
            is_fenced_write
            and not is_retry
            and disposition != "quotaExhausted"
            and (
                not _definite_youtube_refusal(status, response_body)
                if operation == "createPlaylist"
                else status not in _DEFINITE_REFUSAL_STATUSES or is_error_body_too_large
            )
        ):
            # Any other status, such as 409, a redirect, or an unlisted 4xx, may follow an applied insert,
            # and an oversized refusal body might hide an item ID.
            disposition = "writeUnconfirmed"
        return (
            response_body,
            receipt,
            _Outcome(
                disposition,
                failure,
                receipt,
                delay if is_retry else 0,
                status=status,
                is_unknown_write_outcome=method != "GET"
                and not _definite_youtube_refusal(status, response_body),
            ),
        )


@overload
def _attempt_for_outcome(
    outcome: _Outcome, output: _Output, *, mutation: Literal[False] = False, has_not_found: bool = True
) -> QueryAttempt[_Output]: ...


@overload
def _attempt_for_outcome(
    outcome: _Outcome, output: _Output, *, mutation: Literal[True], has_not_found: bool = True
) -> MutationAttempt[_Output]: ...


def _attempt_for_outcome(
    outcome: _Outcome, output: Any, *, mutation: bool = False, has_not_found: bool = True
) -> Any:
    attempt_type = MutationAttempt if mutation else QueryAttempt
    if outcome.disposition == "retry":
        return attempt_type.retry(outcome.failure, outcome.retry_after)
    branch = {
        "notFound": NOT_FOUND if has_not_found else PROVIDER_REJECTED,
        "quotaExhausted": QUOTA_EXHAUSTED,
        "rejected": PROVIDER_REJECTED,
        "invalidResponse": INVALID_RESPONSE,
        "defect": DEFECT,
    }[outcome.disposition]
    return attempt_type.branch_result(branch, output, outcome.receipt, outcome.failure)


def _decode_search(body: bytes, max_results: int) -> VideoSearchPage:
    decoded = _decode(body)
    page_info = _object(decoded, "pageInfo")
    if not isinstance(decoded.get("pageInfo"), dict):
        raise ValueError("YouTube returned an incomplete search page")
    items = _items(decoded, required=True)
    if len(items) > max(max_results, 5) and len(items) > 50:
        raise ValueError("YouTube returned more results than the page size")
    results = []
    for raw in items:
        item = _as_object(raw)
        identity, snippet = _object(item, "id"), _object(item, "snippet")
        video_id, channel_id = _text(identity, "videoId"), _text(snippet, "channelId")
        if (
            _text(identity, "kind") != "youtube#video"
            or not _VIDEO_ID.fullmatch(video_id)
            or not _CHANNEL_ID.fullmatch(channel_id)
        ):
            raise ValueError("YouTube returned a search result that is not a valid video")
        published_at = _time(_text(snippet, "publishedAt"), required=True)
        assert published_at is not None
        results.append(
            VideoSearchResult(
                video_id,
                channel_id,
                _text(snippet, "channelTitle"),
                _text(snippet, "title"),
                _text(snippet, "description"),
                published_at,
            )
        )
    return VideoSearchPage(
        tuple(results), _page_token(_text(decoded, "nextPageToken")), _integer(page_info, "totalResults")
    )


def _decode_video(body: bytes, requested_id: str) -> Video | None:
    items = _items(_decode(body), required=True)
    if not items:
        return None
    if len(items) != 1:
        raise ValueError("YouTube returned a different or invalid video")
    return _convert_video(items[0], requested_id)


def _convert_video(raw: Any, requested_id: str) -> Video:
    item = _as_object(raw)
    snippet = _object(item, "snippet")
    if _text(item, "id") != requested_id or not _CHANNEL_ID.fullmatch(_text(snippet, "channelId")):
        raise ValueError("YouTube returned a different or invalid video")
    published_at = _time(_text(snippet, "publishedAt"), required=True)
    assert published_at is not None
    stats = _object(item, "statistics")
    return Video(
        requested_id,
        _text(snippet, "channelId"),
        _text(snippet, "channelTitle"),
        _text(snippet, "title"),
        _text(snippet, "description"),
        published_at,
        _text(_object(item, "contentDetails"), "duration"),
        _text(_object(item, "status"), "privacyStatus"),
        _count(stats, "viewCount"),
        _count(stats, "likeCount"),
        _count(stats, "commentCount"),
    )


def _decode_channel(body: bytes, requested_id: str) -> Channel | None:
    items = _items(_decode(body), required=False)
    if not items:
        return None
    if len(items) != 1:
        raise ValueError("YouTube returned more than one channel")
    item = _as_object(items[0])
    identity = _text(item, "id")
    if not _CHANNEL_ID.fullmatch(identity) or requested_id and identity != requested_id:
        raise ValueError("YouTube returned a different channel or an invalid channel ID")
    uploads = _text(_object(_object(item, "contentDetails"), "relatedPlaylists"), "uploads")
    if not _PLAYLIST_ID.fullmatch(uploads):
        raise ValueError("YouTube returned a channel without an uploads playlist")
    snippet, stats = _object(item, "snippet"), _object(item, "statistics")
    published_at = _time(_text(snippet, "publishedAt"), required=True)
    assert published_at is not None
    hidden = stats.get("hiddenSubscriberCount", False)
    if type(hidden) is not bool:
        raise ValueError("YouTube returned a malformed response")
    return Channel(
        identity,
        _text(snippet, "title"),
        _text(snippet, "description"),
        _text(snippet, "customUrl"),
        published_at,
        uploads,
        None if hidden else _count(stats, "subscriberCount"),
        _count(stats, "videoCount"),
        _count(stats, "viewCount"),
    )


def _decode_playlist_item(raw: Any, playlist_id: str) -> PlaylistItem:
    item = _as_object(raw)
    identity, snippet = _text(item, "id"), _object(item, "snippet")
    resource = _object(snippet, "resourceId")
    video_id = _text(resource, "videoId")
    if not identity or len(identity) > 128 or not _PAGE_TOKEN.fullmatch(identity):
        raise ValueError("YouTube returned a playlist item with an invalid ID")
    if (
        _text(snippet, "playlistId") != playlist_id
        or _text(resource, "kind") != "youtube#video"
        or not _VIDEO_ID.fullmatch(video_id)
        or _integer(snippet, "position") < 0
    ):
        raise ValueError("YouTube returned a playlist item for another playlist or not for a valid video")
    added_at = _time(_text(snippet, "publishedAt"), required=True)
    assert added_at is not None
    return PlaylistItem(
        identity,
        playlist_id,
        video_id,
        _text(snippet, "title"),
        _integer(snippet, "position"),
        added_at,
        _time(_text(_object(item, "contentDetails"), "videoPublishedAt")),
    )


def _decode_playlist_page(body: bytes, input: ListPlaylistItemsInput) -> PlaylistItemPage:
    decoded = _decode(body)
    if not isinstance(decoded.get("pageInfo"), dict):
        raise ValueError("YouTube returned an incomplete playlist page")
    items = _items(decoded, required=True)
    if len(items) > 50:
        raise ValueError("YouTube returned more items than the page size")
    converted = tuple(_decode_playlist_item(item, input.playlist_id) for item in items)
    if input.video_id and any(item.video_id != input.video_id for item in converted):
        raise ValueError("YouTube returned an item for a different video than the filter")
    return PlaylistItemPage(
        converted,
        _page_token(_text(decoded, "nextPageToken")),
        _integer(_object(decoded, "pageInfo"), "totalResults"),
    )


def _playlist_query(input: ListPlaylistItemsInput) -> dict[str, str]:
    if not isinstance(input.playlist_id, str) or not _PLAYLIST_ID.fullmatch(input.playlist_id):
        raise ValueError("playlistId must be a YouTube playlist ID")
    query = {"part": "snippet,contentDetails", "playlistId": input.playlist_id}
    if input.video_id:
        if not isinstance(input.video_id, str) or not _VIDEO_ID.fullmatch(input.video_id):
            raise ValueError("videoId must be an 11-character YouTube video ID")
        query["videoId"] = input.video_id
    query.update(_page_query(input.max_results, input.page_token))
    return query


class SearchVideosOperation:
    """Search one page of public YouTube videos."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return SEARCH_VIDEOS_DEFINITION

    async def invoke(self, call: Call, input: SearchVideosInput) -> QueryAttempt[VideoSearchPage]:
        """Validate and dispatch one search request."""
        try:
            if (
                not isinstance(input, SearchVideosInput)
                or not isinstance(input.query, str)
                or not isinstance(input.channel_id, str)
            ):
                raise ValueError("query or channelId must be set")
            if not input.query.strip() and not input.channel_id:
                raise ValueError("query or channelId must be set")
            if len(input.query) > 500:
                raise ValueError("query must be valid UTF-8 of at most 500 characters")
            query = {"part": "snippet", "type": "video"}
            if input.query.strip():
                query["q"] = input.query
            if input.channel_id:
                if not _CHANNEL_ID.fullmatch(input.channel_id):
                    raise ValueError("channelId must be a YouTube channel ID: UC followed by 22 characters")
                query["channelId"] = input.channel_id
            if input.order:
                if input.order not in {"relevance", "date", "viewCount", "rating", "title"}:
                    raise ValueError("order must be relevance, date, viewCount, rating, or title")
                query["order"] = input.order
            if input.published_after is not None:
                query["publishedAfter"] = (
                    input.published_after.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
                )
            query.update(_page_query(input.max_results, input.page_token))
        except (ValueError, TypeError, AttributeError) as error:
            return _branch("searchVideos", DEFECT, VideoSearchPage(), FailureKind.VALIDATION, str(error))
        body, receipt, outcome = await self.client._exchange(
            call, "searchVideos", "GET", "/search", query, input.channel_id
        )
        if outcome is not None:
            return _attempt_for_outcome(outcome, VideoSearchPage(), has_not_found=False)
        try:
            return QueryAttempt.branch_result(SEARCHED, _decode_search(body, input.max_results), receipt)
        except ValueError as error:
            return _branch(
                "searchVideos", INVALID_RESPONSE, VideoSearchPage(), FailureKind.PROTOCOL, str(error), receipt
            )


class GetVideoOperation:
    """Read one YouTube video's details."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return GET_VIDEO_DEFINITION

    async def invoke(self, call: Call, input: GetVideoInput) -> QueryAttempt[Video]:
        """Validate and dispatch one videos.list request."""
        if (
            not isinstance(input, GetVideoInput)
            or not isinstance(input.video_id, str)
            or not _VIDEO_ID.fullmatch(input.video_id)
        ):
            return _branch(
                "getVideo",
                DEFECT,
                Video(),
                FailureKind.VALIDATION,
                "videoId must be an 11-character YouTube video ID",
            )
        body, receipt, outcome = await self.client._exchange(
            call,
            "getVideo",
            "GET",
            "/videos",
            {"id": input.video_id, "part": "snippet,contentDetails,status,statistics"},
            input.video_id,
        )
        if outcome is not None:
            return _attempt_for_outcome(outcome, Video())
        try:
            video = _decode_video(body, input.video_id)
        except ValueError:
            return _branch(
                "getVideo",
                INVALID_RESPONSE,
                Video(),
                FailureKind.PROTOCOL,
                "YouTube returned a different or invalid video",
                receipt,
            )
        if video is None:
            return _branch(
                "getVideo",
                NOT_FOUND,
                Video(),
                FailureKind.NOT_FOUND,
                "no visible YouTube video has the ID",
                receipt,
            )
        return QueryAttempt.branch_result(FOUND, video, receipt)


class GetChannelOperation:
    """Read one YouTube channel by ID, handle, or owning account."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return GET_CHANNEL_DEFINITION

    async def invoke(self, call: Call, input: GetChannelInput) -> QueryAttempt[Channel]:
        """Validate and dispatch one channels.list request."""
        try:
            if not isinstance(input, GetChannelInput):
                raise ValueError("set exactly one of channelId, handle, and mine")
            query = {"part": "snippet,contentDetails,statistics"}
            selectors = int(bool(input.channel_id)) + int(bool(input.handle)) + int(bool(input.mine))
            if selectors != 1:
                raise ValueError("set exactly one of channelId, handle, and mine")
            object_id = ""
            if input.channel_id:
                if not _CHANNEL_ID.fullmatch(input.channel_id):
                    raise ValueError("channelId must be a YouTube channel ID: UC followed by 22 characters")
                query["id"] = object_id = input.channel_id
            elif input.handle:
                if not _HANDLE.fullmatch(input.handle):
                    raise ValueError(
                        "handle must be a YouTube handle of 3 to 30 letters, digits, periods, "
                        "hyphens, or underscores"
                    )
                query["forHandle"] = object_id = "@" + input.handle.removeprefix("@")
            else:
                query["mine"] = "true"
        except (ValueError, TypeError) as error:
            return _branch("getChannel", DEFECT, Channel(), FailureKind.VALIDATION, str(error))
        body, receipt, outcome = await self.client._exchange(
            call, "getChannel", "GET", "/channels", query, object_id
        )
        if outcome is not None:
            return _attempt_for_outcome(outcome, Channel())
        try:
            channel = _decode_channel(body, input.channel_id)
        except ValueError as error:
            return _branch(
                "getChannel", INVALID_RESPONSE, Channel(), FailureKind.PROTOCOL, str(error), receipt
            )
        if channel is None:
            return _branch(
                "getChannel",
                NOT_FOUND,
                Channel(),
                FailureKind.NOT_FOUND,
                "no YouTube channel matches the request",
                receipt,
            )
        receipt = Receipt(
            receipt.call_id,
            receipt.provider,
            receipt.observed_at,
            receipt.idempotency_key,
            channel.id,
            receipt.provider_request_id,
        )
        return QueryAttempt.branch_result(FOUND, channel, receipt)


class ListPlaylistItemsOperation:
    """List one page of YouTube playlist items."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return LIST_PLAYLIST_ITEMS_DEFINITION

    async def invoke(self, call: Call, input: ListPlaylistItemsInput) -> QueryAttempt[PlaylistItemPage]:
        """Validate and dispatch one playlistItems.list request."""
        try:
            query = _playlist_query(input)
        except (ValueError, TypeError, AttributeError) as error:
            return _branch(
                "listPlaylistItems", DEFECT, PlaylistItemPage(), FailureKind.VALIDATION, str(error)
            )
        body, receipt, outcome = await self.client._exchange(
            call, "listPlaylistItems", "GET", "/playlistItems", query, input.playlist_id
        )
        if outcome is not None:
            return _attempt_for_outcome(outcome, PlaylistItemPage())
        try:
            page = _decode_playlist_page(body, input)
        except ValueError as error:
            return _branch(
                "listPlaylistItems",
                INVALID_RESPONSE,
                PlaylistItemPage(),
                FailureKind.PROTOCOL,
                str(error),
                receipt,
            )
        return QueryAttempt.branch_result(LISTED, page, receipt)


class AddPlaylistItemOperation:
    """Add a video after checking the playlist for it, resending unknown outcomes up to the cap.

    YouTube has no idempotency key for playlistItems.insert and does not promise that a
    listing shows a just-inserted item. A single-dispatch fence counts the inserts that may
    have reached YouTube. After an unknown outcome a later attempt lists the playlist first
    and inserts again only while possible inserts stay below `call.max_sends`; a failed listing
    below the cap retries. HTTP 429 and 503 prove nothing was inserted. At the cap, or after an
    insert YouTube accepted with a 2xx, it only lists the playlist and selects added when the
    video is shown and uncertain otherwise.
    """

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return ADD_PLAYLIST_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, input: AddPlaylistItemInput) -> IdempotencyKey:
        """Use the stable Dex Call ID; YouTube does not accept it."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: AddPlaylistItemInput) -> MutationAttempt[AddedPlaylistItem]:
        """Check first, then insert; an unknown insert outcome is resent below the send cap."""
        try:
            list_input = ListPlaylistItemsInput(input.playlist_id, input.video_id, 1)
            query = _playlist_query(list_input)
            if not input.video_id:
                raise ValueError("videoId must be an 11-character YouTube video ID")
        except (ValueError, TypeError, AttributeError) as error:
            return _branch(
                "addPlaylistItem",
                DEFECT,
                AddedPlaylistItem(),
                FailureKind.VALIDATION,
                str(error),
                mutation=True,
            )
        try:
            fence = Fence(
                call,
                ADD_PLAYLIST_ITEM_DEFINITION.step_defaults.execute_method_timeout,
                max_sends=call.max_sends,
            )
        except ValueError:
            return _branch(
                "addPlaylistItem",
                DEFECT,
                AddedPlaylistItem(),
                FailureKind.LOCAL_DEFECT,
                "the YouTube dispatch fence is unavailable",
                mutation=True,
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(
                    "addPlaylistItem",
                    FailureKind.AVAILABILITY,
                    "the YouTube dispatch checkpoint is unreadable; nothing was inserted in this attempt",
                )
            )
        has_saved_item = decision.marker is not None and bool(decision.marker.provider_id)
        # YouTube returns an item ID only for an insert it accepted, so a saved one is never resent.
        if decision.kind == DecisionKind.READ_BACK_REQUIRED or has_saved_item:
            return await self._confirm_earlier_insert(
                call, list_input, query, decision.kind == DecisionKind.READ_BACK_REQUIRED
            )
        # This attempt's insert is the last one the cap allows when no further send remains.
        can_resend_unknown_outcome = decision.prior_send_upper_bound + 1 < call.max_sends
        # An earlier insert may have taken effect, so no refusal or local failure can prove nothing changed.
        has_possible_earlier_send = decision.prior_send_upper_bound > 0
        read_back_prefix = (
            "an earlier attempt may have added the video, and the playlist could not be read back: "
        )
        # Every attempt lists first, so after any possible earlier insert this listing is the read-back.
        body, receipt, outcome = await self.client._exchange(
            call, "addPlaylistItem", "GET", "/playlistItems", query, input.playlist_id, requires_manage=True
        )
        if outcome is not None:
            if outcome.disposition == "retry" or outcome.is_transient_credential_failure:
                if decision.kind == DecisionKind.SEND_ALLOWED and not has_possible_earlier_send:
                    try:
                        await fence.record_not_sent()
                    except Exception:
                        pass  # A lost notSent marker makes the next attempt count one more possible insert.
                return MutationAttempt.retry(outcome.failure, outcome.retry_after)
            return _fail_before_insert_or_select_uncertain(
                has_possible_earlier_send, outcome, read_back_prefix
            )
        try:
            page = _decode_playlist_page(body, list_input)
        except ValueError as error:
            return _fail_before_insert_or_select_uncertain(
                has_possible_earlier_send,
                _Outcome(
                    "invalidResponse", _failure("addPlaylistItem", FailureKind.PROTOCOL, str(error)), receipt
                ),
                read_back_prefix,
            )
        if page.items:
            return MutationAttempt.branch_result(
                ADDED, AddedPlaylistItem(page.items[0], True), _with_object_id(receipt, page.items[0].id)
            )
        request_body = json.dumps(
            {
                "snippet": {
                    "playlistId": input.playlist_id,
                    "resourceId": {"kind": "youtube#video", "videoId": input.video_id},
                }
            },
            separators=(",", ":"),
        ).encode()
        body, receipt, outcome = await self.client._exchange(
            call,
            "addPlaylistItem",
            "POST",
            "/playlistItems",
            {"part": "snippet,contentDetails"},
            input.playlist_id,
            request_body,
            requires_manage=True,
            write_fence=fence,
        )
        if outcome is not None:
            if outcome.is_transient_credential_failure:
                # A 401 or an unstarted insert changed nothing, and the next attempt lists first.
                if decision.kind == DecisionKind.SEND_ALLOWED and not has_possible_earlier_send:
                    try:
                        await fence.record_not_sent()
                    except Exception:
                        pass  # After a dispatched 401 the Fence refuses notSent; canResend below covers it.
                try:
                    await fence.record_can_resend()
                except Exception:
                    pass  # Before dispatch the Fence refuses canResend; a lost marker only overcounts.
                return MutationAttempt.retry(outcome.failure)
            if outcome.disposition == "retry":
                # The insert was not started, so the fence counts no send for this attempt.
                return MutationAttempt.retry(outcome.failure, outcome.retry_after)
            if outcome.disposition == "retryUnprocessed":
                try:
                    await fence.record_can_resend()
                except Exception:
                    pass  # A lost canResend marker makes the next attempt count this insert.
                return MutationAttempt.retry(outcome.failure, outcome.retry_after)
            if outcome.disposition == "writeUnconfirmed":
                return _resend_or_select_uncertain(
                    can_resend_unknown_outcome, outcome.failure, outcome.retry_after, outcome.receipt
                )
            if outcome.disposition == "acceptedUnreadable":
                return await self._confirm_accepted_insert(
                    call, fence, list_input, query, outcome.failure, _inserted_item_id(body)
                )
            if not has_possible_earlier_send:
                try:
                    await fence.record_can_resend()
                except Exception:
                    pass  # The refusal ends the Step, so a lost checkpoint cannot cause another insert.
            return _reject_or_select_uncertain(
                has_possible_earlier_send,
                outcome,
                "an earlier attempt may have added the video, and YouTube refused the resend: ",
            )
        try:
            decoded_item = _decode(body)
        except ValueError:
            return await self._confirm_accepted_insert(
                call,
                fence,
                list_input,
                query,
                _failure(
                    "addPlaylistItem", FailureKind.PROTOCOL, "YouTube returned a malformed insert response"
                ),
                _inserted_item_id(body),
            )
        try:
            item = _decode_playlist_item(decoded_item, input.playlist_id)
            if item.video_id != input.video_id:
                raise ValueError("YouTube returned an item for a different video")
        except ValueError:
            return await self._confirm_accepted_insert(
                call,
                fence,
                list_input,
                query,
                _failure(
                    "addPlaylistItem",
                    FailureKind.PROTOCOL,
                    "YouTube returned an invalid or different inserted item",
                ),
                _inserted_item_id(body),
            )
        try:
            await fence.record_provider_id(item.id)
        except Exception:
            pass  # A lost provider ID marker still counts this insert, so the cap still holds.
        return MutationAttempt.branch_result(
            ADDED, AddedPlaylistItem(item), _with_object_id(receipt, item.id)
        )

    async def _confirm_accepted_insert(
        self,
        call: Call,
        fence: Fence,
        list_input: ListPlaylistItemsInput,
        query: dict[str, str],
        acceptance: Failure,
        accepted_item_id: str,
    ) -> MutationAttempt[AddedPlaylistItem]:
        """List the playlist after YouTube accepted this insert with an unusable body; never resend it.

        A saved item ID, or the saved acceptance itself, makes later attempts list again up to the
        send cap; uncertain is selected here only when neither could be saved. The acceptance is saved
        before the listing, so an attempt that ends during it never inserts again.
        """
        try:
            await fence.record_provider_id(accepted_item_id or ACCEPTED_INSERT_WITHOUT_ITEM_ID)
            is_acceptance_saved = True
        except Exception:
            is_acceptance_saved = False
        body, receipt, outcome = await self.client._exchange(
            call,
            "addPlaylistItem",
            "GET",
            "/playlistItems",
            query,
            list_input.playlist_id,
            requires_manage=True,
        )
        if outcome is None:
            try:
                page = _decode_playlist_page(body, list_input)
            except ValueError:
                page = None
            if page is not None and page.items:
                try:
                    await fence.record_provider_id(page.items[0].id)
                except Exception:
                    pass  # The listed item is authoritative even if this extra checkpoint is lost.
                return MutationAttempt.branch_result(
                    ADDED, AddedPlaylistItem(page.items[0]), _with_object_id(receipt, page.items[0].id)
                )
        if is_acceptance_saved:
            return MutationAttempt.retry(
                _failure(
                    acceptance.operation,
                    acceptance.kind,
                    acceptance.message
                    + "; YouTube accepted the insert, so it is not sent again, and the playlist listing "
                    "does not show it yet; the next attempt lists again",
                )
            )
        # Without a saved acceptance a later attempt could insert again, so select uncertain.
        return MutationAttempt.uncertain(
            AddedPlaylistItem(),
            _failure(
                acceptance.operation,
                acceptance.kind,
                acceptance.message
                + "; YouTube accepted the insert, so it is not sent again, the playlist listing "
                "does not show it, and its acceptance checkpoint failed; check the playlist",
            ),
            receipt,
        )

    async def _confirm_earlier_insert(
        self, call: Call, list_input: ListPlaylistItemsInput, query: dict[str, str], is_at_send_cap: bool
    ) -> MutationAttempt[AddedPlaylistItem]:
        """List the playlist after an attempt that may have inserted, and never insert.

        Only a shown item confirms. Otherwise it retries below the cap, where a saved item ID
        brings the next attempt back here, and selects uncertain at the cap.
        """
        body, receipt, outcome = await self.client._exchange(
            call,
            "addPlaylistItem",
            "GET",
            "/playlistItems",
            query,
            list_input.playlist_id,
            requires_manage=True,
        )
        read_back_prefix = (
            "an earlier attempt may have added the video, and the playlist could not be read back: "
        )
        if outcome is not None:
            if outcome.disposition == "retry":
                return MutationAttempt.retry(outcome.failure, outcome.retry_after)
            return _retry_read_back_or_select_uncertain(
                is_at_send_cap,
                _failure("addPlaylistItem", outcome.failure.kind, read_back_prefix + outcome.failure.message),
                outcome.receipt,
            )
        try:
            page = _decode_playlist_page(body, list_input)
        except ValueError as error:
            return _retry_read_back_or_select_uncertain(
                is_at_send_cap,
                _failure("addPlaylistItem", FailureKind.PROTOCOL, read_back_prefix + str(error)),
                receipt,
            )
        if page.items:
            return MutationAttempt.branch_result(
                ADDED, AddedPlaylistItem(page.items[0], True), _with_object_id(receipt, page.items[0].id)
            )
        return _retry_read_back_or_select_uncertain(
            is_at_send_cap,
            _failure(
                "addPlaylistItem",
                FailureKind.TRANSPORT,
                "an earlier attempt may have added the video, and the playlist listing does not show it "
                "yet; check the playlist before adding the video again",
            ),
            receipt,
        )


def _retry_read_back_or_select_uncertain(
    is_at_send_cap: bool, failure: Failure, receipt: Receipt
) -> MutationAttempt[AddedPlaylistItem]:
    """Retry an unconfirmed read-back below the cap; select uncertain at the cap."""
    if is_at_send_cap:
        return MutationAttempt.uncertain(AddedPlaylistItem(), failure, receipt)
    return MutationAttempt.retry(failure)


def _resend_or_select_uncertain(
    can_resend_unknown_outcome: bool, failure: Failure, retry_after: float, receipt: Receipt
) -> MutationAttempt[AddedPlaylistItem]:
    """Retry a possibly applied insert while the send cap allows another insert."""
    if can_resend_unknown_outcome:
        # The claim stays the last marker, so the next attempt reads back and counts this insert.
        return MutationAttempt.retry(failure, retry_after)
    capped = _failure(
        failure.operation,
        failure.kind,
        failure.message + "; the send cap is reached, so check the playlist before adding the video again",
    )
    return MutationAttempt.uncertain(AddedPlaylistItem(), capped, receipt)


def _reject_or_select_uncertain(
    has_possible_earlier_send: bool, outcome: _Outcome, uncertain_prefix: str
) -> MutationAttempt[AddedPlaylistItem]:
    """Select the outcome's branch only when no earlier insert of this call may have taken effect."""
    if has_possible_earlier_send:
        return MutationAttempt.uncertain(
            AddedPlaylistItem(),
            _failure("addPlaylistItem", outcome.failure.kind, uncertain_prefix + outcome.failure.message),
            outcome.receipt,
        )
    return _attempt_for_outcome(outcome, AddedPlaylistItem(), mutation=True)


def _fail_before_insert_or_select_uncertain(
    has_possible_earlier_send: bool, outcome: _Outcome, uncertain_prefix: str
) -> MutationAttempt[AddedPlaylistItem]:
    """Handle a failure before this attempt's insert.

    After a possible earlier insert it retries so the next attempt lists again; only a revoked
    or refused credential selects uncertain.
    """
    if not has_possible_earlier_send:
        return _attempt_for_outcome(outcome, AddedPlaylistItem(), mutation=True)
    if outcome.disposition == "rejected" and outcome.failure.kind == FailureKind.AUTHENTICATION:
        return _reject_or_select_uncertain(True, outcome, uncertain_prefix)
    return MutationAttempt.retry(
        _failure("addPlaylistItem", outcome.failure.kind, uncertain_prefix + outcome.failure.message),
        outcome.retry_after,
    )


def _with_object_id(receipt: Receipt, object_id: str) -> Receipt:
    return Receipt(
        receipt.call_id,
        receipt.provider,
        receipt.observed_at,
        receipt.idempotency_key,
        object_id,
        receipt.provider_request_id,
    )


_ManagementInput = TypeVar("_ManagementInput")
_REGION_CODE = re.compile(r"[A-Z]{2}\Z")
_CATEGORY_ID = re.compile(r"[0-9]{1,12}\Z")
_PRIVACY_STATUSES = {"private", "unlisted", "public"}
_PLAYLIST_PARTS = "snippet,status"
_VIDEO_PARTS = "snippet,contentDetails,status,statistics"


class _ManagementQuery(Generic[_ManagementInput, _Output]):
    operation: str
    contract: QueryDefinition

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self.contract

    def _defect(self, empty: _Output, message: str) -> QueryAttempt[_Output]:
        return _branch(self.operation, "defect", empty, FailureKind.VALIDATION, message)

    async def _read(
        self,
        call: Call,
        path: str,
        query: dict[str, str],
        empty: _Output,
        branch: str,
        decode: Callable[[bytes], _Output | None],
        object_id: str = "",
    ) -> QueryAttempt[_Output]:
        body, receipt, outcome = await self.client._exchange(
            call, self.operation, "GET", path, query, object_id
        )
        if outcome is not None:
            return _attempt_for_outcome(outcome, empty)
        try:
            result = decode(body)
        except ValueError:
            return _branch(
                self.operation,
                "invalidResponse",
                empty,
                FailureKind.PROTOCOL,
                "YouTube returned an invalid resource response",
                receipt,
            )
        if result is None:
            return _branch(
                self.operation, "notFound", empty, FailureKind.NOT_FOUND, "resource is not visible", receipt
            )
        return QueryAttempt.branch_result(branch, result, receipt)


class _ManagementMutation(Generic[_ManagementInput, _Output]):
    operation: str
    contract: MutationDefinition

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _ManagementInput) -> IdempotencyKey:
        """Use the stable call ID across attempts."""
        return IdempotencyKey(call_id)

    def _defect(self, empty: _Output, message: str) -> MutationAttempt[_Output]:
        return _branch(self.operation, "defect", empty, FailureKind.VALIDATION, message, mutation=True)

    def _safe_outcome(self, empty: _Output, outcome: _Outcome) -> MutationAttempt[_Output]:
        if outcome.disposition == "invalidResponse" or outcome.is_unknown_write_outcome:
            return MutationAttempt.retry(outcome.failure, outcome.retry_after)
        return _attempt_for_outcome(outcome, empty, mutation=True)

    def _protocol_retry(self) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(
            _failure(self.operation, FailureKind.PROTOCOL, "YouTube returned invalid or different fields")
        )

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        query: dict[str, str],
        object_id: str,
        empty: _Output,
        branch: str,
        decode: Callable[[bytes], _Output],
        *,
        request: object = None,
        expected_status: int | None = None,
    ) -> MutationAttempt[_Output]:
        body, receipt, outcome = await self.client._exchange(
            call,
            self.operation,
            method,
            path,
            query,
            object_id,
            _encode_request(request) if request is not None else None,
            requires_manage=True,
            expected_status=expected_status,
        )
        if outcome is not None:
            return self._safe_outcome(empty, outcome)
        try:
            result = decode(body)
        except ValueError:
            return self._protocol_retry()
        return MutationAttempt.branch_result(branch, result, receipt)


class ListChannelsOperation(
    _ManagementQuery[management_models.ListChannelsInput, management_models.ChannelsPage]
):
    """List one page of the connected account's channels."""

    operation = "listChannels"
    contract = management_contracts.LIST_CHANNELS_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.ListChannelsInput
    ) -> QueryAttempt[management_models.ChannelsPage]:
        """Read channel identities and display fields."""
        empty = management_models.ChannelsPage()
        try:
            query = _page_query(input.max_results, input.page_token)
        except ValueError:
            return self._defect(empty, "channel page is invalid")
        return await self._read(
            call,
            "/channels",
            {"part": "snippet", "mine": "true", **query},
            empty,
            "listed",
            _channels_page,
        )


class UpdateChannelOperation(
    _ManagementMutation[management_models.UpdateChannelInput, management_models.UpdatedChannelDescription]
):
    """Replace an owned channel's description and preserve its other branding fields."""

    operation = "updateChannel"
    contract = management_contracts.UPDATE_CHANNEL_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.UpdateChannelInput
    ) -> MutationAttempt[management_models.UpdatedChannelDescription]:
        """Read current branding, change the description, and verify the response."""
        empty = management_models.UpdatedChannelDescription()
        if not _CHANNEL_ID.fullmatch(input.channel_id):
            return self._defect(empty, "channel ID is invalid")
        query = {"part": "brandingSettings"}
        body, receipt, outcome = await self.client._exchange(
            call,
            self.operation,
            "GET",
            "/channels",
            {**query, "id": input.channel_id},
            input.channel_id,
            requires_manage=True,
        )
        if outcome is not None:
            return self._safe_outcome(empty, outcome)
        try:
            item = _single_item(body)
            if item is None:
                return _branch(
                    self.operation,
                    "notFound",
                    empty,
                    FailureKind.NOT_FOUND,
                    "channel is not visible",
                    receipt,
                    mutation=True,
                )
            if _text(item, "id") != input.channel_id:
                raise ValueError("unexpected channel ID")
            branding = _as_object(item.get("brandingSettings"))
            channel = _as_object(branding.get("channel"))
        except ValueError:
            return self._protocol_retry()
        request = {
            "id": input.channel_id,
            "brandingSettings": {
                **branding,
                "channel": {**channel, "description": input.description},
            },
        }

        def decode(body: bytes) -> management_models.UpdatedChannelDescription:
            value = _decode(body)
            description = _text(_object(_object(value, "brandingSettings"), "channel"), "description")
            if _text(value, "id") != input.channel_id or description != input.description:
                raise ValueError("unexpected channel branding")
            return management_models.UpdatedChannelDescription(input.channel_id, input.description)

        return await self._write(
            call, "PUT", "/channels", query, input.channel_id, empty, "updated", decode, request=request
        )


class ListVideosOperation(_ManagementQuery[management_models.ListVideosInput, management_models.VideosPage]):
    """List popular videos for one region."""

    operation = "listVideos"
    contract = management_contracts.LIST_VIDEOS_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.ListVideosInput
    ) -> QueryAttempt[management_models.VideosPage]:
        """Read one bounded page of popular videos."""
        empty = management_models.VideosPage()
        try:
            query = _page_query(input.max_results, input.page_token)
            if not _REGION_CODE.fullmatch(input.region_code):
                raise ValueError("region code is invalid")
        except ValueError:
            return self._defect(empty, "regionCode or page is invalid")
        return await self._read(
            call,
            "/videos",
            {"part": _VIDEO_PARTS, "chart": "mostPopular", "regionCode": input.region_code, **query},
            empty,
            "listed",
            _videos_page,
        )


class ListVideoCategoriesOperation(
    _ManagementQuery[management_models.ListVideoCategoriesInput, management_models.VideoCategoriesPage]
):
    """List video category IDs accepted in one region."""

    operation = "listVideoCategories"
    contract = management_contracts.LIST_VIDEO_CATEGORIES_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.ListVideoCategoriesInput
    ) -> QueryAttempt[management_models.VideoCategoriesPage]:
        """Read category titles and assignability."""
        empty = management_models.VideoCategoriesPage()
        if not _REGION_CODE.fullmatch(input.region_code):
            return self._defect(empty, "regionCode must be a two-letter uppercase country code")
        return await self._read(
            call,
            "/videoCategories",
            {"part": "snippet", "regionCode": input.region_code},
            empty,
            "listed",
            _categories,
        )


class RateVideoOperation(_ManagementMutation[management_models.RateVideoInput, management_models.RatedVideo]):
    """Replace the connected account's rating on one video."""

    operation = "rateVideo"
    contract = management_contracts.RATE_VIDEO_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.RateVideoInput
    ) -> MutationAttempt[management_models.RatedVideo]:
        """Set the requested rating and require an empty acknowledgement."""
        empty = management_models.RatedVideo()
        if not _VIDEO_ID.fullmatch(input.video_id) or input.rating not in {"like", "dislike", "none"}:
            return self._defect(empty, "videoId or rating is invalid")
        return await self._write(
            call,
            "POST",
            "/videos/rate",
            {"id": input.video_id, "rating": input.rating},
            input.video_id,
            empty,
            "rated",
            lambda _: management_models.RatedVideo(input.video_id, input.rating),
            expected_status=204,
        )


class DeleteVideoOperation(_ManagementMutation[GetVideoInput, management_models.DeletedVideo]):
    """Delete a video owned by the connected channel."""

    operation = "deleteVideo"
    contract = management_contracts.DELETE_VIDEO_DEFINITION

    async def invoke(
        self, call: Call, input: GetVideoInput
    ) -> MutationAttempt[management_models.DeletedVideo]:
        """Delete the requested video and require an empty acknowledgement."""
        empty = management_models.DeletedVideo()
        if not _VIDEO_ID.fullmatch(input.video_id):
            return self._defect(empty, "videoId is invalid")
        return await self._write(
            call,
            "DELETE",
            "/videos",
            {"id": input.video_id},
            input.video_id,
            empty,
            "deleted",
            lambda _: management_models.DeletedVideo(input.video_id),
            expected_status=204,
        )


class UpdateVideoOperation(
    _ManagementMutation[management_models.UpdateVideoInput, management_models.UpdatedVideo]
):
    """Replace a video's snippet and privacy status."""

    operation = "updateVideo"
    contract = management_contracts.UPDATE_VIDEO_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.UpdateVideoInput
    ) -> MutationAttempt[management_models.UpdatedVideo]:
        """Submit complete editable values and verify the returned video."""
        empty = management_models.UpdatedVideo()
        if (
            not _VIDEO_ID.fullmatch(input.video_id)
            or not input.title.strip()
            or not _CATEGORY_ID.fullmatch(input.category_id)
            or input.privacy_status not in _PRIVACY_STATUSES
        ):
            return self._defect(empty, "video ID, title, category, or privacy is invalid")
        expected = management_models.UpdatedVideo(
            input.video_id, input.title, input.description, input.category_id, input.privacy_status
        )
        request = _playlist_request(input.title, input.description, input.privacy_status)
        request["snippet"]["categoryId"] = input.category_id

        def decode(body: bytes) -> management_models.UpdatedVideo:
            item = _decode(body)
            snippet, status = _object(item, "snippet"), _object(item, "status")
            updated = management_models.UpdatedVideo(
                _text(item, "id"),
                _text(snippet, "title"),
                _text(snippet, "description"),
                _text(snippet, "categoryId"),
                _text(status, "privacyStatus"),
            )
            if updated != expected:
                raise ValueError("video values differ")
            return updated

        return await self._write(
            call,
            "PUT",
            "/videos",
            {"part": _PLAYLIST_PARTS},
            input.video_id,
            empty,
            "updated",
            decode,
            request={"id": input.video_id, **request},
        )


class CreatePlaylistOperation(
    _ManagementMutation[management_models.CreatePlaylistInput, management_models.Playlist]
):
    """Create a playlist with bounded dispatch and marker-based read-back."""

    operation = "createPlaylist"
    contract = management_contracts.CREATE_PLAYLIST_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.CreatePlaylistInput
    ) -> MutationAttempt[management_models.Playlist]:
        """Create a playlist or reconcile a potentially accepted earlier request."""
        empty = management_models.Playlist()
        if not input.title.strip() or input.privacy_status not in _PRIVACY_STATUSES:
            return self._defect(empty, "playlist title or privacy status is invalid")
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return _branch(
                self.operation,
                "defect",
                empty,
                FailureKind.LOCAL_DEFECT,
                "playlist dispatch fence could not be constructed",
                mutation=True,
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(self.operation, FailureKind.TRANSPORT, "playlist dispatch checkpoint is unavailable")
            )
        marker = sha256(str(call.id).encode()).hexdigest()[:32]
        description = f"{input.description}\n[dex-request:{marker}]"
        if decision.kind in {DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED}:
            found, receipt, outcome = await self._read_back(call, input, description)
            if outcome is not None:
                if (
                    outcome.disposition == "retry"
                    or decision.kind == DecisionKind.READ_BACK_THEN_RESEND_ALLOWED
                ):
                    return MutationAttempt.retry(outcome.failure, outcome.retry_after)
                return MutationAttempt.uncertain(empty, outcome.failure, receipt)
            if found is not None:
                return MutationAttempt.branch_result("created", found, receipt)
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return MutationAttempt.uncertain(
                    empty,
                    _failure(
                        self.operation,
                        FailureKind.TRANSPORT,
                        "the send cap was reached and the playlist was not found",
                    ),
                    receipt,
                )
        body, receipt, outcome = await self.client._exchange(
            call,
            self.operation,
            "POST",
            "/playlists",
            {"part": _PLAYLIST_PARTS},
            "",
            _encode_request(_playlist_request(input.title, description, input.privacy_status)),
            requires_manage=True,
            write_fence=fence,
        )
        if outcome is not None:
            return await self._dispatch_failure(call, fence, decision.prior_send_upper_bound, outcome)
        try:
            playlist = _convert_playlist(_decode(body))
            if not _matches_playlist(playlist, input, description):
                raise ValueError("playlist values differ")
        except ValueError:
            return self._protocol_retry()
        try:
            await fence.record_provider_id(playlist.id)
        except (CheckpointError, DispatchNotAllowedError):
            pass  # The successful response already confirms acceptance.
        return MutationAttempt.branch_result(
            "created", replace(playlist, description=input.description), _with_object_id(receipt, playlist.id)
        )

    async def _read_back(
        self,
        call: Call,
        input: management_models.CreatePlaylistInput,
        description: str,
    ) -> tuple[management_models.Playlist | None, Receipt, _Outcome | None]:
        body, receipt, outcome = await self.client._exchange(
            call,
            self.operation,
            "GET",
            "/playlists",
            {"part": _PLAYLIST_PARTS, "mine": "true", "maxResults": "50"},
            "",
            requires_manage=True,
        )
        if outcome is not None:
            return None, receipt, outcome
        try:
            page = _decode(body)
            playlists = [_convert_playlist(item) for item in _items(page, required=False)]
            matches = [playlist for playlist in playlists if _matches_playlist(playlist, input, description)]
            if _page_token(_text(page, "nextPageToken")) or len(matches) > 1:
                raise ValueError("incomplete or ambiguous read-back")
        except ValueError:
            failure = _failure(
                self.operation, FailureKind.PROTOCOL, "the playlist read-back is invalid or incomplete"
            )
            return None, receipt, _Outcome("invalidResponse", failure, receipt)
        if not matches:
            return None, receipt, None
        return (
            replace(matches[0], description=input.description),
            _with_object_id(receipt, matches[0].id),
            None,
        )

    async def _dispatch_failure(
        self,
        call: Call,
        fence: Fence,
        prior_sends: int,
        outcome: _Outcome,
    ) -> MutationAttempt[management_models.Playlist]:
        empty = management_models.Playlist()
        if outcome.status == 0 and outcome.disposition in {"defect", "rejected"}:
            if prior_sends:
                return MutationAttempt.retry(outcome.failure)
            return _attempt_for_outcome(outcome, empty, mutation=True, has_not_found=False)
        if outcome.disposition in {"writeUnconfirmed", "acceptedUnreadable"}:
            return MutationAttempt.retry(outcome.failure)
        if outcome.disposition == "retry":
            return MutationAttempt.retry(outcome.failure, outcome.retry_after)
        if outcome.disposition != "retryUnprocessed" and prior_sends:
            if prior_sends + 1 < call.max_sends:
                return MutationAttempt.retry(outcome.failure, outcome.retry_after)
            return MutationAttempt.uncertain(empty, outcome.failure, outcome.receipt)
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return MutationAttempt.retry(
                _failure(self.operation, FailureKind.AVAILABILITY, "playlist checkpoint is unavailable")
            )
        if outcome.disposition == "retryUnprocessed":
            return MutationAttempt.retry(outcome.failure, outcome.retry_after)
        return _attempt_for_outcome(outcome, empty, mutation=True, has_not_found=False)


class GetPlaylistItemOperation(_ManagementQuery[management_models.PlaylistItemIDInput, PlaylistItem]):
    """Read one playlist item by its stable ID."""

    operation = "getPlaylistItem"
    contract = management_contracts.GET_PLAYLIST_ITEM_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.PlaylistItemIDInput
    ) -> QueryAttempt[PlaylistItem]:
        """Read and verify the requested playlist item."""
        empty = PlaylistItem()
        if not _PLAYLIST_ID.fullmatch(input.playlist_item_id):
            return self._defect(empty, "playlistItemId is invalid")

        def decode(body: bytes) -> PlaylistItem | None:
            item = _single_item(body, required=True)
            if item is None:
                return None
            value = _decode_playlist_item(item, _text(_object(item, "snippet"), "playlistId"))
            if value.id != input.playlist_item_id:
                raise ValueError("unexpected playlist item ID")
            return value

        return await self._read(
            call,
            "/playlistItems",
            {"part": "snippet,contentDetails", "id": input.playlist_item_id},
            empty,
            "found",
            decode,
            input.playlist_item_id,
        )


class DeletePlaylistItemOperation(
    _ManagementMutation[management_models.PlaylistItemIDInput, management_models.DeletedPlaylistItem]
):
    """Remove one item from a playlist."""

    operation = "deletePlaylistItem"
    contract = management_contracts.DELETE_PLAYLIST_ITEM_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.PlaylistItemIDInput
    ) -> MutationAttempt[management_models.DeletedPlaylistItem]:
        """Delete the item and require an empty acknowledgement."""
        empty = management_models.DeletedPlaylistItem()
        if not _PLAYLIST_ID.fullmatch(input.playlist_item_id):
            return self._defect(empty, "playlistItemId is invalid")
        return await self._write(
            call,
            "DELETE",
            "/playlistItems",
            {"id": input.playlist_item_id},
            input.playlist_item_id,
            empty,
            "deleted",
            lambda _: management_models.DeletedPlaylistItem(input.playlist_item_id),
            expected_status=204,
        )


class GetPlaylistOperation(_ManagementQuery[management_models.GetPlaylistInput, management_models.Playlist]):
    """Read one playlist's title, description, and privacy setting."""

    operation = "getPlaylist"
    contract = management_contracts.GET_PLAYLIST_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.GetPlaylistInput
    ) -> QueryAttempt[management_models.Playlist]:
        """Read and verify the requested playlist."""
        empty = management_models.Playlist()
        if not _PLAYLIST_ID.fullmatch(input.playlist_id):
            return self._defect(empty, "playlistId is invalid")

        def decode(body: bytes) -> management_models.Playlist | None:
            item = _single_item(body)
            if item is None:
                return None
            playlist = _convert_playlist(item)
            if playlist.id != input.playlist_id:
                raise ValueError("unexpected playlist ID")
            return playlist

        return await self._read(
            call,
            "/playlists",
            {"part": _PLAYLIST_PARTS, "id": input.playlist_id},
            empty,
            "found",
            decode,
            input.playlist_id,
        )


class ListPlaylistsOperation(
    _ManagementQuery[management_models.ListPlaylistsInput, management_models.PlaylistsPage]
):
    """List playlists owned by the connected account or by one channel."""

    operation = "listPlaylists"
    contract = management_contracts.LIST_PLAYLISTS_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.ListPlaylistsInput
    ) -> QueryAttempt[management_models.PlaylistsPage]:
        """Read a bounded page of playlists for one owner."""
        empty = management_models.PlaylistsPage()
        try:
            query = _page_query(input.max_results, input.page_token)
            if (
                input.mine == bool(input.channel_id)
                or input.channel_id
                and not _CHANNEL_ID.fullmatch(input.channel_id)
            ):
                raise ValueError("invalid owner")
        except ValueError:
            return self._defect(empty, "select mine or one valid channelId and a valid page")
        query.update({"mine": "true"} if input.mine else {"channelId": input.channel_id})
        return await self._read(
            call,
            "/playlists",
            {"part": _PLAYLIST_PARTS, **query},
            empty,
            "listed",
            _playlists_page,
            input.channel_id,
        )


class UpdatePlaylistOperation(
    _ManagementMutation[management_models.UpdatePlaylistInput, management_models.Playlist]
):
    """Replace the supplied playlist metadata and privacy setting."""

    operation = "updatePlaylist"
    contract = management_contracts.UPDATE_PLAYLIST_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.UpdatePlaylistInput
    ) -> MutationAttempt[management_models.Playlist]:
        """Submit the replacement and verify the returned playlist."""
        empty = management_models.Playlist()
        if (
            not _PLAYLIST_ID.fullmatch(input.playlist_id)
            or not input.title.strip()
            or input.privacy_status not in _PRIVACY_STATUSES
        ):
            return self._defect(empty, "playlist ID, title, or privacy status is invalid")
        request: dict[str, object] = {
            "id": input.playlist_id,
            **_playlist_request(input.title, input.description, input.privacy_status),
        }
        expected = management_models.Playlist(
            input.playlist_id, input.title, input.description, input.privacy_status
        )

        def decode(body: bytes) -> management_models.Playlist:
            playlist = _convert_playlist(_decode(body))
            if playlist != expected:
                raise ValueError("playlist values differ")
            return playlist

        return await self._write(
            call,
            "PUT",
            "/playlists",
            {"part": _PLAYLIST_PARTS},
            input.playlist_id,
            empty,
            "updated",
            decode,
            request=request,
        )


class DeletePlaylistOperation(
    _ManagementMutation[management_models.GetPlaylistInput, management_models.DeletedPlaylist]
):
    """Delete a playlist owned by the connected account."""

    operation = "deletePlaylist"
    contract = management_contracts.DELETE_PLAYLIST_DEFINITION

    async def invoke(
        self, call: Call, input: management_models.GetPlaylistInput
    ) -> MutationAttempt[management_models.DeletedPlaylist]:
        """Delete the requested playlist and require an empty acknowledgement."""
        empty = management_models.DeletedPlaylist()
        if not _PLAYLIST_ID.fullmatch(input.playlist_id):
            return self._defect(empty, "playlistId is invalid")
        return await self._write(
            call,
            "DELETE",
            "/playlists",
            {"id": input.playlist_id},
            input.playlist_id,
            empty,
            "deleted",
            lambda _: management_models.DeletedPlaylist(input.playlist_id),
            expected_status=204,
        )


def _definite_youtube_refusal(status: int, body: bytes) -> bool:
    try:
        envelope = _decode(body)
        error = _object(envelope, "error")
        errors = error.get("errors")
        if (
            len(envelope) != 1
            or _integer(error, "code") != status
            or not isinstance(errors, list)
            or not errors
        ):
            return False
        reason = _text(_as_object(errors[0]), "reason")
    except ValueError:
        return False
    return bool(reason) and (
        status in _DEFINITE_REFUSAL_STATUSES or reason in {"quotaExceeded", "dailyLimitExceeded"}
    )


def _encode_request(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def _playlist_request(title: str, description: str, privacy: str) -> dict[str, dict[str, str]]:
    return {"snippet": {"title": title, "description": description}, "status": {"privacyStatus": privacy}}


def _matches_playlist(
    playlist: management_models.Playlist, input: management_models.CreatePlaylistInput, description: str
) -> bool:
    return (
        playlist.title == input.title
        and playlist.description == description
        and playlist.privacy_status == input.privacy_status
    )


def _single_item(body: bytes, *, required: bool = False) -> dict[str, Any] | None:
    items = _items(_decode(body), required=required)
    if len(items) > 1:
        raise ValueError("unexpected number of resources")
    return _as_object(items[0]) if items else None


def _management_page(body: bytes, maximum: int = 50) -> tuple[list[Any], str]:
    page = _decode(body)
    items = _items(page, required=False)
    if len(items) > maximum:
        raise ValueError("YouTube returned too many items")
    return items, _page_token(_text(page, "nextPageToken"))


def _channels_page(body: bytes) -> management_models.ChannelsPage:
    items, token = _management_page(body)
    channels = []
    for raw in items:
        item = _as_object(raw)
        snippet = _object(item, "snippet")
        identity, title = _text(item, "id"), _text(snippet, "title")
        if not _CHANNEL_ID.fullmatch(identity) or not title:
            raise ValueError("invalid channel")
        channels.append(management_models.ChannelIdentity(identity, title, _text(snippet, "description")))
    return management_models.ChannelsPage(tuple(channels), token)


def _videos_page(body: bytes) -> management_models.VideosPage:
    items, token = _management_page(body)
    return management_models.VideosPage(
        tuple(_convert_video(item, _text(_as_object(item), "id")) for item in items), token
    )


def _categories(body: bytes) -> management_models.VideoCategoriesPage:
    items = _items(_decode(body), required=False)
    if len(items) > 100:
        raise ValueError("YouTube returned too many categories")
    categories = []
    for raw in items:
        item = _as_object(raw)
        snippet = _object(item, "snippet")
        identity, title = _text(item, "id"), _text(snippet, "title")
        assignable = snippet.get("assignable")
        if (
            not _CATEGORY_ID.fullmatch(identity)
            or not title
            or assignable is not None
            and not isinstance(assignable, bool)
        ):
            raise ValueError("invalid category")
        categories.append(management_models.VideoCategory(identity, title, bool(assignable)))
    return management_models.VideoCategoriesPage(tuple(categories))


def _convert_playlist(raw: Any) -> management_models.Playlist:
    item = _as_object(raw)
    snippet, status = _object(item, "snippet"), _object(item, "status")
    identity, title, privacy = _text(item, "id"), _text(snippet, "title"), _text(status, "privacyStatus")
    if not _PLAYLIST_ID.fullmatch(identity) or not title or privacy not in _PRIVACY_STATUSES:
        raise ValueError("invalid playlist")
    return management_models.Playlist(identity, title, _text(snippet, "description"), privacy)


def _playlists_page(body: bytes) -> management_models.PlaylistsPage:
    items, token = _management_page(body)
    return management_models.PlaylistsPage(tuple(_convert_playlist(item) for item in items), token)
