# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Sentry provider calls and Go-compatible branch classification."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import TYPE_CHECKING, Any, TypeVar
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
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_ISSUE_DEFINITION as GET_ISSUE_DEFINITION,
)
from ._generated.definitions import (
    GET_ISSUE_OPERATION_ID as GET_ISSUE_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_ISSUES_DEFINITION as LIST_ISSUES_DEFINITION,
)
from ._generated.definitions import (
    LIST_ISSUES_OPERATION_ID as LIST_ISSUES_OPERATION_ID,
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
from ._generated.definitions import (
    UPDATE_ISSUE_STATUS_DEFINITION as UPDATE_ISSUE_STATUS_DEFINITION,
)
from ._generated.definitions import (
    UPDATE_ISSUE_STATUS_OPERATION_ID as UPDATE_ISSUE_STATUS_OPERATION_ID,
)
from ._generated.definitions import (
    UPDATED as UPDATED,
)
from .models import GetIssueInput, Issue, IssuePage, ListIssuesInput, UpdateIssueStatusInput

ISSUE_STATUSES = ("resolved", "unresolved", "ignored")
_DEFAULT_BASE_URL = "https://sentry.io/api/0"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """Provider-neutral classification shared by the Query and Mutation helpers."""

    branch: str = ""
    kind: FailureKind | None = None
    message: str = ""
    retry_after_seconds: float = 0
    is_retry: bool = False
    content: bytes = b""


if TYPE_CHECKING:
    from . import management


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Sentry configuration is required")
        if credentials is None:
            raise ValueError("Sentry credential source is required")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Sentry timeout and max response bytes must be positive")
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_issues(self) -> "ListIssuesOperation":
        """Bind the issue search Query to this client."""
        return ListIssuesOperation(self)

    def get_issue(self) -> "GetIssueOperation":
        """Bind the issue lookup Query to this client."""
        return GetIssueOperation(self)

    def update_issue_status(self) -> "UpdateIssueStatusOperation":
        """Bind the absolute status update Mutation to this client."""
        return UpdateIssueStatusOperation(self)

    def create_team(self) -> "management.CreateTeamOperation":
        """Bind the create team operation."""
        from .management import CreateTeamOperation

        return CreateTeamOperation(self)

    def get_team(self) -> "management.GetTeamOperation":
        """Bind the get team operation."""
        from .management import GetTeamOperation

        return GetTeamOperation(self)

    def list_teams(self) -> "management.ListTeamsOperation":
        """Bind the list teams operation."""
        from .management import ListTeamsOperation

        return ListTeamsOperation(self)

    def update_team(self) -> "management.UpdateTeamOperation":
        """Bind the update team operation."""
        from .management import UpdateTeamOperation

        return UpdateTeamOperation(self)

    def delete_team(self) -> "management.DeleteTeamOperation":
        """Bind the delete team operation."""
        from .management import DeleteTeamOperation

        return DeleteTeamOperation(self)

    def create_release(self) -> "management.CreateReleaseOperation":
        """Bind the create release operation."""
        from .management import CreateReleaseOperation

        return CreateReleaseOperation(self)

    def get_release(self) -> "management.GetReleaseOperation":
        """Bind the get release operation."""
        from .management import GetReleaseOperation

        return GetReleaseOperation(self)

    def list_releases(self) -> "management.ListReleasesOperation":
        """Bind the list releases operation."""
        from .management import ListReleasesOperation

        return ListReleasesOperation(self)

    def update_release(self) -> "management.UpdateReleaseOperation":
        """Bind the update release operation."""
        from .management import UpdateReleaseOperation

        return UpdateReleaseOperation(self)

    def delete_release(self) -> "management.DeleteReleaseOperation":
        """Bind the delete release operation."""
        from .management import DeleteReleaseOperation

        return DeleteReleaseOperation(self)

    def create_project(self) -> "management.CreateProjectOperation":
        """Bind the create project operation."""
        from .management import CreateProjectOperation

        return CreateProjectOperation(self)

    def assign_issue(self) -> "management.AssignIssueOperation":
        """Bind the assign issue operation."""
        from .management import AssignIssueOperation

        return AssignIssueOperation(self)

    def delete_issue(self) -> "management.DeleteIssueOperation":
        """Bind the delete issue operation."""
        from .management import DeleteIssueOperation

        return DeleteIssueOperation(self)

    def rename_project(self) -> "management.RenameProjectOperation":
        """Bind the rename project operation."""
        from .management import RenameProjectOperation

        return RenameProjectOperation(self)

    def delete_project(self) -> "management.DeleteProjectOperation":
        """Bind the delete project operation."""
        from .management import DeleteProjectOperation

        return DeleteProjectOperation(self)

    def list_issue_events(self) -> "management.ListIssueEventsOperation":
        """Bind the list issue events operation."""
        from .management import ListIssueEventsOperation

        return ListIssueEventsOperation(self)

    def get_issue_event(self) -> "management.GetIssueEventOperation":
        """Bind the get issue event operation."""
        from .management import GetIssueEventOperation

        return GetIssueEventOperation(self)

    def list_projects(self) -> "management.ListProjectsOperation":
        """Bind the list projects operation."""
        from .management import ListProjectsOperation

        return ListProjectsOperation(self)

    def get_project(self) -> "management.GetProjectOperation":
        """Bind the get project operation."""
        from .management import GetProjectOperation

        return GetProjectOperation(self)

    def list_organizations(self) -> "management.ListOrganizationsOperation":
        """Bind the list organizations operation."""
        from .management import ListOrganizationsOperation

        return ListOrganizationsOperation(self)

    def create_organization(self) -> "management.CreateOrganizationOperation":
        """Bind the create organization operation."""
        from .management import CreateOrganizationOperation

        return CreateOrganizationOperation(self)

    def get_organization(self) -> "management.GetOrganizationOperation":
        """Bind the get organization operation."""
        from .management import GetOrganizationOperation

        return GetOrganizationOperation(self)

    def update_organization(self) -> "management.UpdateOrganizationOperation":
        """Bind the update organization operation."""
        from .management import UpdateOrganizationOperation

        return UpdateOrganizationOperation(self)

    def update_issue(self) -> "management.UpdateIssueOperation":
        """Bind the update issue operation."""
        from .management import UpdateIssueOperation

        return UpdateIssueOperation(self)

    def update_project(self) -> "management.UpdateProjectOperation":
        """Bind the update project operation."""
        from .management import UpdateProjectOperation

        return UpdateProjectOperation(self)

    def list_project_events(self) -> "management.ListProjectEventsOperation":
        """Bind the list project events operation."""
        from .management import ListProjectEventsOperation

        return ListProjectEventsOperation(self)

    def get_project_event(self) -> "management.GetProjectEventOperation":
        """Bind the get project event operation."""
        from .management import GetProjectEventOperation

        return GetProjectEventOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def exchange(
        self,
        call: Call,
        method: str,
        path: str,
        body: bytes | None,
        has_not_found_branch: bool,
        is_mutation: bool,
    ) -> _Outcome:
        """Send once and classify exactly like the Go runQuery and runMutation helpers."""
        token, problem = await self.resolve_token(call)
        if problem is not None:
            return problem
        assert token is not None
        response = await self.send_resolved(token, method, path, body)
        if isinstance(response, _Outcome):
            return response
        try:
            return await self._classify(response, method, has_not_found_branch, is_mutation)
        finally:
            await response.aclose()

    async def resolve_token(self, call: Call) -> tuple[str | None, _Outcome | None]:
        """Resolve one header-safe token immediately before a provider request."""
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if _is_terminal_credential_error(error):
                return None, _defect_outcome()
            return None, _Outcome(
                kind=FailureKind.AVAILABILITY,
                message="connection credentials could not be read, so nothing was sent",
                is_retry=True,
            )
        try:
            token = credentials.api_key.reveal()
        except AttributeError:
            token = ""
        if not isinstance(token, str) or not token.strip() or not is_header_safe_credential(token):
            return None, _defect_outcome()
        return token, None

    async def send_resolved(
        self, token: str, method: str, path: str, body: bytes | None
    ) -> httpx.Response | _Outcome:
        """Send a redirect-safe request using the token resolved for this attempt."""
        headers = {
            "Authorization": "Bearer " + token,
            "Accept": "application/json",
            "User-Agent": "superdurable-sentry/0.1",
        }
        if body is not None:
            headers["Content-Type"] = "application/json"
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, content=body, headers=headers
            )
        except (httpx.HTTPError, ValueError):
            return _defect_outcome()
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _Outcome(kind=FailureKind.AVAILABILITY, message="provider request failed", is_retry=True)
        return response

    async def _classify(
        self, response: httpx.Response, method: str, has_not_found_branch: bool, is_mutation: bool
    ) -> _Outcome:
        status = response.status_code
        retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
        if status == 429:
            return _Outcome(
                kind=FailureKind.RATE_LIMIT,
                message="provider rate limited the request",
                retry_after_seconds=retry_after,
                is_retry=True,
            )
        if status == 408 or status >= 500:
            return _Outcome(
                kind=FailureKind.AVAILABILITY,
                message="provider is temporarily unavailable",
                retry_after_seconds=retry_after,
                is_retry=True,
            )
        is_success = status in (200, 201, 202) if is_mutation else status == 200
        is_success = is_success or (method == "DELETE" and status == 204)
        if not is_success:
            if is_mutation:
                contents = b""
                if status in _DEFINITE_REFUSAL_STATUSES:
                    try:
                        contents = await read_bounded_body(response, self.max_response_bytes)
                    except (BodyTooLargeError, ProviderTransportError):
                        # An unreadable refusal cannot establish a definite outcome.
                        pass
                if not _has_refusal_detail(contents):
                    return _Outcome(
                        kind=FailureKind.AVAILABILITY,
                        message=f"provider answered HTTP {status}, so the outcome is unknown",
                        is_retry=True,
                    )
            if status == 404 and has_not_found_branch:
                return _Outcome(NOT_FOUND, FailureKind.NOT_FOUND, "provider resource was not found")
            return _Outcome(
                PROVIDER_REJECTED,
                FailureKind.PROVIDER_REJECTION,
                f"provider rejected the request with HTTP {status}",
            )
        try:
            content = await read_bounded_body(response, self.max_response_bytes)
        except BodyTooLargeError:
            if is_mutation:
                return _Outcome(
                    kind=FailureKind.RESPONSE_TOO_LARGE,
                    message="provider response exceeded the configured limit",
                    is_retry=True,
                )
            return _Outcome(
                INVALID_RESPONSE,
                FailureKind.RESPONSE_TOO_LARGE,
                "provider response exceeded the configured limit",
            )
        except ProviderTransportError:
            return _Outcome(
                kind=FailureKind.AVAILABILITY, message="provider response was interrupted", is_retry=True
            )
        return _Outcome(content=content)


