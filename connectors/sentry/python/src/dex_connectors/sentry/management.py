# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Sentry issue, project, organization, team, event, and release operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode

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
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    parse_retry_after,
    read_bounded_body,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from ._generated import models
from .client import (
    _DEFINITE_REFUSAL_STATUSES,
    Client,
    _decode_issue,
    _failure,
    _has_refusal_detail,
    _issue_path,
    _mutation_failure,
    _Outcome,
    _path_segment,
    _query_attempt,
    _query_failure,
    _string,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Document = dict[str, Any]


class _Operation(Generic[_Input, _Output]):
    operation: str
    empty: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Sentry client is required")
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _defect(self) -> QueryAttempt[_Output]:
        return _query_failure(self.operation, "defect", self.empty(), FailureKind.VALIDATION, "invalid input")

    async def _read(
        self, call: Call, path: str, branch: str, decode: Callable[[Any], _Output]
    ) -> QueryAttempt[_Output]:
        outcome = await self.client.exchange(call, "GET", path, None, branch == "found", False)
        return _query_attempt(self.operation, outcome, self.empty(), branch, decode)


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Correlate Dex retries without a Sentry idempotency header."""
        return IdempotencyKey(call_id)

    def _defect(self) -> MutationAttempt[_Output]:
        return _mutation_failure(
            self.operation, "defect", self.empty(), FailureKind.VALIDATION, "invalid input"
        )

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        branch: str,
        decode: Callable[[bytes], _Output],
        fields: _Document | None = None,
    ) -> MutationAttempt[_Output]:
        outcome = await self.client.exchange(call, method, path, _json_body(fields), True, True)
        if outcome.is_retry:
            return MutationAttempt.retry(_failure(self.operation, outcome), outcome.retry_after_seconds)
        if outcome.branch:
            return MutationAttempt.branch_result(
                outcome.branch, self.empty(), Receipt(), _failure(self.operation, outcome)
            )
        try:
            value = decode(outcome.content)
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "provider response is incomplete or malformed")
        return MutationAttempt.branch_result(branch, value, Receipt())

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(Failure(kind, "sentry", self.operation, message), delay)


class _Limited(_Mutation[_Input, _Output]):
    async def _create(
        self,
        call: Call,
        path: str,
        fields: _Document,
        decode: Callable[[Any], _Output],
        lookup: str,
        matches: Callable[[_Output], bool],
        lookup_decode: Callable[[Any], _Output] | None = None,
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return _mutation_failure(
                self.operation,
                "defect",
                self.empty(),
                FailureKind.LOCAL_DEFECT,
                "dispatch fence is unavailable",
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "create checkpoint cannot be trusted")
        if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            state = await self._lookup(call, lookup, lookup_decode or decode, matches)
            if state == "retry":
                return self._retry(FailureKind.AVAILABILITY, "provider read-back is temporarily unavailable")
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return self._uncertain()
        prior = decision.prior_send_upper_bound or 0
        token, problem = await self.client.resolve_token(call)
        if problem is not None:
            if prior:
                return self._retry(FailureKind.AVAILABILITY, "connection unavailable after a possible create")
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "no-send checkpoint unavailable")
            return _mutation_failure(
                self.operation,
                "defect",
                self.empty(),
                FailureKind.AUTHENTICATION,
                "connection credentials or request are invalid",
            )
        assert token is not None
        request_token = token

        async def send(_: datetime) -> tuple[int, bytes, float, bool]:
            response = await self.client.send_resolved(request_token, "POST", path, _json_body(fields))
            if isinstance(response, _Outcome):
                return 0, b"", 0, False
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                return status, await read_bounded_body(response, self.client.max_response_bytes), delay, True
            except (BodyTooLargeError, ProviderTransportError):
                return status, b"", delay, False
            finally:
                await response.aclose()

        try:
            status, content, delay, is_readable = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "create dispatch did not start")
        except TimeoutError:
            status, content, delay, is_readable = 0, b"", 0, False
        if status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
            return self._retry(
                FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY,
                "provider did not process create",
                delay,
            )
        if is_readable:
            if status in (200, 201):
                try:
                    return MutationAttempt.branch_result("created", decode(json.loads(content)), Receipt())
                except (ValueError, TypeError, RecursionError):
                    delay = 0
            elif not prior and status in _DEFINITE_REFUSAL_STATUSES and _has_refusal_detail(content):
                if not await _record_resend(fence):
                    return self._retry(FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
                return _mutation_failure(
                    self.operation,
                    "providerRejected",
                    self.empty(),
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected the request with HTTP {status}",
                )
            elif not (status == 408 or status >= 500):
                delay = 0
        if prior + 1 < call.max_sends:
            return self._retry(FailureKind.AVAILABILITY, "create outcome is unknown", delay)
        if await self._lookup(call, lookup, lookup_decode or decode, matches) == "retry":
            return self._retry(FailureKind.AVAILABILITY, "provider read-back is unavailable", delay)
        return self._uncertain()

    async def _lookup(
        self,
        call: Call,
        path: str,
        decode: Callable[[Any], _Output],
        matches: Callable[[_Output], bool],
    ) -> str:
        result = await self.client.exchange(call, "GET", path, None, True, False)
        if result.branch == "notFound":
            return "absent"
        if result.is_retry or result.branch:
            return "retry"
        try:
            return "matched" if matches(decode(json.loads(result.content))) else "conflicted"
        except (ValueError, TypeError, RecursionError):
            return "retry"

    def _uncertain(self) -> MutationAttempt[_Output]:
        return MutationAttempt.uncertain(
            self.empty(),
            Failure(
                FailureKind.TRANSPORT,
                "sentry",
                self.operation,
                "send cap reached without a request-unique confirmation",
            ),
            Receipt(),
        )


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _json_body(fields: _Document | None) -> bytes | None:
    return json.dumps(fields, separators=(",", ":")).encode() if fields is not None else None


def _record(value: Any) -> _Document:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("invalid Sentry resource")
    return value


def _event(value: Any, require_id: bool = False) -> models.IssueEvent:
    row = _record(value)
    resource = models.IssueEvent(_string(row, "id"), _string(row, "title"), _string(row, "message"))
    if require_id and not resource.id:
        raise ValueError("event ID is missing")
    return resource


def _project(value: Any, required: int = 0) -> models.Project:
    row = _record(value)
    fields = (_string(row, "id"), _string(row, "slug"), _string(row, "name"))
    if not all(fields[:required]):
        raise ValueError("project identity is missing")
    return models.Project(*fields)


def _organization(value: Any, slug: str = "") -> models.Organization:
    row = _record(value)
    result = models.Organization(_string(row, "id"), _string(row, "slug"), _string(row, "name"))
    if slug and (result.slug != slug or not _valid(result.id, result.name)):
        raise ValueError("organization identity is missing")
    return result


def _team(value: Any, slug: str = "") -> models.Team:
    row = _record(value)
    result = models.Team(_string(row, "id"), _string(row, "slug"), _string(row, "name"))
    if not _valid(result.id, result.slug, result.name) or (slug and result.slug != slug):
        raise ValueError("team identity is missing")
    return result


def _release(value: Any, version: str = "") -> models.Release:
    row = _record(value)
    identity = _string(row, "version")
    if not identity.strip() or (version and identity != version):
        raise ValueError("release version is missing")
    projects = _list(
        row.get("projects"), lambda item: models.ReleaseProject(_string(_record(item), "slug")), nullable=True
    )
    return models.Release(
        identity, _string(row, "status"), _string(row, "ref"), _string(row, "url"), projects
    )


def _list(value: Any, decode: Callable[[Any], _Output], *, nullable: bool = False) -> tuple[_Output, ...]:
    if nullable and value is None:
        return ()
    if not isinstance(value, list):
        raise ValueError("expected Sentry resource list")
    return tuple(decode(item) for item in value)


def _valid(*segments: str) -> bool:
    return all(segment.strip() for segment in segments)


def _path(*segments: str) -> str:
    return "/" + "/".join(_path_segment(segment) for segment in segments) + "/"


def _page_path(path: str, **filters: str) -> str:
    parameters = urlencode(sorted((name, value) for name, value in filters.items() if value))
    return path + "?" + parameters if parameters else path


def _replacement(**fields: Any) -> _Document:
    return {name: value for name, value in fields.items() if value is not None}


def _deleted(body: bytes, result: _Output) -> _Output:
    if body:
        raise ValueError("Sentry returned unexpected deletion content")
    return result


class CreateTeamOperation(_Limited[models.CreateTeamInput, models.Team]):
    """Create a named team with an explicit slug in an organization."""

    operation = "createTeam"
    contract = defs.CREATE_TEAM_DEFINITION
    empty = models.Team

    async def invoke(self, call: Call, input: models.CreateTeamInput) -> MutationAttempt[models.Team]:
        """Execute the create team operation inside a Dex Step."""
        if not (_valid(input.organization, input.slug, input.name)):
            return self._defect()
        return await self._create(
            call,
            _path("organizations", input.organization, "teams"),
            {"slug": input.slug, "name": input.name},
            lambda value: _team(value, input.slug),
            _path("teams", input.organization, input.slug),
            lambda team: team.name == input.name,
        )


class GetTeamOperation(_Query[models.GetTeamInput, models.Team]):
    """Retrieve a team by organization and slug."""

    operation = "getTeam"
    contract = defs.GET_TEAM_DEFINITION
    empty = models.Team

    async def invoke(self, call: Call, input: models.GetTeamInput) -> QueryAttempt[models.Team]:
        """Execute the get team operation inside a Dex Step."""
        if not (_valid(input.organization, input.slug)):
            return self._defect()
        return await self._read(
            call,
            _path("teams", input.organization, input.slug),
            "found",
            lambda value: _team(value, input.slug),
        )


class ListTeamsOperation(_Query[models.ListTeamsInput, models.TeamPage]):
    """List an organization's teams with cursor and search query."""

    operation = "listTeams"
    contract = defs.LIST_TEAMS_DEFINITION
    empty = models.TeamPage

    async def invoke(self, call: Call, input: models.ListTeamsInput) -> QueryAttempt[models.TeamPage]:
        """Execute the list teams operation inside a Dex Step."""
        if not (_valid(input.organization)):
            return self._defect()
        path = _page_path(
            _path("organizations", input.organization, "teams"), cursor=input.cursor, query=input.query
        )
        return await self._read(
            call, path, "listed", lambda value: models.TeamPage(_list(value, _team, nullable=True))
        )


class UpdateTeamOperation(_Mutation[models.UpdateTeamInput, models.Team]):
    """Replace a team's slug and name."""

    operation = "updateTeam"
    contract = defs.UPDATE_TEAM_DEFINITION
    empty = models.Team

    async def invoke(self, call: Call, input: models.UpdateTeamInput) -> MutationAttempt[models.Team]:
        """Execute the update team operation inside a Dex Step."""
        if not (_valid(input.organization, input.slug, input.new_slug, input.name)):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _path("teams", input.organization, input.slug),
            "updated",
            lambda body: _team(json.loads(body), input.new_slug),
            {"slug": input.new_slug, "name": input.name},
        )


