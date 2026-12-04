# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Manage GitLab issues and releases and read repository and user project pages."""

from __future__ import annotations

import json
from collections.abc import Callable
from functools import partial
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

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

from ._generated import definitions
from .client import (
    _PATH_SEGMENT_SAFE,
    Client,
    _decode_updated_issue,
    _definite_refusal,
    _go_integer,
    _object,
    _Outcome,
    _project_path,
    _retryable_status,
)
from .models import (
    CreateIssueCommentInput,
    CreateIssueInput,
    CreateReleaseInput,
    DeleteIssueOutput,
    DeleteReleaseOutput,
    EditIssueInput,
    GetIssueInput,
    GetReleaseInput,
    Issue,
    IssueComment,
    ListReleasesInput,
    ListRepositoryTreeInput,
    ListUserProjectsInput,
    Project,
    Release,
    ReleasesPage,
    RepositoryTreeEntry,
    RepositoryTreePage,
    UpdateReleaseInput,
    UserProjectsPage,
)

_Output = TypeVar("_Output")


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated GitLab client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated GitLab client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable Call ID as the logical write key."""
        return IdempotencyKey(call_id)


class GetIssueOperation(_Query):
    """Read an issue by project-local IID."""

    _definition = definitions.GET_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: GetIssueInput) -> QueryAttempt[Issue]:
        """Return the selected project's issue metadata."""
        path = _issue_path(input.project_id, input.issue_iid)
        return await _read(self.client, call, path, Issue(), "found", _decode_updated_issue)


class EditIssueOperation(_Mutation):
    """Replace the selected issue fields."""

    _definition = definitions.EDIT_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: EditIssueInput) -> MutationAttempt[Issue]:
        """Verify the response identifies the edited issue and any supplied title."""
        path = _issue_path(input.project_id, input.issue_iid)
        fields = {
            key: value
            for key, value in (
                ("description", input.description),
                ("state_event", input.state_event or None),
                ("title", input.title),
            )
            if value is not None
        }
        if (
            not fields
            or (input.title is not None and not input.title.strip())
            or input.state_event not in ("", "close", "reopen")
        ):
            path = ""
        return await _update(
            self.client, call, path, _form(fields), Issue(), "updated", partial(_edited_issue, input=input)
        )


class LockIssueOperation(_Mutation):
    """Lock issue discussion."""

    _definition = definitions.LOCK_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: GetIssueInput) -> MutationAttempt[Issue]:
        """Require provider confirmation of the discussion lock."""
        path = _issue_path(input.project_id, input.issue_iid)
        return await _update(
            self.client,
            call,
            path,
            b"discussion_locked=true",
            Issue(),
            "locked",
            partial(_locked_issue, iid=input.issue_iid),
        )


class DeleteIssueOperation(_Mutation):
    """Permanently delete an issue by IID."""

    _definition = definitions.DELETE_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: GetIssueInput) -> MutationAttempt[DeleteIssueOutput]:
        """Return the project and IID of the deleted issue."""
        return await _delete(
            self.client,
            call,
            _issue_path(input.project_id, input.issue_iid),
            DeleteIssueOutput(),
            DeleteIssueOutput(input.project_id, input.issue_iid),
        )


class CreateIssueOperation(_Mutation):
    """Create an issue with a bounded send budget."""

    _definition = definitions.CREATE_ISSUE_DEFINITION

    async def invoke(self, call: Call, input: CreateIssueInput) -> MutationAttempt[Issue]:
        """Recover an accepted issue by its checkpointed provider IID."""
        if (
            not input.project_id.strip()
            or not input.title.strip()
            or len(input.title.encode()) > 255
            or len(input.description.encode()) > 1048576
        ):
            return _branch(call, "defect", Issue(), FailureKind.VALIDATION)
        path = _project_path(input.project_id) + "/issues"
        fields = {"title": input.title}
        if input.description:
            fields["description"] = input.description
        return await _limited_write(
            self.client,
            call,
            self._definition,
            path,
            _form(fields),
            Issue(),
            _decode_updated_issue,
            _issue_provider_id,
        )