class ListIssuesOperation:
    """List the first page of an organization's issues."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Sentry client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ISSUES_DEFINITION

    async def invoke(self, call: Call, input: ListIssuesInput) -> QueryAttempt[IssuePage]:
        """Validate, read once, then select a branch or safe retry."""
        operation = LIST_ISSUES_OPERATION_ID
        if (
            not isinstance(input, ListIssuesInput)
            or not _is_text(input.organization)
            or not isinstance(input.query, str)
        ):
            return _query_failure(
                operation, DEFECT, IssuePage(), FailureKind.VALIDATION, "organization slug is required"
            )
        path = "/organizations/" + _path_segment(input.organization) + "/issues/"
        if input.query:
            path += "?query=" + quote(input.query, safe="")
        outcome = await self.client.exchange(call, "GET", path, None, False, False)
        return _query_attempt(operation, outcome, IssuePage(), LISTED, _decode_issue_page)


class GetIssueOperation:
    """Read one Sentry issue by organization and ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Sentry client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: GetIssueInput) -> QueryAttempt[Issue]:
        """Validate, read once, then select a branch or safe retry."""
        operation = GET_ISSUE_OPERATION_ID
        if not isinstance(input, GetIssueInput) or not _is_text(input.organization) or not _is_text(input.id):
            return _query_failure(
                operation, DEFECT, Issue(), FailureKind.VALIDATION, "organization and issue ID are required"
            )
        outcome = await self.client.exchange(
            call, "GET", _issue_path(input.organization, input.id), None, True, False
        )
        return _query_attempt(operation, outcome, Issue(), FOUND, _decode_issue)


