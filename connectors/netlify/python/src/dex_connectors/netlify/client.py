# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Netlify site and deploy operations and their provider outcome classification."""

import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar
from urllib.parse import quote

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
    LIST_DEPLOYS_DEFINITION as LIST_DEPLOYS_DEFINITION,
)
from ._generated.definitions import (
    LIST_DEPLOYS_OPERATION_ID as LIST_DEPLOYS_OPERATION_ID,
)
from ._generated.definitions import (
    LIST_SITES_DEFINITION as LIST_SITES_DEFINITION,
)
from ._generated.definitions import (
    LIST_SITES_OPERATION_ID as LIST_SITES_OPERATION_ID,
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
from .models import (
    CancelDeployInput,
    DeletedSite,
    DeleteSiteInput,
    Deploy,
    DeploysPage,
    GetDeployInput,
    GetSiteInput,
    ListDeploysInput,
    ListSitesInput,
    Site,
    SitesPage,
)

PROVIDER_NAME = "Netlify"
_DEFAULT_BASE_URL = "https://api.netlify.com/api/v1"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    404: FailureKind.NOT_FOUND,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Netlify configuration is required")
        if credentials is None:
            raise ValueError("Netlify credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Netlify timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_sites(self) -> "ListSitesOperation":
        """Bind the site page Query to this client."""
        return ListSitesOperation(self)

    def list_deploys(self) -> "ListDeploysOperation":
        """Bind the deploy page Query to this client."""
        return ListDeploysOperation(self)

    def get_site(self) -> "GetSiteOperation":
        """Bind the GetSite Query to this client."""
        return GetSiteOperation(self)

    def get_deploy(self) -> "GetDeployOperation":
        """Bind the GetDeploy Query to this client."""
        return GetDeployOperation(self)

    def delete_site(self) -> "DeleteSiteOperation":
        """Bind the DeleteSite Mutation to this client."""
        return DeleteSiteOperation(self)

    def cancel_deploy(self) -> "CancelDeployOperation":
        """Bind the CancelDeploy Mutation to this client."""
        return CancelDeployOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def _send(
        self, call: Call, operation: str, method: str, path: str
    ) -> tuple[httpx.Response, SecretString] | Failure:
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return Failure(
                FailureKind.AUTHENTICATION, CONNECTOR_ID, operation, "connection credentials are unavailable"
            )
        token = credentials.access_token.reveal()
        if not token or not is_header_safe_credential(token):
            return Failure(
                FailureKind.AUTHENTICATION, CONNECTOR_ID, operation, "connection credentials are invalid"
            )
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={"Authorization": "Bearer " + token, "Accept": "application/json"},
            )
        except (httpx.HTTPError, ValueError):
            return Failure(FailureKind.LOCAL_DEFECT, CONNECTOR_ID, operation, "request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
            return response, credentials.access_token
        except ProviderTransportError:
            return Failure(FailureKind.AVAILABILITY, CONNECTOR_ID, operation, "Netlify request failed")

    async def _write(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        empty: Output,
        success: str,
        expected_status: int,
        decode: Callable[[bytes, SecretString], Output],
    ) -> MutationAttempt[Output]:
        exchange = await self._send(call, operation, method, path)
        if isinstance(exchange, Failure):
            if exchange.kind == FailureKind.AVAILABILITY:
                return MutationAttempt.retry(exchange, 0)
            return MutationAttempt.branch_result(DEFECT, empty, Receipt(), exchange)
        response, access_token = exchange

        def retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Output]:
            return MutationAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), delay)

        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                return retry(
                    kind,
                    f"Netlify returned HTTP {status}",
                    parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC)),
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
                if status == expected_status:
                    return MutationAttempt.branch_result(success, decode(body, access_token), Receipt())
            except (BodyTooLargeError, ProviderTransportError, ValueError, TypeError):
                return retry(
                    FailureKind.PROTOCOL if status == expected_status else FailureKind.TRANSPORT,
                    "Netlify write receipt could not be verified",
                )
            if not _definite_refusal(status, body):
                return retry(FailureKind.TRANSPORT, "Netlify write outcome is unknown")
            return MutationAttempt.branch_result(
                NOT_FOUND if status == 404 else PROVIDER_REJECTED,
                empty,
                Receipt(),
                Failure(
                    _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION),
                    CONNECTOR_ID,
                    operation,
                    f"Netlify returned HTTP {status}",
                ),
            )
        finally:
            await response.aclose()

    async def execute_query(
        self,
        call: Call,
        operation: str,
        path: str,
        empty: Output,
        has_not_found_branch: bool,
        decode: Callable[[Any], Output],
        success_branch: str = LISTED,
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go executeQuery helper."""
        exchange = await self._send(call, operation, "GET", path)
        if isinstance(exchange, Failure):
            if exchange.kind == FailureKind.AVAILABILITY:
                return QueryAttempt.retry(exchange, 0)
            return QueryAttempt.branch_result(DEFECT, empty, Receipt(), exchange)
        response, access_token = exchange
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                return _retry(operation, kind, f"{PROVIDER_NAME} returned HTTP {status}", retry_after)
            if status != 200:
                branch = NOT_FOUND if status == 404 and has_not_found_branch else PROVIDER_REJECTED
                kind = _STATUS_KINDS.get(status, FailureKind.PROVIDER_REJECTION)
                return _failed(operation, branch, empty, kind, f"{PROVIDER_NAME} returned HTTP {status}")
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "response was interrupted", 0)
            try:
                value = decode(_provider_json(body, access_token))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "response was malformed"
                )
            return QueryAttempt.branch_result(success_branch, value, Receipt())
        finally:
            await response.aclose()


class ListSitesOperation:
    """Read every site the token can see."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Netlify client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_SITES_DEFINITION

    async def invoke(self, call: Call, input: ListSitesInput) -> QueryAttempt[SitesPage]:
        """Read once, then select a branch or safe retry."""
        operation = LIST_SITES_OPERATION_ID
        if not isinstance(input, ListSitesInput):
            return _failed(operation, DEFECT, SitesPage(), FailureKind.VALIDATION, "input is invalid")
        return await self.client.execute_query(call, operation, "/sites", SitesPage(), False, _decode_sites)


class ListDeploysOperation:
    """Read the deploys of one Netlify site."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Netlify client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_DEPLOYS_DEFINITION

    async def invoke(self, call: Call, input: ListDeploysInput) -> QueryAttempt[DeploysPage]:
        """Validate the site ID, read once, then select a branch or safe retry."""
        operation = LIST_DEPLOYS_OPERATION_ID
        if (
            not isinstance(input, ListDeploysInput)
            or not isinstance(input.site_id, str)
            or not input.site_id.strip()
        ):
            return _failed(operation, DEFECT, DeploysPage(), FailureKind.VALIDATION, "siteId is required")
        path = "/sites/" + quote(input.site_id, safe="") + "/deploys"
        return await self.client.execute_query(call, operation, path, DeploysPage(), True, _decode_deploys)


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_sites(document: Any) -> SitesPage:
    return SitesPage(
        tuple(
            Site(_string(item, "id"), _string(item, "name"), _string(item, "url"), _string(item, "admin_url"))
            for item in map(_object, _array(document))
        )
    )


def _decode_deploys(document: Any) -> DeploysPage:
    return DeploysPage(
        tuple(
            Deploy(
                _string(item, "id"), _string(item, "site_id"), _string(item, "state"), _string(item, "url")
            )
            for item in map(_object, _array(document))
        )
    )


def _array(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError
    return value


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "Netlify HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Netlify personal access token, resolved anew for every provider attempt."


def _provider_json(body: bytes, access_token: SecretString) -> Any:
    document = json.loads(body)
    token = access_token.reveal()
    pending = [document]
    while pending:
        value = pending.pop()
        if isinstance(value, str) and token in value:
            raise ValueError("response contains credential material")
        if isinstance(value, list):
            pending.extend(value)
        elif isinstance(value, dict):
            pending.extend(value.values())
    return document


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in {400, 401, 403, 404, 411, 413, 414, 415, 422}:
        return False
    try:
        value = _object(json.loads(body))
        return not _string(value, "id") and bool(_string(value, "message").strip())
    except (ValueError, TypeError):
        return False


def _site(document: Any) -> Site:
    value = _object(document)
    result = Site(
        _string(value, "id"), _string(value, "name"), _string(value, "url"), _string(value, "admin_url")
    )
    if not result.id:
        raise ValueError("missing site ID")
    return result


def _deploy(document: Any) -> Deploy:
    value = _object(document)
    result = Deploy(
        _string(value, "id"), _string(value, "site_id"), _string(value, "state"), _string(value, "url")
    )
    if not result.id or value.get("error") is not None:
        raise ValueError("invalid deploy receipt")
    return result


def _identifier(value: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("missing Netlify identifier")
    return quote(value, safe=":$&=+@")


class GetSiteOperation:
    """Invoke Netlify getSite through its manifest Query contract."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation identity and branches."""
        return definitions.GET_SITE_DEFINITION

    async def invoke(self, call: Call, input: GetSiteInput) -> QueryAttempt[Site]:
        """Validate the required identifiers and classify one bounded request."""
        try:
            if not isinstance(input, GetSiteInput):
                raise ValueError
            site_id = _identifier(input.site_id)
        except ValueError:
            return QueryAttempt.branch_result(
                DEFECT,
                Site(),
                Receipt(),
                Failure(FailureKind.VALIDATION, CONNECTOR_ID, "getSite", "Netlify identifier is required"),
            )
        return await self.client.execute_query(
            call, "getSite", f"/sites/{site_id}", Site(), True, _site, "found"
        )


class GetDeployOperation:
    """Invoke Netlify getDeploy through its manifest Query contract."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest operation identity and branches."""
        return definitions.GET_DEPLOY_DEFINITION

    async def invoke(self, call: Call, input: GetDeployInput) -> QueryAttempt[Deploy]:
        """Validate the required identifiers and classify one bounded request."""
        try:
            if not isinstance(input, GetDeployInput):
                raise ValueError
            site_id = _identifier(input.site_id)
            deploy_id = _identifier(input.deploy_id)
        except ValueError:
            return QueryAttempt.branch_result(
                DEFECT,
                Deploy(),
                Receipt(),
                Failure(FailureKind.VALIDATION, CONNECTOR_ID, "getDeploy", "Netlify identifier is required"),
            )
        return await self.client.execute_query(
            call, "getDeploy", f"/sites/{site_id}/deploys/{deploy_id}", Deploy(), True, _deploy, "found"
        )


class DeleteSiteOperation:
    """Invoke Netlify deleteSite through its manifest Mutation contract."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest operation identity and branches."""
        return definitions.DELETE_SITE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteSiteInput) -> IdempotencyKey:
        """Use the durable call identity for this repeat-safe write."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteSiteInput) -> MutationAttempt[DeletedSite]:
        """Validate the required identifiers and classify one bounded request."""
        try:
            if not isinstance(input, DeleteSiteInput):
                raise ValueError
            site_id = _identifier(input.site_id)
        except ValueError:
            return MutationAttempt.branch_result(
                DEFECT,
                DeletedSite(),
                Receipt(),
                Failure(FailureKind.VALIDATION, CONNECTOR_ID, "deleteSite", "Netlify identifier is required"),
            )

        def receipt(body: bytes, _access_token: SecretString) -> DeletedSite:
            if body:
                raise ValueError("contradictory site deletion receipt")
            return DeletedSite(input.site_id)

        return await self.client._write(
            call, "deleteSite", "DELETE", f"/sites/{site_id}", DeletedSite(), "deleted", 204, receipt
        )


class CancelDeployOperation:
    """Invoke Netlify cancelDeploy through its manifest Mutation contract."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest operation identity and branches."""
        return definitions.CANCEL_DEPLOY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CancelDeployInput) -> IdempotencyKey:
        """Use the durable call identity for this repeat-safe write."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CancelDeployInput) -> MutationAttempt[Deploy]:
        """Validate the required identifiers and classify one bounded request."""
        try:
            if not isinstance(input, CancelDeployInput):
                raise ValueError
            deploy_id = _identifier(input.deploy_id)
        except ValueError:
            return MutationAttempt.branch_result(
                DEFECT,
                Deploy(),
                Receipt(),
                Failure(
                    FailureKind.VALIDATION, CONNECTOR_ID, "cancelDeploy", "Netlify identifier is required"
                ),
            )

        def receipt(body: bytes, access_token: SecretString) -> Deploy:
            return _deploy(_provider_json(body, access_token))

        return await self.client._write(
            call, "cancelDeploy", "POST", f"/deploys/{deploy_id}/cancel", Deploy(), "cancelled", 201, receipt
        )