class CreateIssueCommentOperation(_Mutation):
    """Add an issue note with a bounded send budget."""

    _definition = definitions.CREATE_ISSUE_COMMENT_DEFINITION

    async def invoke(self, call: Call, input: CreateIssueCommentInput) -> MutationAttempt[IssueComment]:
        """Recover an accepted note by its checkpointed provider ID."""
        path = _issue_path(input.project_id, input.issue_iid)
        if not path or not input.body.strip() or len(input.body.encode()) > 1000000:
            return _branch(call, "defect", IssueComment(), FailureKind.VALIDATION)
        return await _limited_write(
            self.client,
            call,
            self._definition,
            path + "/notes",
            _form({"body": input.body}),
            IssueComment(),
            _decode_comment,
            _comment_provider_id,
        )


class CreateReleaseOperation(_Mutation):
    """Create a release for a Git tag with bounded resends."""

    _definition = definitions.CREATE_RELEASE_DEFINITION

    async def invoke(self, call: Call, input: CreateReleaseInput) -> MutationAttempt[Release]:
        """Check the checkpointed tag, title, and notes before confirming a recovered write."""
        path = _release_path(input.project_id, input.tag_name)
        if not path:
            return _branch(call, "defect", Release(), FailureKind.VALIDATION)
        fields = {"tag_name": input.tag_name}
        fields.update(
            {
                key: value
                for key, value in (
                    ("description", input.description),
                    ("name", input.name),
                    ("ref", input.ref),
                )
                if value
            }
        )
        return await _limited_write(
            self.client,
            call,
            self._definition,
            path.rsplit("/", 1)[0],
            json.dumps(fields).encode(),
            Release(),
            _decode_release,
            _release_provider_id,
            content_type="application/json",
            matches=partial(_release_matches, input=input),
        )


class GetReleaseOperation(_Query):
    """Read one release by Git tag."""

    _definition = definitions.GET_RELEASE_DEFINITION

    async def invoke(self, call: Call, input: GetReleaseInput) -> QueryAttempt[Release]:
        """Return the tag, title, and release notes."""
        return await _read(
            self.client,
            call,
            _release_path(input.project_id, input.tag_name),
            Release(),
            "found",
            _decode_release,
        )


class ListReleasesOperation(_Query):
    """List one page of project releases."""

    _definition = definitions.LIST_RELEASES_DEFINITION

    async def invoke(self, call: Call, input: ListReleasesInput) -> QueryAttempt[ReleasesPage]:
        """Fetch the requested page of release metadata."""
        path = _project_path(input.project_id) + "/releases" if input.project_id.strip() else ""
        path = _paged_path(path, input.page, input.per_page)
        return await _read(self.client, call, path, ReleasesPage(), "listed", _decode_releases)


class UpdateReleaseOperation(_Mutation):
    """Replace the title or notes of a release."""

    _definition = definitions.UPDATE_RELEASE_DEFINITION

    async def invoke(self, call: Call, input: UpdateReleaseInput) -> MutationAttempt[Release]:
        """Allow an explicit empty description to clear release notes."""
        path = _release_path(input.project_id, input.tag_name)
        fields = {
            key: value
            for key, value in (("name", input.name), ("description", input.description))
            if value is not None
        }
        if not fields or (input.name is not None and not input.name.strip()):
            path = ""
        return await _update(
            self.client,
            call,
            path,
            json.dumps(fields).encode(),
            Release(),
            "updated",
            partial(_updated_release, input=input),
            content_type="application/json",
        )


