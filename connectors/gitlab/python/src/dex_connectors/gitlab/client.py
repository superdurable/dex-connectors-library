# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""GitLab project, issue, and label operations with Go-compatible branch classification."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import TYPE_CHECKING, Any, TypeGuard, TypeVar
from urllib.parse import quote, urlencode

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
    GET_PROJECT_DEFINITION as GET_PROJECT_DEFINITION,
)
from ._generated.definitions import (
    GET_PROJECT_OPERATION_ID as GET_PROJECT_OPERATION_ID,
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
    UPDATE_ISSUE_LABELS_DEFINITION as UPDATE_ISSUE_LABELS_DEFINITION,
)
from ._generated.definitions import (
    UPDATE_ISSUE_LABELS_OPERATION_ID as UPDATE_ISSUE_LABELS_OPERATION_ID,
)
from ._generated.definitions import (
    UPDATED as UPDATED,
)
from .models import GetProjectInput, Issue, IssuesPage, ListIssuesInput, Project, UpdateIssueLabelsInput

if TYPE_CHECKING:
    from . import management

_DEFAULT_BASE_URL = "https://gitlab.com/api/v4"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_PATH_SEGMENT_SAFE = "$&+:=@"
_STATUS_KINDS = {
    401: FailureKind.AUTHENTICATION,
    403: FailureKind.AUTHORIZATION,
    404: FailureKind.NOT_FOUND,
    400: FailureKind.VALIDATION,
    422: FailureKind.VALIDATION,
}

Output = TypeVar("Output")


