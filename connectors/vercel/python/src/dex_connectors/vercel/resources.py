# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Vercel project, domain, and deployment resource operations."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Generic, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import (
    ADD_PROJECT_DOMAIN_DEFINITION,
    CANCEL_DEPLOYMENT_DEFINITION,
    CREATE_PROJECT_DEFINITION,
    DELETE_DEPLOYMENT_DEFINITION,
    DELETE_PROJECT_DEFINITION,
    GET_PROJECT_DEFINITION,
    GET_PROJECT_DOMAIN_DEFINITION,
    LIST_PROJECT_DOMAINS_DEFINITION,
    LIST_PROJECTS_DEFINITION,
    REMOVE_PROJECT_DOMAIN_DEFINITION,
    UPDATE_PROJECT_DEFINITION,
    UPDATE_PROJECT_DOMAIN_DEFINITION,
    VERIFY_PROJECT_DOMAIN_DEFINITION,
)
from .client import Client, _decode_identified_deployment, _Exchange, _object, _string, _team_query
from .models import (
    CancelDeploymentInput,
    CreateProjectInput,
    DeletedDeployment,
    DeleteDeploymentInput,
    DeletedProject,
    DeleteProjectInput,
    Deployment,
    GetProjectInput,
    ListProjectDomainsInput,
    ListProjectsInput,
    Project,
    ProjectDomain,
    ProjectDomainInput,
    ProjectDomainsPage,
    ProjectDomainsPagePagination,
    ProjectsPage,
    ProjectsPagePagination,
    RemovedProjectDomain,
    UpdateProjectDomainInput,
    UpdateProjectInput,
)

Input = TypeVar("Input")
Output = TypeVar("Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


@dataclass(frozen=True, slots=True)
class _Request:
    method: str
    path: str
    payload: dict[str, str] | None = None


class _ResourceQuery(Generic[Input, Output]):
    _definition: QueryDefinition
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Request]
    _decode: Callable[[Any], Output]
    _success: str
    _not_found = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Vercel client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Validate the selected resource and classify one provider response."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            request = self._request(input)
        except ValueError:
            return QueryAttempt.branch_result(
                "defect", empty, Receipt(), _failure(operation, FailureKind.VALIDATION)
            )
        return await self._client.execute_query(
            call,
            operation,
            request.path,
            empty,
            self._success,
            self._not_found,
            self._decode,
        )


class _ResourceMutation(Generic[Input, Output]):
    _definition: MutationDefinition
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Request]
    _decode: Callable[[Any, Input], Output]
    _success: str
    _not_found = False
    _limited = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Vercel client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract and retry policy."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Return the stable Dex receipt identity."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate and execute one resource mutation."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            request = self._request(input)
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.VALIDATION)
        try:
            body = (
                None
                if request.payload is None
                else json.dumps(request.payload, separators=(",", ":")).encode()
            )
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        if self._limited:
            return await self._create(call, operation, request, body, input, empty)
        response = await self._client._request(call, request.method, request.path, body)
        if response.local_failure:
            return _branch(operation, "defect", empty, response.local_failure)
        if response.error == "request":
            return _retry(operation, FailureKind.TRANSPORT)
        status = response.status
        if status in (408, 409, 429) or status >= 500:
            return _retry(
                operation,
                FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                response.retry_after,
            )
        deleting = request.method == "DELETE"
        if status != 200 and not (deleting and status == 204):
            if response.error or not _definite_refusal(response):
                return _retry(operation, FailureKind.AVAILABILITY)
            if status == 404 and self._not_found:
                return _branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
            return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        if deleting:
            if status == 200 and not _confirmed_deletion(response):
                return _retry(operation, FailureKind.PROTOCOL)
            return MutationAttempt.branch_result(self._success, self._decode(None, input), Receipt())
        if response.error:
            return _retry(
                operation,
                FailureKind.RESPONSE_TOO_LARGE if response.error == "too_large" else FailureKind.TRANSPORT,
            )
        try:
            result = self._decode(json.loads(response.body), input)
        except (ValueError, TypeError):
            return _retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result(self._success, result, Receipt())

    async def _create(
        self, call: Call, operation: str, request: _Request, body: bytes | None, input: Input, empty: Output
    ) -> MutationAttempt[Output]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _retry(operation, FailureKind.AVAILABILITY)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.TRANSPORT), Receipt())

        async def send(deadline: datetime) -> _Exchange:
            return await self._client._request(call, request.method, request.path, body, deadline)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _retry(operation, FailureKind.AVAILABILITY)
        except TimeoutError:
            return _retry(operation, FailureKind.TRANSPORT)
        prior = decision.prior_send_upper_bound
        if response.local_failure:
            # After dispatch the fence cannot mark this attempt as not sent.
            return _retry(operation, response.local_failure if prior else FailureKind.AVAILABILITY)
        status = response.status
        if not status:
            return _retry(operation, FailureKind.TRANSPORT)
        if status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return _retry(operation, FailureKind.AVAILABILITY)
            return _retry(
                operation,
                FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                response.retry_after,
            )
        if response.error or status == 408 or status >= 500:
            return _retry(operation, FailureKind.AVAILABILITY)
        if status not in (200, 201):
            if prior or not _definite_refusal(response):
                return _retry(operation, FailureKind.AVAILABILITY)
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return _retry(operation, FailureKind.AVAILABILITY)
            return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        try:
            value = self._decode(json.loads(response.body), input)
        except (ValueError, TypeError):
            return _retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result(self._success, value, Receipt())


