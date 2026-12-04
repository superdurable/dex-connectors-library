# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded OneSpan Sign transaction operations with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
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
from ._generated.definitions import GET_PACKAGE_DEFINITION
from .models import GetPackageInput, PackageStatus

if TYPE_CHECKING:
    from . import management


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "onespan-sign", "getPackage", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[PackageStatus]:
    return QueryAttempt.branch_result(branch, PackageStatus(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[PackageStatus]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_package_id(package_id: object) -> bool:
    return (
        isinstance(package_id, str)
        and bool(package_id)
        and len(package_id.encode("utf-8")) <= 256
        and not any(ord(char) < 32 or 127 <= ord(char) <= 159 or char in "/?#" for char in package_id)
    )


def _decode_package(body: bytes, requested_package_id: str) -> PackageStatus:
    raw: Any = json.loads(body)
    if (
        not isinstance(raw, dict)
        or raw.get("id") != requested_package_id
        or not isinstance(raw.get("name"), str)
        or not raw["name"].strip()
        or not isinstance(raw.get("status"), str)
        or not raw["status"].strip()
    ):
        raise ValueError("package identity or name missing")
    return PackageStatus(raw["id"], raw["name"], raw["status"])


class Client:
    """Resolve an API key per call and send bounded requests."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("OneSpan Sign configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("OneSpan Sign request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_package(self) -> GetPackageOperation:
        """Bind the getPackage Query to this client."""
        return GetPackageOperation(self)

    def list_packages(self) -> management.ListPackagesOperation:
        """Bind the list packages operation."""
        from .management import ListPackagesOperation

        return ListPackagesOperation(self)

    def create_draft_package(self) -> management.CreateDraftPackageOperation:
        """Bind the create draft package operation."""
        from .management import CreateDraftPackageOperation

        return CreateDraftPackageOperation(self)

    def update_package_name(self) -> management.UpdatePackageNameOperation:
        """Bind the update package name operation."""
        from .management import UpdatePackageNameOperation

        return UpdatePackageNameOperation(self)

    def send_package(self) -> management.SendPackageOperation:
        """Bind the send package operation."""
        from .management import SendPackageOperation

        return SendPackageOperation(self)

    def trash_package(self) -> management.TrashPackageOperation:
        """Bind the trash package operation."""
        from .management import TrashPackageOperation

        return TrashPackageOperation(self)

    def delete_package(self) -> management.DeletePackageOperation:
        """Bind the delete package operation."""
        from .management import DeletePackageOperation

        return DeletePackageOperation(self)

    def list_signer_roles(self) -> management.ListSignerRolesOperation:
        """Bind the list signer roles operation."""
        from .management import ListSignerRolesOperation

        return ListSignerRolesOperation(self)

    def get_signer_role(self) -> management.GetSignerRoleOperation:
        """Bind the get signer role operation."""
        from .management import GetSignerRoleOperation

        return GetSignerRoleOperation(self)

    def add_signer(self) -> management.AddSignerOperation:
        """Bind the add signer operation."""
        from .management import AddSignerOperation

        return AddSignerOperation(self)

    def update_signer(self) -> management.UpdateSignerOperation:
        """Bind the update signer operation."""
        from .management import UpdateSignerOperation

        return UpdateSignerOperation(self)

    def remove_signer(self) -> management.RemoveSignerOperation:
        """Bind the remove signer operation."""
        from .management import RemoveSignerOperation

        return RemoveSignerOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, package_id: str) -> _Exchange:
        return await self._request(call, "GET", "/packages/" + quote(package_id, safe=""))

    async def _request(
        self, call: Call, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(api_key):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={"Accept": "application/json", "Authorization": "Basic " + api_key},
                json=payload,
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


class GetPackageOperation:
    """Read one package's ID, name, and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_PACKAGE_DEFINITION

    async def invoke(self, call: Call, input: GetPackageInput) -> QueryAttempt[PackageStatus]:
        """Classify package lookup outcomes consistently with Go."""
        if not isinstance(input, GetPackageInput) or not _valid_package_id(input.package_id):
            return _branch("defect", FailureKind.VALIDATION, "package ID must be 1–256 printable characters")
        exchange = await self.client._get(call, input.package_id)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "OneSpan Sign credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "OneSpan Sign request failed")
        if exchange.status == 429:
            return _retry(
                FailureKind.RATE_LIMIT, "OneSpan Sign rate limited the request", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "OneSpan Sign is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "OneSpan Sign did not expose the package")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"OneSpan Sign rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "OneSpan Sign response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "OneSpan Sign response was interrupted")
        try:
            package_status = _decode_package(exchange.body, input.package_id)
        except (ValueError, TypeError, UnicodeDecodeError):
            return _branch(
                "invalidResponse", FailureKind.PROTOCOL, "OneSpan Sign returned invalid package JSON"
            )
        return QueryAttempt.branch_result("found", package_status, Receipt())