class DeleteTeamOperation(_Mutation[models.DeleteTeamInput, models.DeletedTeam]):
    """Schedule a team for deletion."""

    operation = "deleteTeam"
    contract = defs.DELETE_TEAM_DEFINITION
    empty = models.DeletedTeam

    async def invoke(self, call: Call, input: models.DeleteTeamInput) -> MutationAttempt[models.DeletedTeam]:
        """Execute the delete team operation inside a Dex Step."""
        if not _valid(input.organization, input.slug):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            _path("teams", input.organization, input.slug),
            "deleted",
            lambda body: _deleted(body, models.DeletedTeam(input.slug)),
        )


class CreateReleaseOperation(_Limited[models.CreateReleaseInput, models.Release]):
    """Create a versioned release for one organization project."""

    operation = "createRelease"
    contract = defs.CREATE_RELEASE_DEFINITION
    empty = models.Release

    async def invoke(self, call: Call, input: models.CreateReleaseInput) -> MutationAttempt[models.Release]:
        """Execute the create release operation inside a Dex Step."""
        if not (_valid(input.organization, input.project, input.version)):
            return self._defect()
        return await self._create(
            call,
            _path("organizations", input.organization, "releases"),
            {"version": input.version, "projects": [input.project]},
            lambda value: _release(value, input.version),
            _path("organizations", input.organization, "releases", input.version),
            lambda release: (
                release.version == input.version
                and any(project.slug == input.project for project in release.projects)
            ),
            _release,
        )