@dataclass(frozen=True, slots=True)
class _Outcome:
    """A terminal or retry attempt whose empty value the calling operation supplies."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def as_query(self, empty: Output) -> QueryAttempt[Output]:
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)

    def as_mutation(self, empty: Output) -> MutationAttempt[Output]:
        if self.is_retry:
            return MutationAttempt.retry(self.failure, self.retry_after_seconds)
        return MutationAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


@dataclass(frozen=True, slots=True)
class _Success:
    """A decoded happy-branch value."""

    value: Any


@dataclass(frozen=True, slots=True)
class _Exchange:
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
    ) -> None:
        if config is None:
            raise ValueError("GitLab configuration is required")
        if credentials is None:
            raise ValueError("GitLab credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("GitLab timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def get_project(self) -> "GetProjectOperation":
        """Bind the getProject Query to this client."""
        return GetProjectOperation(self)

    def list_issues(self) -> "ListIssuesOperation":
        """Bind the listIssues Query to this client."""
        return ListIssuesOperation(self)

    def update_issue_labels(self) -> "UpdateIssueLabelsOperation":
        """Bind the updateIssueLabels Mutation to this client."""
        return UpdateIssueLabelsOperation(self)

    def create_issue(self) -> "management.CreateIssueOperation":
        """Bind the create issue operation."""
        from .management import CreateIssueOperation

        return CreateIssueOperation(self)

    def create_issue_comment(self) -> "management.CreateIssueCommentOperation":
        """Bind the create issue comment operation."""
        from .management import CreateIssueCommentOperation

        return CreateIssueCommentOperation(self)

    def get_issue(self) -> "management.GetIssueOperation":
        """Bind the get issue operation."""
        from .management import GetIssueOperation

        return GetIssueOperation(self)

    def edit_issue(self) -> "management.EditIssueOperation":
        """Bind the edit issue operation."""
        from .management import EditIssueOperation

        return EditIssueOperation(self)

    def lock_issue(self) -> "management.LockIssueOperation":
        """Bind the lock issue operation."""
        from .management import LockIssueOperation

        return LockIssueOperation(self)

    def delete_issue(self) -> "management.DeleteIssueOperation":
        """Bind the delete issue operation."""
        from .management import DeleteIssueOperation

        return DeleteIssueOperation(self)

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

    def list_repository_tree(self) -> "management.ListRepositoryTreeOperation":
        """Bind the list repository tree operation."""
        from .management import ListRepositoryTreeOperation

        return ListRepositoryTreeOperation(self)

    def list_user_projects(self) -> "management.ListUserProjectsOperation":
        """Bind the list user projects operation."""
        from .management import ListUserProjectsOperation

        return ListUserProjectsOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def execute(
        self,
        call: Call,
        operation: str,
        method: str,
        path: str,
        body: bytes | None,
        has_not_found: bool,
        decode: Callable[[Any], Any],
        *,
        content_type: str = "application/x-www-form-urlencoded",
    ) -> _Success | _Outcome:
        """Send one request and classify Query and repeat-safe update outcomes."""
        result = await self._request(call, method, path, body, content_type=content_type)
        if result.error in ("credential", "local"):
            kind = FailureKind.AUTHENTICATION if result.error == "credential" else FailureKind.LOCAL_DEFECT
            return _outcome(DEFECT, operation, kind, "connection or request is unavailable")
        if not result.status or _retryable_status(result.status):
            kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
            return _outcome(
                "", operation, kind, "GitLab request is temporarily unavailable", True, result.retry_after
            )
        is_write = method == "PUT"
        if result.status != 200:
            if is_write and not _definite_refusal(result):
                return _outcome(
                    "", operation, FailureKind.AVAILABILITY, "GitLab write outcome is unknown", True
                )
            branch = NOT_FOUND if result.status == 404 and has_not_found else PROVIDER_REJECTED
            kind = _STATUS_KINDS.get(result.status, FailureKind.PROVIDER_REJECTION)
            return _outcome(branch, operation, kind, f"GitLab returned HTTP {result.status}")
        if result.error == "too_large":
            return _outcome(
                "" if is_write else INVALID_RESPONSE,
                operation,
                FailureKind.RESPONSE_TOO_LARGE,
                "response exceeded the configured limit",
                is_retry=is_write,
            )
        if result.error:
            return _outcome(
                "", operation, FailureKind.AVAILABILITY, "response was interrupted", is_retry=True
            )
        try:
            return _Success(decode(json.loads(result.body)))
        except (ValueError, TypeError):
            return _outcome(
                "" if is_write else INVALID_RESPONSE,
                operation,
                FailureKind.PROTOCOL,
                "response was malformed",
                is_retry=is_write,
            )

    async def _credential(self, call: Call) -> tuple[str, str]:
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            return "", "credential" if _is_terminal_credential_error(error) else "unreadable"
        try:
            token = credentials.access_token.reveal()
        except AttributeError:
            token = ""
        if not isinstance(token, str) or not is_header_safe_credential(token):
            return "", "credential"
        return token, ""

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        body: bytes | None = None,
        *,
        content_type: str = "application/x-www-form-urlencoded",
        token: str | None = None,
    ) -> _Exchange:
        if token is None:
            token, credential_error = await self._credential(call)
            if credential_error:
                return _Exchange(error=credential_error)
        headers = {"PRIVATE-TOKEN": token, "Accept": "application/json"}
        if body is not None:
            headers["Content-Type"] = content_type
        try:
            request = self.http_client.build_request(
                method, self.base_url + path, content=body, headers=headers
            )
        except (httpx.HTTPError, ValueError):
            return _Exchange(error="local")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                response_body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(response.status_code, response_body, retry_after)
        finally:
            await response.aclose()


class GetProjectOperation:
    """Read one GitLab project by numeric ID or namespace path."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("GitLab client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_PROJECT_DEFINITION

    async def invoke(self, call: Call, input: GetProjectInput) -> QueryAttempt[Project]:
        """Validate the project, read once, then select a branch or safe retry."""
        operation = GET_PROJECT_OPERATION_ID
        if not isinstance(input, GetProjectInput) or not _is_nonblank(input.project_id):
            return _query_failed(operation, Project(), "projectId is required")
        result = await self.client.execute(
            call, operation, "GET", _project_path(input.project_id), None, True, _decode_project
        )
        if isinstance(result, _Outcome):
            return result.as_query(Project())
        return QueryAttempt.branch_result(FOUND, result.value, Receipt())