def _confirmed_deletion(response: _Exchange) -> bool:
    if response.error:
        return False
    try:
        document = _object(json.loads(response.body))
    except ValueError:
        return False
    return (
        "error" not in document
        and document.get("success", True) is True
        and document.get("deleted") is not False
        and document.get("removed") is not False
    )


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    try:
        document = _object(json.loads(response.body))
        if any(key in document for key in ("id", "project", "domain")):
            return False
        error = _object(document.get("error"))
        code, message = _string(error, "code"), _string(error, "message")
        return bool(code or message)
    except ValueError:
        return False


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "vercel", operation, "Vercel " + kind.value.lower().replace("_", " "))


def _branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _retry(operation: str, kind: FailureKind, after: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), after)


def _team(team: str) -> str:
    if team and (not team.startswith("team_") or len(team) <= 5 or any(c in team for c in "/?# ")):
        raise ValueError("invalid team ID")
    return _team_query(team)


def _project_identifier(value: str) -> str:
    if not value or len(value.encode()) > 128 or any(c in value for c in "/?# "):
        raise ValueError("invalid project identifier")
    return value


def _deployment_identifier(value: str) -> str:
    if not value.startswith("dpl_") or len(value) <= 4:
        raise ValueError("invalid deployment ID")
    return _project_identifier(value)