class GetReleaseOperation(_Query[models.GetReleaseInput, models.Release]):
    """Retrieve one organization release by version."""

    operation = "getRelease"
    contract = defs.GET_RELEASE_DEFINITION
    empty = models.Release

    async def invoke(self, call: Call, input: models.GetReleaseInput) -> QueryAttempt[models.Release]:
        """Execute the get release operation inside a Dex Step."""
        if not (_valid(input.organization, input.version)):
            return self._defect()
        return await self._read(
            call,
            _path("organizations", input.organization, "releases", input.version),
            "found",
            lambda value: _release(value, input.version),
        )


class ListReleasesOperation(_Query[models.ListReleasesInput, models.ReleasePage]):
    """List one organization's releases with a cursor and query filter."""

    operation = "listReleases"
    contract = defs.LIST_RELEASES_DEFINITION
    empty = models.ReleasePage

    async def invoke(self, call: Call, input: models.ListReleasesInput) -> QueryAttempt[models.ReleasePage]:
        """Execute the list releases operation inside a Dex Step."""
        if not (_valid(input.organization)):
            return self._defect()
        path = _page_path(
            _path("organizations", input.organization, "releases"), cursor=input.cursor, query=input.query
        )
        return await self._read(
            call, path, "listed", lambda value: models.ReleasePage(_list(value, _release, nullable=True))
        )