class DeleteReleaseOperation(_Mutation):
    """Delete a release while keeping its Git tag."""

    _definition = definitions.DELETE_RELEASE_DEFINITION

    async def invoke(self, call: Call, input: GetReleaseInput) -> MutationAttempt[DeleteReleaseOutput]:
        """Check whether an earlier attempt already removed the release."""
        return await _delete(
            self.client,
            call,
            _release_path(input.project_id, input.tag_name),
            DeleteReleaseOutput(),
            DeleteReleaseOutput(input.project_id, input.tag_name),
            release_tag=input.tag_name,
        )


class ListRepositoryTreeOperation(_Query):
    """List files and directories at a project path and ref."""

    _definition = definitions.LIST_REPOSITORY_TREE_DEFINITION

    async def invoke(self, call: Call, input: ListRepositoryTreeInput) -> QueryAttempt[RepositoryTreePage]:
        """Return paths and Git object IDs without fetching file contents."""
        path = ""
        if input.project_id.strip() and not input.path.startswith("/") and ".." not in input.path:
            path = _project_path(input.project_id) + "/repository/tree"
        path = _paged_path(path, input.page, input.per_page, {"path": input.path, "ref": input.ref})
        return await _read(self.client, call, path, RepositoryTreePage(), "listed", _decode_tree)


class ListUserProjectsOperation(_Query):
    """List one page of projects owned by a GitLab user."""

    _definition = definitions.LIST_USER_PROJECTS_DEFINITION

    async def invoke(self, call: Call, input: ListUserProjectsInput) -> QueryAttempt[UserProjectsPage]:
        """Return project metadata visible to the authorized caller."""
        path = "/users/" + _escape(input.user_id) + "/projects" if input.user_id.strip() else ""
        path = _paged_path(path, input.page, input.per_page)
        return await _read(self.client, call, path, UserProjectsPage(), "listed", _decode_user_projects)


async def _read(
    client: Client,
    call: Call,
    path: str,
    empty: _Output,
    branch: str,
    decode: Callable[[Any], _Output],
) -> QueryAttempt[_Output]:
    operation = call.operation.operation_id
    if not path:
        return QueryAttempt.branch_result("defect", empty, Receipt(), _failure(call, FailureKind.VALIDATION))
    result = await client.execute(call, operation, "GET", path, None, True, decode)
    if isinstance(result, _Outcome):
        return result.as_query(empty)
    return QueryAttempt.branch_result(branch, result.value, Receipt())


async def _update(
    client: Client,
    call: Call,
    path: str,
    body: bytes,
    empty: _Output,
    branch: str,
    decode: Callable[[Any], _Output],
    *,
    content_type: str = "application/x-www-form-urlencoded",
) -> MutationAttempt[_Output]:
    if not path:
        return _branch(call, "defect", empty, FailureKind.VALIDATION)
    result = await client.execute(
        call, call.operation.operation_id, "PUT", path, body, True, decode, content_type=content_type
    )
    if isinstance(result, _Outcome):
        return result.as_mutation(empty)
    return MutationAttempt.branch_result(branch, result.value, Receipt())


async def _delete(
    client: Client,
    call: Call,
    path: str,
    empty: _Output,
    output: _Output,
    *,
    release_tag: str = "",
) -> MutationAttempt[_Output]:
    if not path:
        return _branch(call, "defect", empty, FailureKind.VALIDATION)
    receipt = _receipt(call, release_tag)
    if release_tag and call.context is not None and call.context.attempt > 1:
        read_back = await client._request(call, "GET", path)
        if read_back.error == "credential":
            return _retry(call, FailureKind.AUTHENTICATION)
        if not read_back.status:
            return _retry(call, FailureKind.TRANSPORT)
        if read_back.status == 404:
            return MutationAttempt.branch_result("deleted", output, receipt)
        if read_back.status != 200:
            return _retry(call, FailureKind.AVAILABILITY)
    result = await client._request(call, "DELETE", path)
    if result.error == "credential":
        return _branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    if result.error == "local":
        return _branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    if not result.status:
        return _retry(call, FailureKind.TRANSPORT)
    if _retryable_status(result.status):
        kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
        return _retry(call, kind, result.retry_after)
    if release_tag and result.status == 200:
        try:
            if result.error or _decode_release(json.loads(result.body)).tag_name != release_tag:
                return _retry(call, FailureKind.PROTOCOL)
        except (ValueError, TypeError):
            return _retry(call, FailureKind.PROTOCOL)
    elif result.status != 204:
        if not _definite_refusal(result):
            return _retry(call, FailureKind.AVAILABILITY)
        if result.status == 404:
            return _branch(call, "notFound", empty, FailureKind.NOT_FOUND)
        return _branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    return MutationAttempt.branch_result("deleted", output, receipt)


