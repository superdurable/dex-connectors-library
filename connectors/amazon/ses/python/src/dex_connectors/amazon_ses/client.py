# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Signed Amazon SES identity reads with Go-compatible outcomes."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING
from urllib.parse import quote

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
from ._generated.definitions import GET_EMAIL_IDENTITY_DEFINITION
from .models import EmailIdentityDetails, GetEmailIdentityInput
from .sigv4 import sign_headers

_EMAIL_IDENTITY = re.compile(r"^[A-Za-z0-9._+@-]{1,254}$")
if TYPE_CHECKING:
    from . import management

_REGION = re.compile(r"^[a-z]{2}(?:-gov)?-[a-z]+-[0-9]+$")


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or local failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "amazon-ses", "getEmailIdentity", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[EmailIdentityDetails]:
    return QueryAttempt.branch_result(branch, EmailIdentityDetails(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[EmailIdentityDetails]:
    return QueryAttempt.retry(_failure(kind, message), delay)


class Client:
    """Resolve AWS credentials and sign regional SES requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("SES configuration and credential source are required")
        if (
            not _REGION.fullmatch(config.region)
            or config.timeout_seconds <= 0
            or config.max_response_bytes < 1
        ):
            raise ValueError("SES Region or request limits are invalid")
        endpoint = config.endpoint or f"https://email.{config.region}.amazonaws.com"
        self.endpoint = validate_base_url(endpoint).rstrip("/")
        self.region = config.region
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None
        self.now = now or (lambda: datetime.now(UTC))

    def get_email_identity(self) -> GetEmailIdentityOperation:
        """Bind the getEmailIdentity Query to this client."""
        return GetEmailIdentityOperation(self)

    def create_email_identity(self) -> management.CreateEmailIdentityOperation:
        """Bind the create email identity operation."""
        from .management import CreateEmailIdentityOperation

        return CreateEmailIdentityOperation(self)

    def list_email_identities(self) -> management.ListEmailIdentitiesOperation:
        """Bind the list email identities operation."""
        from .management import ListEmailIdentitiesOperation

        return ListEmailIdentitiesOperation(self)

    def delete_email_identity(self) -> management.DeleteEmailIdentityOperation:
        """Bind the delete email identity operation."""
        from .management import DeleteEmailIdentityOperation

        return DeleteEmailIdentityOperation(self)

    def send_email(self) -> management.SendEmailOperation:
        """Bind the send email operation."""
        from .management import SendEmailOperation

        return SendEmailOperation(self)

    def create_email_template(self) -> management.CreateEmailTemplateOperation:
        """Bind the create email template operation."""
        from .management import CreateEmailTemplateOperation

        return CreateEmailTemplateOperation(self)

    def get_email_template(self) -> management.GetEmailTemplateOperation:
        """Bind the get email template operation."""
        from .management import GetEmailTemplateOperation

        return GetEmailTemplateOperation(self)

    def list_email_templates(self) -> management.ListEmailTemplatesOperation:
        """Bind the list email templates operation."""
        from .management import ListEmailTemplatesOperation

        return ListEmailTemplatesOperation(self)

    def update_email_template(self) -> management.UpdateEmailTemplateOperation:
        """Bind the update email template operation."""
        from .management import UpdateEmailTemplateOperation

        return UpdateEmailTemplateOperation(self)

    def delete_email_template(self) -> management.DeleteEmailTemplateOperation:
        """Bind the delete email template operation."""
        from .management import DeleteEmailTemplateOperation

        return DeleteEmailTemplateOperation(self)

    def send_templated_email(self) -> management.SendTemplatedEmailOperation:
        """Bind the send templated email operation."""
        from .management import SendTemplatedEmailOperation

        return SendTemplatedEmailOperation(self)

    def create_custom_verification_email_template(
        self,
    ) -> management.CreateCustomVerificationEmailTemplateOperation:
        """Bind the create custom verification email template operation."""
        from .management import CreateCustomVerificationEmailTemplateOperation

        return CreateCustomVerificationEmailTemplateOperation(self)

    def get_custom_verification_email_template(
        self,
    ) -> management.GetCustomVerificationEmailTemplateOperation:
        """Bind the get custom verification email template operation."""
        from .management import GetCustomVerificationEmailTemplateOperation

        return GetCustomVerificationEmailTemplateOperation(self)

    def list_custom_verification_email_templates(
        self,
    ) -> management.ListCustomVerificationEmailTemplatesOperation:
        """Bind the list custom verification email templates operation."""
        from .management import ListCustomVerificationEmailTemplatesOperation

        return ListCustomVerificationEmailTemplatesOperation(self)

    def update_custom_verification_email_template(
        self,
    ) -> management.UpdateCustomVerificationEmailTemplateOperation:
        """Bind the update custom verification email template operation."""
        from .management import UpdateCustomVerificationEmailTemplateOperation

        return UpdateCustomVerificationEmailTemplateOperation(self)

    def delete_custom_verification_email_template(
        self,
    ) -> management.DeleteCustomVerificationEmailTemplateOperation:
        """Bind the delete custom verification email template operation."""
        from .management import DeleteCustomVerificationEmailTemplateOperation

        return DeleteCustomVerificationEmailTemplateOperation(self)

    def send_custom_verification_email(self) -> management.SendCustomVerificationEmailOperation:
        """Bind the send custom verification email operation."""
        from .management import SendCustomVerificationEmailOperation

        return SendCustomVerificationEmailOperation(self)

    async def aclose(self) -> None:
        """Close an owned transport after Worker shutdown."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get_email_identity(self, call: Call, name: str) -> _Exchange:
        return await self._request(call, "GET", "/v2/email/identities/" + _identity_path_segment(name))

    async def _signing_credentials(self, call: Call) -> tuple[str, str, str] | None:
        try:
            credentials = await self.credentials.resolve(call)
            access_key = credentials.access_key_id.reveal()
            secret_key = credentials.secret_access_key.reveal()
            session_token = credentials.session_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return None
        if not all((is_header_safe_credential(access_key), is_header_safe_credential(secret_key))) or (
            session_token and not is_header_safe_credential(session_token)
        ):
            return None
        return access_key, secret_key, session_token

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: bytes | None = None,
        *,
        credentials: tuple[str, str, str] | None = None,
    ) -> _Exchange:
        credentials = credentials if credentials is not None else await self._signing_credentials(call)
        if credentials is None:
            return _Exchange(error="credential")
        access_key, secret_key, session_token = credentials
        url = self.endpoint + path
        headers = sign_headers(
            method=method,
            url=url,
            headers={"Content-Type": "application/json"} if payload is not None else {},
            body=payload or b"",
            access_key_id=access_key,
            secret_access_key=secret_key,
            session_token=session_token,
            region=self.region,
            service="ses",
            signing_time=self.now(),
        )
        try:
            request = self.http_client.build_request(method, url, headers=headers, content=payload)
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), self.now())
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            if any(secret.encode() in body for secret in (access_key, secret_key, session_token) if secret):
                return _Exchange(status=response.status_code, retry_after=retry_after, error="credential")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