class UpdateReleaseOperation(_Mutation[models.UpdateReleaseInput, models.Release]):
    """Replace selected release metadata and status by version."""

    operation = "updateRelease"
    contract = defs.UPDATE_RELEASE_DEFINITION
    empty = models.Release

    async def invoke(self, call: Call, input: models.UpdateReleaseInput) -> MutationAttempt[models.Release]:
        """Execute the update release operation inside a Dex Step."""
        if not (_valid(input.organization, input.version) and input.status in ("open", "archived")):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _path("organizations", input.organization, "releases", input.version),
            "updated",
            lambda body: _release(json.loads(body), input.version),
            _replacement(status=input.status, ref=input.ref or None, url=input.url or None),
        )


class DeleteReleaseOperation(_Mutation[models.DeleteReleaseInput, models.DeletedRelease]):
    """Permanently delete one release by version."""

    operation = "deleteRelease"
    contract = defs.DELETE_RELEASE_DEFINITION
    empty = models.DeletedRelease

    async def invoke(
        self, call: Call, input: models.DeleteReleaseInput
    ) -> MutationAttempt[models.DeletedRelease]:
        """Execute the delete release operation inside a Dex Step."""
        if not _valid(input.organization, input.version):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            _path("organizations", input.organization, "releases", input.version),
            "deleted",
            lambda body: _deleted(body, models.DeletedRelease(input.version)),
        )


class CreateProjectOperation(_Limited[models.CreateProjectInput, models.Project]):
    """Create a project under one Sentry team with a stable slug."""

    operation = "createProject"
    contract = defs.CREATE_PROJECT_DEFINITION
    empty = models.Project

    async def invoke(self, call: Call, input: models.CreateProjectInput) -> MutationAttempt[models.Project]:
        """Execute the create project operation inside a Dex Step."""
        if not (_valid(input.organization, input.team, input.name, input.slug)):
            return self._defect()
        return await self._create(
            call,
            _path("teams", input.organization, input.team, "projects"),
            {"name": input.name, "slug": input.slug},
            lambda value: _project(value, 3),
            _path("projects", input.organization, input.slug),
            lambda project: project.slug == input.slug and project.name == input.name,
        )


