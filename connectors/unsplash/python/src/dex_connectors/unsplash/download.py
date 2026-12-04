# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Download tracking with a capped Dex dispatch fence."""

import json
from datetime import UTC, datetime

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
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import TRACK_PHOTO_DOWNLOAD_DEFINITION
from .client import CONNECTOR_ID, Client, _is_https, _object, _rejection_kind, _string
from .models import TrackedPhotoDownload, TrackPhotoDownloadInput
from .resources import _path_id

_OPERATION = "trackPhotoDownload"
_REFUSALS = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


class TrackPhotoDownloadOperation:
    """Record a download-like action and return the provider's HTTPS image URL."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Unsplash client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest operation contract and its default send cap."""
        return TRACK_PHOTO_DOWNLOAD_DEFINITION

    def idempotency_key(self, call_id: CallID, input: TrackPhotoDownloadInput) -> IdempotencyKey:
        """Return the Dex call identity for the receipt. Unsplash does not deduplicate it."""
        return IdempotencyKey(call_id)

    async def invoke(
        self, call: Call, input: TrackPhotoDownloadInput
    ) -> MutationAttempt[TrackedPhotoDownload]:
        """Track the download once per Execute attempt, subject to the Step's send cap."""
        try:
            path = "/photos/" + _path_id(input.id) + "/download"
        except ValueError:
            return _branch("defect", FailureKind.VALIDATION, "photo ID is invalid")
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _branch("defect", FailureKind.LOCAL_DEFECT, "download tracking fence could not start")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(FailureKind.AVAILABILITY, "download tracking checkpoint unavailable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(FailureKind.TRANSPORT, "download tracking outcome cannot be confirmed")
        prior_sends = decision.prior_send_upper_bound
        access_key = await self._client._access_key(call)
        if not access_key:
            if prior_sends:
                return _retry(
                    FailureKind.AUTHENTICATION, "earlier download tracking outcome cannot be confirmed"
                )
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return _retry(FailureKind.TRANSPORT, "download tracking checkpoint is unavailable")
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Unsplash credentials are unavailable or invalid"
            )

        async def send(deadline: datetime) -> tuple[int, float, bytes | None]:
            request = self._client.http_client.build_request(
                "GET",
                self._client.base_url + path,
                headers={"Authorization": "Client-ID " + access_key, "Accept": "application/json"},
            )
            remaining = max(0, (deadline - datetime.now(UTC)).total_seconds())
            configured = request.extensions.get("timeout", {})
            request.extensions["timeout"] = {
                phase: min(configured.get(phase) or remaining, remaining)
                for phase in ("connect", "read", "write", "pool")
            }
            response, _ = await send_traced(self._client.http_client, request)
            try:
                after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                try:
                    body = await read_bounded_body(response, self._client.max_response_bytes)
                except (BodyTooLargeError, ProviderTransportError):
                    body = None
                return response.status_code, after, body
            finally:
                await response.aclose()

        try:
            status, after, body = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _retry(FailureKind.TRANSPORT, "download tracking dispatch checkpoint is unavailable")
        except (ProviderTransportError, TimeoutError, ValueError):
            return _unknown(call, prior_sends, FailureKind.TRANSPORT, "download tracking outcome is unknown")

        if status in (429, 503):
            if not await _record_can_resend(fence):
                return _retry(
                    FailureKind.TRANSPORT, "download tracking retry checkpoint is unavailable", after
                )
            kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
            return _retry(kind, "Unsplash is temporarily unavailable", after)

        if not prior_sends and status in _REFUSALS and _definite_refusal(body):
            await _record_can_resend(fence)
            if status == 404:
                return _branch("notFound", FailureKind.NOT_FOUND, "Unsplash photo was not found")
            return _branch(
                "providerRejected",
                _rejection_kind(status),
                f"Unsplash rejected download tracking with HTTP {status}",
            )
        if status != 200:
            return _unknown(
                call, prior_sends, FailureKind.AVAILABILITY, "download tracking outcome is unknown", after
            )
        if body is None:
            return _unknown(
                call, prior_sends, FailureKind.PROTOCOL, "Unsplash download response could not be read"
            )
        try:
            url = _string(_object(json.loads(body)), "url")
            if not _is_https(url):
                raise ValueError("invalid download URL")
        except (TypeError, ValueError):
            return _unknown(
                call, prior_sends, FailureKind.PROTOCOL, "Unsplash download response has an invalid URL"
            )
        return MutationAttempt.branch_result("tracked", TrackedPhotoDownload(url), Receipt())


def _definite_refusal(body: bytes | None) -> bool:
    if body is None:
        return False
    try:
        document = _object(json.loads(body))
        errors = document.get("errors")
        return (
            isinstance(errors, list)
            and bool(errors)
            and all(item is None or isinstance(item, str) for item in errors)
            and not _string(document, "url")
        )
    except (TypeError, ValueError):
        return False


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[TrackedPhotoDownload]:
    return MutationAttempt.branch_result(
        branch, TrackedPhotoDownload(), Receipt(), Failure(kind, CONNECTOR_ID, _OPERATION, message)
    )


def _retry(kind: FailureKind, message: str, after: float = 0) -> MutationAttempt[TrackedPhotoDownload]:
    return MutationAttempt.retry(Failure(kind, CONNECTOR_ID, _OPERATION, message), after)


def _uncertain(kind: FailureKind, message: str) -> MutationAttempt[TrackedPhotoDownload]:
    return MutationAttempt.uncertain(
        TrackedPhotoDownload(), Failure(kind, CONNECTOR_ID, _OPERATION, message), Receipt()
    )


def _unknown(
    call: Call, prior_sends: int, kind: FailureKind, message: str, after: float = 0
) -> MutationAttempt[TrackedPhotoDownload]:
    if prior_sends + 1 < call.max_sends:
        return _retry(kind, message, after)
    return _uncertain(kind, message)