async def _limited_write(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    path: str,
    body: bytes,
    empty: _Output,
    decode: Callable[[Any], _Output],
    provider_id: Callable[[_Output], str],
    *,
    content_type: str = "application/x-www-form-urlencoded",
    matches: Callable[[_Output], bool] | None = None,
) -> MutationAttempt[_Output]:
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(call, FailureKind.AVAILABILITY)
    if decision.kind != DecisionKind.SEND_ALLOWED:
        checkpoint = decision.marker.provider_id if decision.marker is not None else ""
        if checkpoint:
            result = await client._request(call, "GET", path + "/" + _escape(checkpoint))
            if result.error and not result.status:
                return _retry(call, FailureKind.AVAILABILITY)
            if result.status == 200:
                try:
                    value = decode(json.loads(result.body))
                except (ValueError, TypeError):
                    return _retry(call, FailureKind.AVAILABILITY)
                if matches is not None and not matches(value):
                    return _uncertain(call, empty)
                return MutationAttempt.branch_result("created", value, _receipt(call, provider_id(value)))
            if result.status != 404:
                return _retry(call, FailureKind.AVAILABILITY)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(call, empty)
    prior = decision.prior_send_upper_bound
    token, credential_error = await client._credential(call)
    if credential_error:
        if prior:
            return _uncertain(call, empty)
        try:
            await fence.record_not_sent()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY)
        return _branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    send = partial(client._request, call, "POST", path, body, content_type=content_type, token=token)
    try:
        result = await fence.dispatch(lambda _deadline: send())
        if result.status in (429, 503):
            await fence.record_can_resend()
            kind = FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY
            return _retry(call, kind, result.retry_after)
        if not result.error and result.status == 201:
            try:
                value = decode(json.loads(result.body))
            except (ValueError, TypeError):
                return _unknown(call, empty, prior, result.retry_after)
            identity = provider_id(value)
            try:
                await fence.record_provider_id(identity)
            except CheckpointError:
                pass  # The validated response already confirms acceptance.
            return MutationAttempt.branch_result("created", value, _receipt(call, identity))
        if not prior and _definite_refusal(result):
            await fence.record_can_resend()
            return _branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _unknown(call, empty, prior, result.retry_after)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _retry(call, FailureKind.AVAILABILITY)


def _issue_path(project: str, iid: int) -> str:
    return (
        _project_path(project) + f"/issues/{iid}" if project.strip() and _go_integer(iid) and iid > 0 else ""
    )


def _release_path(project: str, tag: str) -> str:
    return (
        _project_path(project) + "/releases/" + _escape(tag)
        if project.strip() and tag.strip() and "\r" not in tag and "\n" not in tag
        else ""
    )


def _escape(value: str) -> str:
    return quote(value, safe=_PATH_SEGMENT_SAFE)


def _paged_path(path: str, page: int, per_page: int, filters: dict[str, str] | None = None) -> str:
    if not path or not _go_integer(page) or page < 0 or not _go_integer(per_page) or not 0 <= per_page <= 100:
        return ""
    query = {name: value for name, value in (filters or {}).items() if value}
    if page:
        query["page"] = str(page)
    if per_page:
        query["per_page"] = str(per_page)
    return path + ("?" + urlencode(sorted(query.items())) if query else "")