class ListIssuesOperation:
    """List the first page of issues for a GitLab project."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("GitLab client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_ISSUES_DEFINITION

    async def invoke(self, call: Call, input: ListIssuesInput) -> QueryAttempt[IssuesPage]:
        """Validate the project, list once, then select a branch or safe retry."""
        operation = LIST_ISSUES_OPERATION_ID
        if not isinstance(input, ListIssuesInput) or not _is_nonblank(input.project_id):
            return _query_failed(operation, IssuesPage(), "projectId is required")
        result = await self.client.execute(
            call, operation, "GET", _project_path(input.project_id) + "/issues", None, True, _decode_issues
        )
        if isinstance(result, _Outcome):
            return result.as_query(IssuesPage())
        return QueryAttempt.branch_result(LISTED, result.value, Receipt())


class UpdateIssueLabelsOperation:
    """Replace one issue's complete label set; repeating the request is safe."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("GitLab client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return UPDATE_ISSUE_LABELS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateIssueLabelsInput) -> IdempotencyKey:
        """Use the stable call ID; this operation sets an absolute state."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateIssueLabelsInput) -> MutationAttempt[Issue]:
        """Validate, replace the labels once, then select a branch or safe retry."""
        operation = UPDATE_ISSUE_LABELS_OPERATION_ID
        message = _label_update_validation_message(input)
        if message:
            return MutationAttempt.branch_result(
                DEFECT, Issue(), Receipt(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, operation, message)
            )
        body = urlencode({"labels": ",".join(input.labels)}).encode()
        path = f"{_project_path(input.project_id)}/issues/{input.issue_iid}"
        result = await self.client.execute(call, operation, "PUT", path, body, True, _decode_updated_issue)
        if isinstance(result, _Outcome):
            return result.as_mutation(Issue())
        return MutationAttempt.branch_result(UPDATED, result.value, Receipt())


def _label_update_validation_message(input: UpdateIssueLabelsInput) -> str:
    if (
        not isinstance(input, UpdateIssueLabelsInput)
        or not _is_nonblank(input.project_id)
        or type(input.issue_iid) is not int
        or input.issue_iid <= 0
    ):
        return "projectId and positive issueIid are required"
    if any(not _is_nonblank(label) or "," in label for label in input.labels):
        return "labels must be nonblank and cannot contain commas"
    return ""


def _project_path(project_id: str) -> str:
    return "/projects/" + quote(project_id, safe=_PATH_SEGMENT_SAFE)


def _is_nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _decode_project(document: Any) -> Project:
    document = _object(document)
    project_id = _optional(document, "id", 0)
    fields = tuple(_optional(document, name, "") for name in ("name", "path_with_namespace", "web_url"))
    if not _go_integer(project_id) or project_id <= 0 or not all(isinstance(value, str) for value in fields):
        raise ValueError
    return Project(project_id, *fields)


def _decode_issues(document: Any) -> IssuesPage:
    if not isinstance(document, list):
        raise ValueError
    return IssuesPage(tuple(_decode_issue(issue) for issue in document))


def _decode_updated_issue(document: Any) -> Issue:
    issue = _decode_issue(document)
    if issue.id <= 0 or issue.iid <= 0:
        raise ValueError
    return issue


def _decode_issue(document: Any) -> Issue:
    document = _object(document)
    issue_id = _optional(document, "id", 0)
    issue_iid = _optional(document, "iid", 0)
    title = _optional(document, "title", "")
    labels = _optional(document, "labels", [])
    web_url = _optional(document, "web_url", "")
    if (
        not _go_integer(issue_id)
        or not _go_integer(issue_iid)
        or not isinstance(title, str)
        or not isinstance(web_url, str)
        or not isinstance(labels, list)
    ):
        raise ValueError
    return Issue(issue_id, issue_iid, title, tuple(_label(label) for label in labels), web_url)


def _go_integer(value: object) -> TypeGuard[int]:
    return type(value) is int and -(1 << 63) <= value <= (1 << 63) - 1


def _label(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


def _object(value: Any) -> dict[str, Any]:
    """Return a JSON object, treating null like Go's zero struct."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError
    return value


def _optional(document: dict[str, Any], name: str, default: Any) -> Any:
    """Return a JSON field, treating absent or null like Go's zero value."""
    value = document.get(name)
    return default if value is None else value


def _query_failed(operation: str, value: Output, message: str) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        DEFECT, value, Receipt(), Failure(FailureKind.VALIDATION, CONNECTOR_ID, operation, message)
    )


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _retryable_status(status: int) -> bool:
    return status in (408, 409, 429) or status >= 500


def _definite_refusal(result: _Exchange) -> bool:
    if result.status not in _DEFINITE_REFUSAL_STATUSES or result.error:
        return False
    try:
        fields = _object(json.loads(result.body))
    except (ValueError, TypeError):
        return False
    return all(fields.get(name) is None for name in ("id", "iid", "tag_name")) and fields.get(
        "message"
    ) not in (None, "")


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


def _outcome(
    branch: str,
    operation: str,
    kind: FailureKind,
    message: str,
    is_retry: bool = False,
    retry_after_seconds: float = 0,
) -> _Outcome:
    return _Outcome(branch, Failure(kind, CONNECTOR_ID, operation, message), is_retry, retry_after_seconds)


Config.__doc__ = "GitLab HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = (
    "GitLab personal, project, or group access token, resolved anew for every provider attempt."
)