def _escape(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _projects_path(identity: str) -> str:
    return "/v9/projects/" + _escape(_project_identifier(identity))


def _domains_path(identity: str) -> str:
    return _projects_path(identity) + "/domains"


def _domain(value: str) -> str:
    if "." not in value or len(value.encode()) > 253 or any(c in value for c in "/?# "):
        raise ValueError("invalid domain")
    return value


def _domain_path(identity: str, domain: str) -> str:
    return _domains_path(identity) + "/" + _escape(_domain(domain))


def _request_domain_update(input: UpdateProjectDomainInput) -> _Request:
    if (
        not input.git_branch
        or len(input.git_branch.encode()) > 128
        or any(c in input.git_branch for c in "?# ")
    ):
        raise ValueError("invalid Git branch")
    return _Request(
        "PATCH",
        _domain_path(input.project_id, input.domain) + _team(input.team_id),
        {"gitBranch": input.git_branch},
    )


def _project(value: Any) -> Project:
    document = _object(value)
    identity, name = _string(document, "id"), _string(document, "name")
    if not identity or not name:
        raise ValueError("project identity is missing")
    return Project(identity, name, _string(document, "framework"))


def _named_project(value: Any, input: CreateProjectInput | UpdateProjectInput) -> Project:
    project = _project(value)
    if project.name != input.name:
        raise ValueError("project name differs")
    return project


def _project_domain(value: Any) -> ProjectDomain:
    document = _object(value)
    name, project_id = _string(document, "name"), _string(document, "projectId")
    verified = document.get("verified")
    if not name or not project_id or (verified is not None and type(verified) is not bool):
        raise ValueError("domain identity is missing or invalid")
    return ProjectDomain(name, project_id, _string(document, "gitBranch"), bool(verified))


def _named_domain(value: Any, input: ProjectDomainInput) -> ProjectDomain:
    domain = _project_domain(value)
    if domain.name != input.domain:
        raise ValueError("domain name differs")
    return domain


def _branch_domain(value: Any, input: UpdateProjectDomainInput) -> ProjectDomain:
    domain = _project_domain(value)
    if domain.git_branch != input.git_branch:
        raise ValueError("domain Git branch differs")
    return domain


def _page(value: Any, key: str) -> tuple[list[Any], int | None]:
    document = _object(value)
    entries = document.get(key)
    if not isinstance(entries, list):
        raise ValueError("expected a resource list")
    pagination = document.get("pagination")
    next_cursor = _object({} if pagination is None else pagination).get("next")
    if next_cursor is not None and (type(next_cursor) is not int or not -(2**63) <= next_cursor < 2**63):
        raise ValueError("invalid pagination cursor")
    return entries, next_cursor


def _projects(value: Any) -> ProjectsPage:
    entries, cursor = _page(value, "projects")
    return ProjectsPage(tuple(_project(entry) for entry in entries), ProjectsPagePagination(cursor))


def _domains(value: Any) -> ProjectDomainsPage:
    entries, cursor = _page(value, "domains")
    return ProjectDomainsPage(
        tuple(_project_domain(entry) for entry in entries), ProjectDomainsPagePagination(cursor)
    )


class CancelDeploymentOperation(_ResourceMutation[CancelDeploymentInput, Deployment]):
    """Cancel one pending deployment."""

    _definition = CANCEL_DEPLOYMENT_DEFINITION
    _empty = staticmethod(Deployment)
    _success = "canceled"
    _request = staticmethod(
        lambda input: _Request(
            "PATCH",
            "/v12/deployments/"
            + _escape(_deployment_identifier(input.deployment_id))
            + "/cancel"
            + _team(input.team_id),
        )
    )
    _decode = staticmethod(lambda value, _input: _decode_identified_deployment(value))
    _not_found = True


class DeleteDeploymentOperation(_ResourceMutation[DeleteDeploymentInput, DeletedDeployment]):
    """Delete one deployment."""

    _definition = DELETE_DEPLOYMENT_DEFINITION
    _empty = staticmethod(DeletedDeployment)
    _success = "deleted"
    _request = staticmethod(
        lambda input: _Request(
            "DELETE",
            "/v13/deployments/" + _escape(_deployment_identifier(input.deployment_id)) + _team(input.team_id),
        )
    )
    _decode = staticmethod(lambda _value, input: DeletedDeployment(input.deployment_id))


class ListProjectsOperation(_ResourceQuery[ListProjectsInput, ProjectsPage]):
    """Read one page of projects."""

    _definition = LIST_PROJECTS_DEFINITION
    _empty = staticmethod(ProjectsPage)
    _success = "listed"
    _request = staticmethod(lambda input: _Request("GET", "/v9/projects" + _team(input.team_id)))
    _decode = staticmethod(_projects)


class GetProjectOperation(_ResourceQuery[GetProjectInput, Project]):
    """Read a project by ID or name."""

    _definition = GET_PROJECT_DEFINITION
    _empty = staticmethod(Project)
    _success = "found"
    _request = staticmethod(
        lambda input: _Request("GET", _projects_path(input.project_id) + _team(input.team_id))
    )
    _decode = staticmethod(_project)
    _not_found = True


class CreateProjectOperation(_ResourceMutation[CreateProjectInput, Project]):
    """Create one named project."""

    _definition = CREATE_PROJECT_DEFINITION
    _empty = staticmethod(Project)
    _success = "created"
    _request = staticmethod(
        lambda input: _Request(
            "POST", "/v9/projects" + _team(input.team_id), {"name": _project_identifier(input.name)}
        )
    )
    _decode = staticmethod(_named_project)
    _limited = True


class UpdateProjectOperation(_ResourceMutation[UpdateProjectInput, Project]):
    """Replace a project name."""

    _definition = UPDATE_PROJECT_DEFINITION
    _empty = staticmethod(Project)
    _success = "updated"
    _request = staticmethod(
        lambda input: _Request(
            "PATCH",
            _projects_path(input.project_id) + _team(input.team_id),
            {"name": _project_identifier(input.name)},
        )
    )
    _decode = staticmethod(_named_project)
    _not_found = True


class DeleteProjectOperation(_ResourceMutation[DeleteProjectInput, DeletedProject]):
    """Delete one project."""

    _definition = DELETE_PROJECT_DEFINITION
    _empty = staticmethod(DeletedProject)
    _success = "deleted"
    _request = staticmethod(
        lambda input: _Request("DELETE", _projects_path(input.project_id) + _team(input.team_id))
    )
    _decode = staticmethod(lambda _value, input: DeletedProject(input.project_id))


class ListProjectDomainsOperation(_ResourceQuery[ListProjectDomainsInput, ProjectDomainsPage]):
    """Read a page of project domain assignments."""

    _definition = LIST_PROJECT_DOMAINS_DEFINITION
    _empty = staticmethod(ProjectDomainsPage)
    _success = "listed"
    _request = staticmethod(
        lambda input: _Request("GET", _domains_path(input.project_id) + _team(input.team_id))
    )
    _decode = staticmethod(_domains)
    _not_found = True


class GetProjectDomainOperation(_ResourceQuery[ProjectDomainInput, ProjectDomain]):
    """Read one project's domain assignment."""

    _definition = GET_PROJECT_DOMAIN_DEFINITION
    _empty = staticmethod(ProjectDomain)
    _success = "found"
    _request = staticmethod(
        lambda input: _Request("GET", _domain_path(input.project_id, input.domain) + _team(input.team_id))
    )
    _decode = staticmethod(_project_domain)
    _not_found = True


class AddProjectDomainOperation(_ResourceMutation[ProjectDomainInput, ProjectDomain]):
    """Assign a domain to a project."""

    _definition = ADD_PROJECT_DOMAIN_DEFINITION
    _empty = staticmethod(ProjectDomain)
    _success = "added"
    _request = staticmethod(
        lambda input: _Request(
            "POST",
            "/v10/projects/"
            + _escape(_project_identifier(input.project_id))
            + "/domains"
            + _team(input.team_id),
            {"name": _domain(input.domain)},
        )
    )
    _decode = staticmethod(_named_domain)
    _limited = True


class UpdateProjectDomainOperation(_ResourceMutation[UpdateProjectDomainInput, ProjectDomain]):
    """Replace the Git branch assigned to a domain."""

    _definition = UPDATE_PROJECT_DOMAIN_DEFINITION
    _empty = staticmethod(ProjectDomain)
    _success = "updated"
    _request = staticmethod(_request_domain_update)
    _decode = staticmethod(_branch_domain)
    _not_found = True


class RemoveProjectDomainOperation(_ResourceMutation[ProjectDomainInput, RemovedProjectDomain]):
    """Remove a domain assignment from a project."""

    _definition = REMOVE_PROJECT_DOMAIN_DEFINITION
    _empty = staticmethod(RemovedProjectDomain)
    _success = "removed"
    _request = staticmethod(
        lambda input: _Request("DELETE", _domain_path(input.project_id, input.domain) + _team(input.team_id))
    )
    _decode = staticmethod(lambda _value, input: RemovedProjectDomain(input.project_id, input.domain))


class VerifyProjectDomainOperation(_ResourceMutation[ProjectDomainInput, ProjectDomain]):
    """Verify the project domain DNS challenge."""

    _definition = VERIFY_PROJECT_DOMAIN_DEFINITION
    _empty = staticmethod(ProjectDomain)
    _success = "verified"
    _request = staticmethod(
        lambda input: _Request(
            "POST", _domain_path(input.project_id, input.domain) + "/verify" + _team(input.team_id)
        )
    )
    _decode = staticmethod(lambda value, _input: _project_domain(value))
    _not_found = True