class AssignIssueOperation(_Mutation[models.AssignIssueInput, models.Issue]):
    """Set an issue's assignee to a Sentry user or team."""

    operation = "assignIssue"
    contract = defs.ASSIGN_ISSUE_DEFINITION
    empty = models.Issue

    async def invoke(self, call: Call, input: models.AssignIssueInput) -> MutationAttempt[models.Issue]:
        """Execute the assign issue operation inside a Dex Step."""
        if not (_valid(input.organization, input.id, input.assigned_to)):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _issue_path(input.organization, input.id),
            "assigned",
            lambda body: _decode_issue(json.loads(body)),
            {"assignedTo": input.assigned_to},
        )


class DeleteIssueOperation(_Mutation[models.DeleteIssueInput, models.DeletedIssue]):
    """Queue a Sentry issue for deletion."""

    operation = "deleteIssue"
    contract = defs.DELETE_ISSUE_DEFINITION
    empty = models.DeletedIssue

    async def invoke(
        self, call: Call, input: models.DeleteIssueInput
    ) -> MutationAttempt[models.DeletedIssue]:
        """Execute the delete issue operation inside a Dex Step."""
        if not _valid(input.organization, input.id):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            _issue_path(input.organization, input.id),
            "deleted",
            lambda body: _deleted(body, models.DeletedIssue(input.id)),
        )


class RenameProjectOperation(_Mutation[models.RenameProjectInput, models.Project]):
    """Replace a Sentry project's display name."""

    operation = "renameProject"
    contract = defs.RENAME_PROJECT_DEFINITION
    empty = models.Project

    async def invoke(self, call: Call, input: models.RenameProjectInput) -> MutationAttempt[models.Project]:
        """Execute the rename project operation inside a Dex Step."""
        if not (_valid(input.organization, input.slug, input.name)):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _path("projects", input.organization, input.slug),
            "renamed",
            lambda body: _project(json.loads(body), 2),
            {"name": input.name},
        )


class DeleteProjectOperation(_Mutation[models.DeleteProjectInput, models.DeletedProject]):
    """Queue a Sentry project for deletion."""

    operation = "deleteProject"
    contract = defs.DELETE_PROJECT_DEFINITION
    empty = models.DeletedProject

    async def invoke(
        self, call: Call, input: models.DeleteProjectInput
    ) -> MutationAttempt[models.DeletedProject]:
        """Execute the delete project operation inside a Dex Step."""
        if not _valid(input.organization, input.slug):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            _path("projects", input.organization, input.slug),
            "deleted",
            lambda body: _deleted(body, models.DeletedProject(input.slug)),
        )


class ListIssueEventsOperation(_Query[models.ListIssueEventsInput, models.IssueEventPage]):
    """List recorded events for one issue."""

    operation = "listIssueEvents"
    contract = defs.LIST_ISSUE_EVENTS_DEFINITION
    empty = models.IssueEventPage

    async def invoke(
        self, call: Call, input: models.ListIssueEventsInput
    ) -> QueryAttempt[models.IssueEventPage]:
        """Execute the list issue events operation inside a Dex Step."""
        if not (input.organization and input.issue_id):
            return self._defect()
        path = _page_path(
            _path("organizations", input.organization, "issues", input.issue_id, "events"),
            cursor=input.cursor,
        )
        return await self._read(
            call, path, "listed", lambda value: models.IssueEventPage(_list(value, _event))
        )


class GetIssueEventOperation(_Query[models.GetIssueEventInput, models.IssueEvent]):
    """Retrieve a recorded issue event by ID or latest selector."""

    operation = "getIssueEvent"
    contract = defs.GET_ISSUE_EVENT_DEFINITION
    empty = models.IssueEvent

    async def invoke(self, call: Call, input: models.GetIssueEventInput) -> QueryAttempt[models.IssueEvent]:
        """Execute the get issue event operation inside a Dex Step."""
        if not (input.organization and input.issue_id and input.event_id):
            return self._defect()
        return await self._read(
            call,
            _path("organizations", input.organization, "issues", input.issue_id, "events", input.event_id),
            "found",
            lambda value: _event(value, True),
        )


