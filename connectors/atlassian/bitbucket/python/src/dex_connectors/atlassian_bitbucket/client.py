# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bitbucket provider reads and Go-compatible branch classification."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import TYPE_CHECKING, Any, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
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
    LIST_PULL_REQUESTS_DEFINITION as LIST_PULL_REQUESTS_DEFINITION,
)
from ._generated.definitions import (
    LIST_PULL_REQUESTS_OPERATION_ID as LIST_PULL_REQUESTS_OPERATION_ID,
)
from ._generated.definitions import (
    LIST_REPOSITORIES_DEFINITION as LIST_REPOSITORIES_DEFINITION,
)
from ._generated.definitions import (
    LIST_REPOSITORIES_OPERATION_ID as LIST_REPOSITORIES_OPERATION_ID,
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
    ListPullRequestsInput,
    ListRepositoriesInput,
    PullRequest,
    PullRequestPage,
    Repository,
    RepositoryPage,
)

_DEFAULT_BASE_URL = "https://api.bitbucket.org/2.0"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


if TYPE_CHECKING:
    from . import management


@dataclass(frozen=True, slots=True)
class _WriteExchange:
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
        *,
        webhook_secret: SecretString | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Bitbucket configuration is required")
        if credentials is None:
            raise ValueError("Bitbucket credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.webhook_secret = webhook_secret
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_repositories(self) -> ListRepositoriesOperation:
        """Bind the repository page Query to this client."""
        return ListRepositoriesOperation(self)

    def list_pull_requests(self) -> ListPullRequestsOperation:
        """Bind the pull request page Query to this client."""
        return ListPullRequestsOperation(self)

    def list_branches(self) -> management.ListBranchesOperation:
        """Bind the listBranches operation."""
        from .management import ListBranchesOperation

        return ListBranchesOperation(self)

    def get_branch(self) -> management.GetBranchOperation:
        """Bind the getBranch operation."""
        from .management import GetBranchOperation

        return GetBranchOperation(self)

    def create_branch(self) -> management.CreateBranchOperation:
        """Bind the createBranch operation."""
        from .management import CreateBranchOperation

        return CreateBranchOperation(self)

    def delete_branch(self) -> management.DeleteBranchOperation:
        """Bind the deleteBranch operation."""
        from .management import DeleteBranchOperation

        return DeleteBranchOperation(self)

    def list_pull_request_comments(self) -> management.ListPullRequestCommentsOperation:
        """Bind the listPullRequestComments operation."""
        from .management import ListPullRequestCommentsOperation

        return ListPullRequestCommentsOperation(self)

    def get_pull_request_comment(self) -> management.GetPullRequestCommentOperation:
        """Bind the getPullRequestComment operation."""
        from .management import GetPullRequestCommentOperation

        return GetPullRequestCommentOperation(self)

    def create_pull_request_comment(self) -> management.CreatePullRequestCommentOperation:
        """Bind the createPullRequestComment operation."""
        from .management import CreatePullRequestCommentOperation

        return CreatePullRequestCommentOperation(self)

    def update_pull_request_comment(self) -> management.UpdatePullRequestCommentOperation:
        """Bind the updatePullRequestComment operation."""
        from .management import UpdatePullRequestCommentOperation

        return UpdatePullRequestCommentOperation(self)

    def delete_pull_request_comment(self) -> management.DeletePullRequestCommentOperation:
        """Bind the deletePullRequestComment operation."""
        from .management import DeletePullRequestCommentOperation

        return DeletePullRequestCommentOperation(self)

    def resolve_pull_request_comment(self) -> management.ResolvePullRequestCommentOperation:
        """Bind the resolvePullRequestComment operation."""
        from .management import ResolvePullRequestCommentOperation

        return ResolvePullRequestCommentOperation(self)

    def unresolve_pull_request_comment(self) -> management.UnresolvePullRequestCommentOperation:
        """Bind the unresolvePullRequestComment operation."""
        from .management import UnresolvePullRequestCommentOperation

        return UnresolvePullRequestCommentOperation(self)

    def create_pull_request(self) -> management.CreatePullRequestOperation:
        """Bind the createPullRequest operation."""
        from .management import CreatePullRequestOperation

        return CreatePullRequestOperation(self)

    def merge_pull_request(self) -> management.MergePullRequestOperation:
        """Bind the mergePullRequest operation."""
        from .management import MergePullRequestOperation

        return MergePullRequestOperation(self)

    def decline_pull_request(self) -> management.DeclinePullRequestOperation:
        """Bind the declinePullRequest operation."""
        from .management import DeclinePullRequestOperation

        return DeclinePullRequestOperation(self)

    def create_repository(self) -> management.CreateRepositoryOperation:
        """Bind the createRepository operation."""
        from .management import CreateRepositoryOperation

        return CreateRepositoryOperation(self)

    def update_repository(self) -> management.UpdateRepositoryOperation:
        """Bind the updateRepository operation."""
        from .management import UpdateRepositoryOperation

        return UpdateRepositoryOperation(self)

    def delete_repository(self) -> management.DeleteRepositoryOperation:
        """Bind the deleteRepository operation."""
        from .management import DeleteRepositoryOperation

        return DeleteRepositoryOperation(self)

    def get_repository(self) -> management.GetRepositoryOperation:
        """Bind the getRepository operation."""
        from .management import GetRepositoryOperation

        return GetRepositoryOperation(self)

    def get_pull_request(self) -> management.GetPullRequestOperation:
        """Bind the getPullRequest operation."""
        from .management import GetPullRequestOperation

        return GetPullRequestOperation(self)

    def update_pull_request_title(self) -> management.UpdatePullRequestTitleOperation:
        """Bind the updatePullRequestTitle operation."""
        from .management import UpdatePullRequestTitleOperation

        return UpdatePullRequestTitleOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def authorize(self, call: Call) -> dict[str, str] | None:
        """Return the authentication headers, or None when credentials are unusable."""
        try:
            credentials = await self.credentials.resolve(call)
            token = credentials.access_token.reveal()
        except Exception:
            return None
        if not token or not is_header_safe_credential(token):
            return None
        return {"Authorization": "Bearer " + token}

    async def _prepare_write(
        self,
        call: Call,
        method: str,
        path: str,
        payload: object = None,
    ) -> httpx.Request | _WriteExchange:
        headers = await self.authorize(call)
        if headers is None:
            return _WriteExchange(error="credential")
        headers["Accept"] = "application/json"
        if payload is not None:
            headers["Content-Type"] = "application/json"
        try:
            return self.http_client.build_request(
                method,
                self.base_url + path,
                headers=headers,
                content=None if payload is None else json.dumps(payload).encode(),
            )
        except (httpx.HTTPError, ValueError):
            return _WriteExchange(error="build")

    async def _send_write(self, request: httpx.Request) -> _WriteExchange:
        try:
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError):
            return _WriteExchange(error="transport")
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _WriteExchange(status, retry_after=delay, error="too_large")
            except ProviderTransportError:
                return _WriteExchange(status, retry_after=delay, error="read")
            return _WriteExchange(status, body, delay)
        finally:
            await response.aclose()

    async def execute_read(
        self,
        call: Call,
        operation: str,
        path: str,
        query: dict[str, str],
        empty: Output,
        success: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """Send one GET and classify it exactly like the Go executeRead helper."""
        endpoint = self.base_url + path
        if query:
            endpoint += "?" + urlencode(sorted(query.items()))
        headers = await self.authorize(call)
        if headers is None:
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "Bitbucket credentials are unavailable"
            )
        try:
            request = self.http_client.build_request(
                "GET", endpoint, headers={"Accept": "application/json", **headers}
            )
        except (httpx.HTTPError, ValueError):
            return _failed(
                operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "provider request could not be built"
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider read failed", 0)
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _retry(
                    operation, FailureKind.RATE_LIMIT, "provider rate limited the read", retry_after
                )
            if status == 408 or status >= 500:
                return _retry(
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider read is temporarily unavailable",
                    retry_after,
                )
            if status == 404:
                return _failed(
                    operation, NOT_FOUND, empty, FailureKind.PROVIDER_REJECTION, "resource was not found"
                )
            if status == 401:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.AUTHENTICATION,
                    "provider rejected credentials",
                )
            if status == 403:
                return _failed(
                    operation, PROVIDER_REJECTED, empty, FailureKind.AUTHORIZATION, "provider denied access"
                )
            if status != 200:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected read with HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            try:
                value = decode(json.loads(body))
            except (ValueError, TypeError, RecursionError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "provider returned invalid JSON"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class ListRepositoriesOperation:
    """Read the first page of a Bitbucket workspace's repositories."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Bitbucket client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_REPOSITORIES_DEFINITION

    async def invoke(self, call: Call, input: ListRepositoriesInput) -> QueryAttempt[RepositoryPage]:
        """Validate the workspace, read once, then select a branch or safe retry."""
        operation = LIST_REPOSITORIES_OPERATION_ID
        if not isinstance(input, ListRepositoriesInput) or not is_valid_path_segment(input.workspace):
            return _failed(
                operation,
                DEFECT,
                RepositoryPage(),
                FailureKind.VALIDATION,
                "workspace must be a path segment",
            )
        path = "/repositories/" + quote(input.workspace, safe="")
        return await self.client.execute_read(
            call, operation, path, {}, RepositoryPage(), LISTED, _decode_repository_page
        )


class ListPullRequestsOperation:
    """Read the first page of a Bitbucket repository's pull requests."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Bitbucket client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_PULL_REQUESTS_DEFINITION

    async def invoke(self, call: Call, input: ListPullRequestsInput) -> QueryAttempt[PullRequestPage]:
        """Validate the workspace and repository, read once, then select a branch or safe retry."""
        operation = LIST_PULL_REQUESTS_OPERATION_ID
        if not isinstance(input, ListPullRequestsInput) or not is_valid_path_segment(input.workspace):
            return _failed(
                operation,
                DEFECT,
                PullRequestPage(),
                FailureKind.VALIDATION,
                "workspace must be a path segment",
            )
        if not is_valid_path_segment(input.repository):
            return _failed(
                operation,
                DEFECT,
                PullRequestPage(),
                FailureKind.VALIDATION,
                "repository must be a path segment",
            )
        path = (
            "/repositories/"
            + quote(input.workspace, safe="")
            + "/"
            + quote(input.repository, safe="")
            + "/pullrequests"
        )
        return await self.client.execute_read(
            call, operation, path, {}, PullRequestPage(), LISTED, _decode_pull_request_page
        )


def is_valid_path_segment(value: object) -> bool:
    """Accept one non-dot path segment without separators or control characters."""
    return (
        isinstance(value, str)
        and value not in ("", ".", "..")
        and not any(character in "/?#" for character in value)
        and all(ord(character) >= 32 for character in value)
    )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _decode_repository_page(document: Any) -> RepositoryPage:
    document = _object(document)
    return RepositoryPage(
        tuple(
            Repository(
                _string(item, "uuid"),
                _string(item, "name"),
                _string(item, "full_name"),
                _boolean(item, "is_private"),
            )
            for item in map(_object, _values(document))
        ),
        _string(document, "next"),
        _integer(document, "page"),
        _integer(document, "pagelen"),
    )


def _decode_pull_request_page(document: Any) -> PullRequestPage:
    document = _object(document)
    return PullRequestPage(
        tuple(
            PullRequest(_integer(item, "id"), _string(item, "title"), _string(item, "state"))
            for item in map(_object, _values(document))
        ),
        _string(document, "next"),
        _integer(document, "page"),
        _integer(document, "pagelen"),
    )


def _values(document: dict[str, Any]) -> list[Any]:
    values = document.get("values")
    if not isinstance(values, list):
        raise ValueError
    return values


def _integer(document: dict[str, Any], name: str) -> int:
    value = document.get(name)
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value <= 2**63 - 1:
        raise ValueError
    return value


def _boolean(document: dict[str, Any], name: str) -> bool:
    value = document.get(name)
    if value is None:
        return False
    if not isinstance(value, bool):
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


Config.__doc__ = "Bitbucket HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Bitbucket access token, resolved anew for every provider attempt."
