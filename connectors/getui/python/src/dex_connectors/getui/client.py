# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Getui historical push report transport and Go-compatible decisions."""

import asyncio
import hashlib
import json
import re
from collections.abc import Callable
from datetime import UTC, datetime, timedelta, timezone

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
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_DAILY_PUSH_REPORT_DEFINITION
from .models import GetDailyPushReportInput, GetDailyPushReportOutput
from .report_reply import report_reply, token_reply

_BASE = "https://restapi.getui.com/v2/"


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[GetDailyPushReportOutput]:
    return QueryAttempt.branch_result(
        branch, GetDailyPushReportOutput(), Receipt(), Failure(kind, "getui", "getDailyPushReport", message)
    )


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[GetDailyPushReportOutput]:
    return QueryAttempt.retry(Failure(kind, "getui", "getDailyPushReport", message), delay)


def _valid_opaque(value: str) -> bool:
    return (
        bool(value)
        and len(value) <= 1024
        and value.strip() == value
        and all(0x20 < ord(character) < 0x7F for character in value)
    )


class Client:
    """Resolve Getui app credentials and cache short-lived auth tokens in memory."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Getui configuration and credential source are required")
        if config.timeout_seconds <= 0 or not 0 < config.max_response_bytes <= 16 << 20:
            raise ValueError("Getui timeout or response limit is invalid")
        self.credentials = credentials
        self.max_response_bytes = config.max_response_bytes
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))
        self.tokens: dict[str, tuple[str, int]] = {}
        self._token_lock = asyncio.Lock()

    def get_daily_push_report(self) -> "GetDailyPushReportOperation":
        """Bind the historical daily report Query to this client."""
        return GetDailyPushReportOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def token_for(
        self, credentials: Credentials
    ) -> tuple[str, QueryAttempt[GetDailyPushReportOutput] | None]:
        """Use a valid cached token or exchange app credentials for a new one."""
        async with self._token_lock:
            return await self._acquire_token(credentials)

    async def _acquire_token(
        self, credentials: Credentials
    ) -> tuple[str, QueryAttempt[GetDailyPushReportOutput] | None]:
        app_key = credentials.app_key.reveal()
        master_secret = credentials.master_secret.reveal()
        cache_key = hashlib.sha256(
            (credentials.app_id + "\x00" + app_key + "\x00" + master_secret).encode()
        ).hexdigest()
        cached = self.tokens.get(cache_key)
        if cached and _milliseconds(self.now()) + 60_000 < cached[1]:
            return cached[0], None
        timestamp = str(_milliseconds(self.now()))
        signature = hashlib.sha256((app_key + timestamp + master_secret).encode()).hexdigest()
        payload = json.dumps(
            {"appkey": app_key, "sign": signature, "timestamp": timestamp},
            separators=(",", ":"),
        ).encode()
        request = self.http_client.build_request(
            "POST",
            _BASE + credentials.app_id + "/auth",
            content=payload,
            headers={"Content-Type": "application/json;charset=utf-8", "Accept": "application/json"},
        )
        body, error = await self._request(request, "auth")
        if error is not None:
            return "", error
        assert body is not None
        try:
            code, token, expiry_text = token_reply(body)
            if code:
                return "", _branch(
                    "providerRejected", FailureKind.AUTHENTICATION, "Getui rejected authentication"
                )
            if not re.fullmatch(r"[+-]?[0-9]+", expiry_text) or not _valid_opaque(token):
                raise ValueError
            expiry = int(expiry_text)
            if expiry >= 1 << 63 or expiry <= _milliseconds(self.now()) + 60_000:
                raise ValueError
        except (ValueError, RecursionError):
            return "", _branch("invalidResponse", FailureKind.PROTOCOL, "Getui returned invalid token data")
        self.tokens[cache_key] = (token, expiry)
        return token, None

    async def _request(
        self, request: httpx.Request, phase: str
    ) -> tuple[bytes | None, QueryAttempt[GetDailyPushReportOutput] | None]:
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return None, _retry(FailureKind.AVAILABILITY, f"Getui {phase} request failed")
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return None, _retry(FailureKind.RATE_LIMIT, "Getui rate limited the request", delay)
            if status == 408 or status >= 500:
                return None, _retry(
                    FailureKind.AVAILABILITY, "Getui service is temporarily unavailable", delay
                )
            if status != 200:
                kind = (
                    FailureKind.AUTHENTICATION
                    if status == 401
                    else FailureKind.AUTHORIZATION
                    if status == 403
                    else FailureKind.PROVIDER_REJECTION
                )
                return None, _branch("providerRejected", kind, f"Getui rejected request with HTTP {status}")
            try:
                return await read_bounded_body(response, self.max_response_bytes), None
            except BodyTooLargeError:
                return None, _branch(
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    f"Getui {phase} exceeded the configured response limit",
                )
            except ProviderTransportError:
                return None, _retry(FailureKind.AVAILABILITY, f"Getui {phase} response was interrupted")
        finally:
            await response.aclose()


class GetDailyPushReportOperation:
    """Read one prior-day aggregate push report without sending messages."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Getui client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated daily report Query identity."""
        return GET_DAILY_PUSH_REPORT_DEFINITION

    async def invoke(
        self, call: Call, input: GetDailyPushReportInput
    ) -> QueryAttempt[GetDailyPushReportOutput]:
        """Exchange app credentials and classify one historical report response."""
        try:
            if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", input.date):
                raise ValueError
            year, month, day = map(int, input.date.split("-"))
            datetime(year or 400, month, day)
        except ValueError:
            return _branch(
                "defect", FailureKind.VALIDATION, "Getui report date must be a prior YYYY-MM-DD date"
            )
        today = self.client.now().astimezone(timezone(timedelta(hours=8))).date()
        if input.date >= today.isoformat():
            return _branch(
                "defect", FailureKind.VALIDATION, "Getui report date must be a prior YYYY-MM-DD date"
            )
        try:
            credentials = await self.client.credentials.resolve(call)
            if (
                not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", credentials.app_id)
                or not _valid_opaque(credentials.app_key.reveal())
                or not _valid_opaque(credentials.master_secret.reveal())
            ):
                raise ValueError("invalid credentials")
        except (ValueError, LookupError, OSError):
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Getui app credentials are unavailable or invalid"
            )
        token, error = await self.client.token_for(credentials)
        if error is not None:
            return error
        request = self.client.http_client.build_request(
            "GET",
            _BASE + credentials.app_id + "/report/push/date/" + input.date,
            headers={"Accept": "application/json", "token": token},
        )
        body, error = await self.client._request(request, "report")
        if error is not None:
            return error
        assert body is not None
        return self._decode_report(body, input, credentials, token)

    def _decode_report(
        self, body: bytes, input: GetDailyPushReportInput, credentials: Credentials, token: str
    ) -> QueryAttempt[GetDailyPushReportOutput]:
        try:
            code, output = report_reply(body, input.date)
        except (ValueError, RecursionError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Getui returned invalid report data")
        if code == 10001:
            cache_key = hashlib.sha256(
                (
                    credentials.app_id
                    + "\x00"
                    + credentials.app_key.reveal()
                    + "\x00"
                    + credentials.master_secret.reveal()
                ).encode()
            ).hexdigest()
            cached = self.client.tokens.get(cache_key)
            if cached and cached[0] == token:
                self.client.tokens.pop(cache_key, None)
            return _retry(FailureKind.AUTHENTICATION, "Getui token expired; renew authentication")
        if code != 0:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Getui rejected the report with code {code}",
            )
        if output is None:
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Getui returned incomplete totals")
        return QueryAttempt.branch_result("found", output, Receipt())


def _milliseconds(value: datetime) -> int:
    return (value - datetime(1970, 1, 1, tzinfo=UTC)) // timedelta(milliseconds=1)