def _form(fields: dict[str, str]) -> bytes:
    return urlencode(sorted(fields.items())).encode()


def _edited_issue(document: Any, *, input: EditIssueInput) -> Issue:
    issue = _decode_updated_issue(document)
    if issue.iid != input.issue_iid or (input.title is not None and issue.title != input.title):
        raise ValueError("GitLab returned a different issue update")
    return issue


def _locked_issue(document: Any, *, iid: int) -> Issue:
    issue = _decode_updated_issue(document)
    if issue.iid != iid or _object(document).get("discussion_locked") is not True:
        raise ValueError("GitLab did not confirm the requested lock")
    return issue


def _decode_comment(document: Any) -> IssueComment:
    value = _object(document)
    identity = value.get("id")
    if not _go_integer(identity) or identity <= 0:
        raise ValueError("missing issue note ID")
    return IssueComment(identity, _string(value, "body"))


def _decode_release(document: Any) -> Release:
    value = _object(document)
    tag = _string(value, "tag_name")
    if not tag:
        raise ValueError("missing release tag")
    return Release(tag, _string(value, "name"), _string(value, "description"))


def _decode_releases(document: Any) -> ReleasesPage:
    return ReleasesPage(tuple(_decode_release(value) for value in _items(document)))


def _decode_tree(document: Any) -> RepositoryTreePage:
    return RepositoryTreePage(
        tuple(
            RepositoryTreeEntry(*(_string(_object(item), key) for key in ("id", "name", "path", "type")))
            for item in _items(document)
        )
    )


def _decode_user_projects(document: Any) -> UserProjectsPage:
    projects = []
    for item in _items(document):
        value = _object(item)
        identity = value.get("id")
        if identity is None:
            identity = 0
        if not _go_integer(identity):
            raise ValueError("invalid project ID")
        projects.append(
            Project(identity, *(_string(value, key) for key in ("name", "path_with_namespace", "web_url")))
        )
    return UserProjectsPage(tuple(projects))


def _updated_release(document: Any, *, input: UpdateReleaseInput) -> Release:
    value = _decode_release(document)
    if (
        value.tag_name != input.tag_name
        or (input.name is not None and input.name != value.name)
        or (input.description is not None and input.description != value.description)
    ):
        raise ValueError("GitLab returned a different release update")
    return value


def _release_matches(value: Release, *, input: CreateReleaseInput) -> bool:
    return (
        value.tag_name == input.tag_name
        and (not input.name or input.name == value.name)
        and (not input.description or input.description == value.description)
    )


def _items(value: Any) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("expected provider array")
    return value


def _string(value: dict[str, Any], key: str) -> str:
    field = value.get(key)
    if field is None:
        return ""
    if not isinstance(field, str):
        raise ValueError("expected provider string")
    return field


def _issue_provider_id(value: Issue) -> str:
    return str(value.iid)


def _comment_provider_id(value: IssueComment) -> str:
    return str(value.id)


def _release_provider_id(value: Release) -> str:
    return value.tag_name


def _failure(call: Call, kind: FailureKind) -> Failure:
    return Failure(kind, "gitlab", call.operation.operation_id, "GitLab request failed: " + kind.value)


def _branch(call: Call, branch: str, empty: _Output, kind: FailureKind) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind))


def _retry(call: Call, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(call, kind), delay)


def _receipt(call: Call, provider_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="gitlab",
        provider_object_id=provider_id,
    )


def _uncertain(call: Call, empty: _Output) -> MutationAttempt[_Output]:
    return MutationAttempt.uncertain(empty, _failure(call, FailureKind.TRANSPORT), _receipt(call, ""))


def _unknown(call: Call, empty: _Output, prior: int, delay: float) -> MutationAttempt[_Output]:
    return (
        _retry(call, FailureKind.AVAILABILITY, delay)
        if prior + 1 < call.max_sends
        else _uncertain(call, empty)
    )