class UpdateIssueStatusOperation:
    """Set an issue's status; the absolute replacement makes repetition safe."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Sentry client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return UPDATE_ISSUE_STATUS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateIssueStatusInput) -> IdempotencyKey:
        """Use the stable call ID; Sentry receives no key because the update is absolute."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateIssueStatusInput) -> MutationAttempt[Issue]:
        """Validate, send one PUT, then select a branch or safe retry."""
        operation = UPDATE_ISSUE_STATUS_OPERATION_ID
        if (
            not isinstance(input, UpdateIssueStatusInput)
            or not _is_text(input.organization)
            or not _is_text(input.id)
        ):
            return _mutation_failure(
                operation, DEFECT, Issue(), FailureKind.VALIDATION, "organization and issue ID are required"
            )
        if input.status not in ISSUE_STATUSES:
            return _mutation_failure(
                operation,
                DEFECT,
                Issue(),
                FailureKind.VALIDATION,
                "status must be resolved, unresolved, or ignored",
            )
        body = json.dumps({"status": input.status}).encode()
        outcome = await self.client.exchange(
            call, "PUT", _issue_path(input.organization, input.id), body, True, True
        )
        if outcome.is_retry:
            return MutationAttempt.retry(_failure(operation, outcome), outcome.retry_after_seconds)
        if outcome.branch:
            return MutationAttempt.branch_result(
                outcome.branch, Issue(), Receipt(), _failure(operation, outcome)
            )
        try:
            issue = _decode_issue(_decode_object(outcome.content))
        except (ValueError, TypeError, UnicodeDecodeError):
            # Repeating the absolute update is safe, so a malformed answer retries.
            message = "provider response is incomplete or malformed"
            return MutationAttempt.retry(Failure(FailureKind.PROTOCOL, CONNECTOR_ID, operation, message))
        return MutationAttempt.branch_result(UPDATED, issue, Receipt())