def _identity_path_segment(name: str) -> str:
    return quote(name, safe="@+")


class GetEmailIdentityOperation:
    """Read one SES identity verification status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_EMAIL_IDENTITY_DEFINITION

    async def invoke(self, call: Call, input: GetEmailIdentityInput) -> QueryAttempt[EmailIdentityDetails]:
        """Classify signed provider outcomes and bounded metadata."""
        if not isinstance(input, GetEmailIdentityInput) or not _EMAIL_IDENTITY.fullmatch(
            input.email_identity
        ):
            return _branch("defect", FailureKind.VALIDATION, "SES email identity is invalid")
        exchange = await self.client._get_email_identity(call, input.email_identity)
        if exchange.error == "credential":
            return _branch("defect", FailureKind.AUTHENTICATION, "SES credentials are unavailable or invalid")
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "SES request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "SES rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(FailureKind.AVAILABILITY, "SES is temporarily unavailable", exchange.retry_after)
        if exchange.status == 404:
            return QueryAttempt.branch_result("missing", EmailIdentityDetails(), Receipt())
        if exchange.status != 200:
            return _branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"SES rejected HTTP {exchange.status}"
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "SES response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "SES response was interrupted")
        try:
            document = json.loads(exchange.body)
        except (ValueError, UnicodeDecodeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "SES returned invalid identity JSON")
        status = document.get("VerificationStatus") if isinstance(document, dict) else None
        if status not in {"PENDING", "SUCCESS", "FAILED", "TEMPORARY_FAILURE", "NOT_STARTED"}:
            return _branch("invalidResponse", FailureKind.PROTOCOL, "SES returned invalid identity JSON")
        return QueryAttempt.branch_result(
            "found", EmailIdentityDetails(input.email_identity, status), Receipt()
        )