class ListProjectsOperation(_Query[models.ListProjectsInput, models.ProjectPage]):
    """List projects in one organization."""

    operation = "listProjects"
    contract = defs.LIST_PROJECTS_DEFINITION
    empty = models.ProjectPage

    async def invoke(self, call: Call, input: models.ListProjectsInput) -> QueryAttempt[models.ProjectPage]:
        """Execute the list projects operation inside a Dex Step."""
        if not (input.organization):
            return self._defect()
        path = _page_path(
            _path("organizations", input.organization, "projects"), cursor=input.cursor, query=input.query
        )
        return await self._read(
            call, path, "listed", lambda value: models.ProjectPage(_list(value, _project))
        )


class GetProjectOperation(_Query[models.GetProjectInput, models.Project]):
    """Retrieve one organization project."""

    operation = "getProject"
    contract = defs.GET_PROJECT_DEFINITION
    empty = models.Project

    async def invoke(self, call: Call, input: models.GetProjectInput) -> QueryAttempt[models.Project]:
        """Execute the get project operation inside a Dex Step."""
        if not (input.organization and input.slug):
            return self._defect()
        return await self._read(
            call, _path("projects", input.organization, input.slug), "found", lambda value: _project(value, 2)
        )


class ListOrganizationsOperation(_Query[models.ListOrganizationsInput, models.OrganizationPage]):
    """List organizations available to the token."""

    operation = "listOrganizations"
    contract = defs.LIST_ORGANIZATIONS_DEFINITION
    empty = models.OrganizationPage

    async def invoke(
        self, call: Call, input: models.ListOrganizationsInput
    ) -> QueryAttempt[models.OrganizationPage]:
        """Execute the list organizations operation inside a Dex Step."""
        path = _page_path("/organizations/", cursor=input.cursor)
        return await self._read(
            call, path, "listed", lambda value: models.OrganizationPage(_list(value, _organization))
        )


class CreateOrganizationOperation(_Limited[models.CreateOrganizationInput, models.Organization]):
    """Create an organization owned by the token's Sentry user."""

    operation = "createOrganization"
    contract = defs.CREATE_ORGANIZATION_DEFINITION
    empty = models.Organization

    async def invoke(
        self, call: Call, input: models.CreateOrganizationInput
    ) -> MutationAttempt[models.Organization]:
        """Execute the create organization operation inside a Dex Step."""
        if not (_valid(input.slug, input.name) and input.agree_terms):
            return self._defect()
        return await self._create(
            call,
            "/organizations/",
            {"slug": input.slug, "name": input.name, "agreeTerms": input.agree_terms},
            lambda value: _organization(value, input.slug),
            _path("organizations", input.slug),
            lambda organization: organization.name == input.name,
        )


class GetOrganizationOperation(_Query[models.GetOrganizationInput, models.Organization]):
    """Retrieve one organization visible to the token."""

    operation = "getOrganization"
    contract = defs.GET_ORGANIZATION_DEFINITION
    empty = models.Organization

    async def invoke(
        self, call: Call, input: models.GetOrganizationInput
    ) -> QueryAttempt[models.Organization]:
        """Execute the get organization operation inside a Dex Step."""
        if not (_valid(input.slug)):
            return self._defect()
        return await self._read(
            call, _path("organizations", input.slug), "found", lambda value: _organization(value, input.slug)
        )


class UpdateOrganizationOperation(_Mutation[models.UpdateOrganizationInput, models.Organization]):
    """Replace an organization's slug and display name."""

    operation = "updateOrganization"
    contract = defs.UPDATE_ORGANIZATION_DEFINITION
    empty = models.Organization

    async def invoke(
        self, call: Call, input: models.UpdateOrganizationInput
    ) -> MutationAttempt[models.Organization]:
        """Execute the update organization operation inside a Dex Step."""
        if not (_valid(input.slug, input.new_slug, input.name)):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _path("organizations", input.slug),
            "updated",
            lambda body: _organization(json.loads(body), input.new_slug),
            {"slug": input.new_slug, "name": input.name},
        )