def _query_attempt(
    operation: str, outcome: _Outcome, empty: Output, success: str, decode: Callable[[Any], Output]
) -> QueryAttempt[Output]:
    if outcome.is_retry:
        return QueryAttempt.retry(_failure(operation, outcome), outcome.retry_after_seconds)
    if outcome.branch:
        return QueryAttempt.branch_result(outcome.branch, empty, Receipt(), _failure(operation, outcome))
    try:
        value = decode(json.loads(outcome.content))
    except (ValueError, TypeError, UnicodeDecodeError):
        return _query_failure(
            operation,
            INVALID_RESPONSE,
            empty,
            FailureKind.PROTOCOL,
            "provider response is incomplete or malformed",
        )
    return QueryAttempt.branch_result(success, value, Receipt())


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _has_refusal_detail(contents: bytes) -> bool:
    try:
        document = _decode_object(contents)
        return bool(_string(document, "detail")) and not _string(document, "id")
    except (ValueError, TypeError):
        return False


def _is_terminal_credential_error(error: BaseException) -> bool:
    """Report a credential resolution failure that no retry fixes; every other error is transient."""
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


def _defect_outcome() -> _Outcome:
    return _Outcome(DEFECT, FailureKind.AUTHENTICATION, "connection credentials or request are invalid")


def _failure(operation: str, outcome: _Outcome) -> Failure:
    return Failure(outcome.kind or FailureKind.LOCAL_DEFECT, CONNECTOR_ID, operation, outcome.message)


def _query_failure(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _mutation_failure(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _is_text(value: object) -> bool:
    return isinstance(value, str) and value != ""


def _path_segment(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _issue_path(organization: str, issue_id: str) -> str:
    return "/organizations/" + _path_segment(organization) + "/issues/" + _path_segment(issue_id) + "/"


def _decode_object(content: bytes) -> dict[str, Any]:
    document = json.loads(content)
    if not isinstance(document, dict):
        raise ValueError
    return document


def _decode_issue_page(document: Any) -> IssuePage:
    if not isinstance(document, list):
        raise ValueError
    return IssuePage(tuple(_decode_issue_fields(issue) for issue in document))


def _decode_issue(document: Any) -> Issue:
    issue = _decode_issue_fields(document)
    if not issue.id:
        raise ValueError
    return issue


def _decode_issue_fields(document: Any) -> Issue:
    if document is None:
        return Issue()
    if not isinstance(document, dict):
        raise ValueError
    return Issue(
        _string(document, "id"),
        _string(document, "shortId"),
        _string(document, "title"),
        _string(document, "status"),
    )


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        for key, candidate in document.items():
            if key.casefold() == name.casefold():
                value = candidate
                break
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "Sentry HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Sentry auth token, resolved anew for every provider attempt."