class UpdateIssueOperation(_Mutation[models.UpdateIssueInput, models.Issue]):
    """Set selected absolute Sentry issue fields."""

    operation = "updateIssue"
    contract = defs.UPDATE_ISSUE_DEFINITION
    empty = models.Issue

    async def invoke(self, call: Call, input: models.UpdateIssueInput) -> MutationAttempt[models.Issue]:
        """Execute the update issue operation inside a Dex Step."""
        fields = _replacement(
            status=input.status,
            assignedTo=input.assigned_to,
            hasSeen=input.has_seen,
            isBookmarked=input.is_bookmarked,
            isPublic=input.is_public,
            isSubscribed=input.is_subscribed,
        )
        if (
            not _valid(input.organization, input.id)
            or not fields
            or input.status
            not in (
                None,
                "resolved",
                "unresolved",
                "ignored",
                "resolvedInNextRelease",
            )
        ):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _issue_path(input.organization, input.id),
            "updated",
            lambda body: _decode_issue(json.loads(body)),
            fields,
        )


class UpdateProjectOperation(_Mutation[models.UpdateProjectInput, models.Project]):
    """Set selected absolute Sentry project fields."""

    operation = "updateProject"
    contract = defs.UPDATE_PROJECT_DEFINITION
    empty = models.Project

    async def invoke(self, call: Call, input: models.UpdateProjectInput) -> MutationAttempt[models.Project]:
        """Execute the update project operation inside a Dex Step."""
        fields = _replacement(
            slug=input.new_slug,
            name=input.name,
            team=input.team,
            platform=input.platform,
            isBookmarked=input.is_bookmarked,
            digestsMinDelay=input.digests_min_delay,
            digestsMaxDelay=input.digests_max_delay,
        )
        minimum, maximum = input.digests_min_delay, input.digests_max_delay
        if (
            not _valid(input.organization, input.slug)
            or not fields
            or any(
                text is not None and not text.strip()
                for text in (input.new_slug, input.name, input.team, input.platform)
            )
            or (minimum is not None and minimum < 0)
            or (maximum is not None and maximum < 0)
            or (minimum is not None and maximum is not None and minimum > maximum)
        ):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            _path("projects", input.organization, input.slug),
            "updated",
            lambda body: _project(json.loads(body), 3),
            fields,
        )


class ListProjectEventsOperation(_Query[models.ListProjectEventsInput, models.IssueEventPage]):
    """List one project page of Sentry error events."""

    operation = "listProjectEvents"
    contract = defs.LIST_PROJECT_EVENTS_DEFINITION
    empty = models.IssueEventPage

    async def invoke(
        self, call: Call, input: models.ListProjectEventsInput
    ) -> QueryAttempt[models.IssueEventPage]:
        """Execute the list project events operation inside a Dex Step."""
        if not (_valid(input.organization, input.project)):
            return self._defect()
        path = _page_path(_path("projects", input.organization, input.project, "events"), cursor=input.cursor)
        return await self._read(
            call,
            path,
            "listed",
            lambda value: models.IssueEventPage(_list(value, lambda event: _event(event, True))),
        )


class GetProjectEventOperation(_Query[models.GetProjectEventInput, models.IssueEvent]):
    """Retrieve one event by its project and event ID."""

    operation = "getProjectEvent"
    contract = defs.GET_PROJECT_EVENT_DEFINITION
    empty = models.IssueEvent

    async def invoke(self, call: Call, input: models.GetProjectEventInput) -> QueryAttempt[models.IssueEvent]:
        """Execute the get project event operation inside a Dex Step."""
        if not (
            _valid(input.organization, input.project) and re.fullmatch(r"[0-9a-fA-F]{32}", input.event_id)
        ):
            return self._defect()
        return await self._read(
            call,
            _path("projects", input.organization, input.project, "events", input.event_id),
            "found",
            lambda value: _event(value, True),
        )
