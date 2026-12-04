# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bitbucket branch, repository, and pull request operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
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

from ._generated import definitions as contracts
from ._generated import models
from .client import (
    Client,
    _boolean,
    _integer,
    _object,
    _string,
    _values,
    _WriteExchange,
    is_valid_path_segment,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_AUTH = "Bitbucket credentials are unavailable"
_BRANCH_FORBIDDEN = " \t\r\n~^:?*[\\"
_MAX_ID = 2**63 - 1


class _Operation(Generic[_Input, _Output]):
    operation: str
    output: type[_Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Bitbucket client is required")
        self.client = client

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "bitbucket", self.operation, message)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _defect(self) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            "defect",
            self.output(),
            Receipt(),
            self._failure(FailureKind.VALIDATION, "Bitbucket resource identity is invalid"),
        )

    async def _read(
        self, call: Call, path: str, branch: str, decode: Callable[[Any], _Output]
    ) -> QueryAttempt[_Output]:
        return await self.client.execute_read(call, self.operation, path, {}, self.output(), branch, decode)


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the stable call identity across attempts."""
        return IdempotencyKey(call_id)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self.output(), Receipt(), self._failure(kind, message))

    def _defect(self) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Bitbucket write input is invalid")

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    async def _exchange(self, call: Call, method: str, path: str, payload: object = None) -> _WriteExchange:
        request = await self.client._prepare_write(call, method, path, payload)
        if isinstance(request, _WriteExchange):
            return request
        return await self.client._send_write(request)

    def _transient(
        self,
        call: Call,
        exchange: _WriteExchange,
        *,
        availability_delay: bool,
        confirming: bool = False,
        comment: bool = False,
    ) -> MutationAttempt[_Output] | None:
        if exchange.error == "credential":
            if _attempt(call) > 1:
                return self._retry(FailureKind.TRANSPORT, "An earlier Bitbucket write remains unconfirmed")
            return self._branch(
                "invalidResponse" if confirming else "defect", FailureKind.AUTHENTICATION, _AUTH
            )
        if exchange.error == "build":
            return self._branch(
                "invalidResponse" if confirming else "defect",
                FailureKind.LOCAL_DEFECT,
                "Bitbucket request could not be built",
            )
        if exchange.error == "transport":
            return self._retry(FailureKind.TRANSPORT, "Bitbucket write request failed")
        if exchange.status == 429:
            if confirming and comment:
                return self._retry(FailureKind.AVAILABILITY, "Bitbucket confirmation is unavailable")
            return self._retry(
                FailureKind.RATE_LIMIT, "Bitbucket rate limited the request", exchange.retry_after
            )
        if exchange.status >= 500 or (exchange.status == 408 and not (confirming and comment)):
            return self._retry(
                FailureKind.AVAILABILITY,
                "Bitbucket is temporarily unavailable",
                exchange.retry_after if availability_delay else 0,
            )
        return None

    def _refusal(self, call: Call, exchange: _WriteExchange, auth_status: str) -> MutationAttempt[_Output]:
        if _attempt(call) > 1 or not _definite_refusal(exchange):
            return self._retry(FailureKind.TRANSPORT, "Bitbucket write outcome is unknown")
        if exchange.status == 404:
            return self._branch("notFound", FailureKind.NOT_FOUND, "Bitbucket resource was not found")
        kind = FailureKind.PROVIDER_REJECTION
        if exchange.status in (401, 403) and auth_status:
            kind = (
                FailureKind.AUTHENTICATION
                if exchange.status == 401 and auth_status == "title"
                else FailureKind.AUTHORIZATION
            )
        return self._branch("providerRejected", kind, f"Bitbucket rejected HTTP {exchange.status}")

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        payload: object,
        branch: str,
        decode: Callable[[Any], _Output],
        matches: Callable[[_Output], bool],
        *,
        statuses: tuple[int, ...] = (200,),
        availability_delay: bool = False,
        auth_status: str = "",
        confirm_path: str = "",
        confirm_statuses: tuple[int, ...] = (),
        comment_confirmation: bool = False,
        related_identity: Callable[[_Output], bool] | None = None,
    ) -> MutationAttempt[_Output]:
        exchange = await self._exchange(call, method, path, payload)
        transient = self._transient(call, exchange, availability_delay=availability_delay)
        if transient is not None:
            return transient
        if exchange.status in confirm_statuses:
            return await self._confirm(
                call, confirm_path, branch, decode, matches, comment_confirmation, related_identity
            )
        if exchange.status not in statuses:
            return self._refusal(call, exchange, auth_status)
        if auth_status in ("repository", "title"):
            if exchange.error == "too_large":
                return self._retry(
                    FailureKind.RESPONSE_TOO_LARGE, "Bitbucket response exceeded the configured limit"
                )
            if exchange.error == "read":
                return self._retry(FailureKind.TRANSPORT, "Bitbucket response was interrupted")
        try:
            value = _decode(exchange, decode)
            if not matches(value):
                raise ValueError("Bitbucket returned different state")
        except (TypeError, ValueError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Bitbucket returned an unconfirmed resource")
        return MutationAttempt.branch_result(branch, value, Receipt())

    async def _confirm(
        self,
        call: Call,
        path: str,
        branch: str,
        decode: Callable[[Any], _Output],
        matches: Callable[[_Output], bool],
        comment: bool,
        identity: Callable[[_Output], bool] | None,
    ) -> MutationAttempt[_Output]:
        exchange = await self._exchange(call, "GET", path)
        transient = self._transient(
            call, exchange, availability_delay=False, confirming=True, comment=comment
        )
        if transient is not None:
            return transient
        if exchange.status != 200:
            return self._retry(FailureKind.TRANSPORT, "Bitbucket did not confirm the resource state")
        try:
            value = _decode(exchange, decode)
            if identity is not None and not identity(value):
                raise ValueError("Bitbucket returned a different resource")
        except (TypeError, ValueError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Bitbucket returned an invalid confirmation")
        if not matches(value):
            return self._retry(FailureKind.TRANSPORT, "Bitbucket resource state remains unconfirmed")
        return MutationAttempt.branch_result(branch, value, Receipt())

    async def _delete(
        self,
        call: Call,
        path: str,
        value: _Output,
        *,
        is_repository: bool = False,
    ) -> MutationAttempt[_Output]:
        exchange = await self._exchange(call, "DELETE", path)
        transient = self._transient(call, exchange, availability_delay=is_repository)
        if transient is not None:
            return transient
        if exchange.status == 204:
            if exchange.body or exchange.error:
                return self._retry(FailureKind.PROTOCOL, "Bitbucket deletion acknowledgment is invalid")
            return MutationAttempt.branch_result("deleted", value, Receipt())
        if exchange.status == 200 and is_repository:
            return self._retry(FailureKind.PROTOCOL, "Bitbucket returned an unexpected deletion response")
        return self._refusal(call, exchange, "repository" if is_repository else "")

    async def _create_limited(
        self,
        call: Call,
        path: str,
        payload: object,
        decode: Callable[[Any], _Output],
        matches: Callable[[_Output], bool],
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._branch(
                "defect", FailureKind.LOCAL_DEFECT, "Bitbucket dispatch checkpoint is unavailable"
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.TRANSPORT, "Bitbucket dispatch checkpoint is unreadable")
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return MutationAttempt.uncertain(
                self.output(),
                self._failure(
                    FailureKind.TRANSPORT, "Bitbucket creation could not be confirmed within the send cap"
                ),
                Receipt(),
            )
        prior = decision.prior_send_upper_bound
        request = await self.client._prepare_write(call, "POST", path, payload)
        if isinstance(request, _WriteExchange):
            if request.error == "build":
                return self._branch(
                    "defect", FailureKind.LOCAL_DEFECT, "Bitbucket request could not be built"
                )
            if prior:
                return self._retry(
                    FailureKind.AUTHENTICATION, "An earlier Bitbucket creation may have succeeded"
                )
            if self.operation == "createPullRequest" and _attempt(call) > 1:
                return self._retry(FailureKind.TRANSPORT, "An earlier Bitbucket creation remains unconfirmed")
            return self._branch("defect", FailureKind.AUTHENTICATION, _AUTH)

        async def send(_: datetime) -> _WriteExchange:
            return await self.client._send_write(request)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.AVAILABILITY, "Bitbucket request was not dispatched")
        if exchange.error == "transport":
            return self._retry(FailureKind.TRANSPORT, "Bitbucket creation request failed")
        if exchange.status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, "Bitbucket resend checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Bitbucket temporarily rejected creation", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return self._retry(FailureKind.AVAILABILITY, "Bitbucket creation outcome is unknown")
        if exchange.status != 201:
            if not _definite_refusal(exchange):
                return self._retry(FailureKind.TRANSPORT, "Bitbucket creation outcome is unknown")
            if prior:
                return self._retry(
                    FailureKind.PROVIDER_REJECTION, "An earlier Bitbucket creation may have succeeded"
                )
            if not await _record_resend(fence):
                return self._retry(FailureKind.TRANSPORT, "Bitbucket refusal checkpoint is unavailable")
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Bitbucket rejected HTTP {exchange.status}",
            )
        try:
            value = _decode(exchange, decode)
            if not matches(value):
                raise ValueError("Bitbucket returned different state")
        except (TypeError, ValueError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Bitbucket returned an unconfirmed created resource")
        return MutationAttempt.branch_result("created", value, Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _attempt(call: Call) -> int:
    return call.context.attempt if call.context is not None else 1


def _decode(exchange: _WriteExchange, decode: Callable[[Any], _Output]) -> _Output:
    if exchange.error:
        raise ValueError("Bitbucket response could not be read")
    return decode(json.loads(exchange.body))


def _definite_refusal(exchange: _WriteExchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        row = _object(json.loads(exchange.body))
        error = _object(row.get("error"))
        return (
            row.get("type") == "error"
            and bool(_string(error, "message"))
            and row.get("data") is None
            and row.get("result") is None
        )
    except (ValueError, TypeError, RecursionError):
        return False


def _entity(value: Any) -> dict[str, Any]:
    row = _object(value)
    if (
        row.get("success") is False
        or row.get("type") == "error"
        or any(row.get(field) not in (None, [], {}) for field in ("error", "errors"))
    ):
        raise ValueError("Bitbucket response contains contradictory error data")
    return row


def _resource(value: Any) -> models.Repository:
    row = _entity(value)
    uuid, name, full_name = (_string(row, field) for field in ("uuid", "name", "full_name"))
    if not (uuid and name and full_name):
        raise ValueError("Bitbucket repository identity is incomplete")
    return models.Repository(uuid, name, full_name, _boolean(row, "is_private"))


def _pull_request(value: Any) -> models.PullRequest:
    row = _entity(value)
    identity, title, state = _integer(row, "id"), _string(row, "title"), _string(row, "state")
    if not (_valid_id(identity) and title and state):
        raise ValueError("Bitbucket pull request identity is incomplete")
    return models.PullRequest(identity, title, state)


def _branch_value(value: Any) -> models.Branch:
    return _branch_fields(_entity(value))


def _branch_fields(row: dict[str, Any]) -> models.Branch:
    name = _string(row, "name")
    target = _object(row.get("target"))
    commit = _string(target, "hash")
    if not _branch_name(name) or not commit:
        raise ValueError("Bitbucket branch identity is incomplete")
    return models.Branch(name, models.BranchTarget(commit))


def _comment(value: Any) -> models.PullRequestComment:
    return _comment_fields(_entity(value))


def _comment_fields(row: dict[str, Any]) -> models.PullRequestComment:
    identity = _integer(row, "id")
    if not _valid_id(identity):
        raise ValueError("Bitbucket comment identity is incomplete")
    content = row.get("content")
    raw = _string({} if content is None else _object(content), "raw")
    resolution = row.get("resolution")
    return models.PullRequestComment(
        identity,
        models.PullRequestCommentContent(raw),
        _boolean(row, "deleted"),
        None
        if resolution is None
        else models.PullRequestCommentResolution(_string(_object(resolution), "created_on")),
    )


def _branch_page(value: Any) -> models.BranchPage:
    row = _object(value)
    return models.BranchPage(
        tuple(_branch_fields(_object(item)) for item in _values(row)),
        _string(row, "next"),
        _integer(row, "page"),
        _integer(row, "pagelen"),
    )


def _comment_page(value: Any) -> models.PullRequestCommentPage:
    row = _object(value)
    return models.PullRequestCommentPage(
        tuple(_comment_fields(_object(item)) for item in _values(row)),
        _string(row, "next"),
        _integer(row, "page"),
        _integer(row, "pagelen"),
    )


def _valid_id(value: object) -> bool:
    return type(value) is int and 0 < value <= _MAX_ID


def _path_segment(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _repository_path(workspace: str, repository: str) -> str:
    return f"/repositories/{_path_segment(workspace)}/{_path_segment(repository)}"


def _valid_repository(workspace: str, repository: str) -> bool:
    return is_valid_path_segment(workspace) and is_valid_path_segment(repository)


def _branch_name(name: str) -> bool:
    return (
        bool(name)
        and name != "@"
        and not name.startswith(("/", "refs/heads/"))
        and not name.endswith("/")
        and not any(fragment in name for fragment in ("//", "..", "@{"))
        and not any(character in _BRANCH_FORBIDDEN for character in name)
    )


def _text(value: str, length: int | None = None) -> bool:
    try:
        return bool(value.strip()) and (length is None or len(value.encode()) <= length)
    except UnicodeEncodeError:
        return False


def _branches(workspace: str, repository: str) -> str:
    return _repository_path(workspace, repository) + "/refs/branches"


def _pull_requests(workspace: str, repository: str) -> str:
    return _repository_path(workspace, repository) + "/pullrequests"


def _pull(workspace: str, repository: str, identity: int) -> str:
    return f"{_pull_requests(workspace, repository)}/{identity}"


def _comments(workspace: str, repository: str, identity: int) -> str:
    return f"{_pull(workspace, repository, identity)}/comments"


class ListBranchesOperation(_Query[models.ListBranchesInput, models.BranchPage]):
    """List branches in a Bitbucket repository."""

    operation = "listBranches"
    contract = contracts.LIST_BRANCHES_DEFINITION
    output = models.BranchPage

    async def invoke(self, call: Call, input: models.ListBranchesInput) -> QueryAttempt[models.BranchPage]:
        """List branches in a Bitbucket repository."""
        if not (_valid_repository(input.workspace, input.repository)):
            return self._defect()
        path = _branches(input.workspace, input.repository)
        return await self._read(call, path, "listed", _branch_page)


class GetBranchOperation(_Query[models.BranchRefInput, models.Branch]):
    """Read a branch in a Bitbucket repository."""

    operation = "getBranch"
    contract = contracts.GET_BRANCH_DEFINITION
    output = models.Branch

    async def invoke(self, call: Call, input: models.BranchRefInput) -> QueryAttempt[models.Branch]:
        """Read a branch in a Bitbucket repository."""
        if not (_valid_repository(input.workspace, input.repository) and _branch_name(input.name)):
            return self._defect()
        path = _branches(input.workspace, input.repository)
        path += "/" + _path_segment(input.name)
        return await self._read(call, path, "found", _branch_value)


class CreateBranchOperation(_Mutation[models.CreateBranchInput, models.Branch]):
    """Create a branch in a Bitbucket repository."""

    operation = "createBranch"
    contract = contracts.CREATE_BRANCH_DEFINITION
    output = models.Branch

    async def invoke(self, call: Call, input: models.CreateBranchInput) -> MutationAttempt[models.Branch]:
        """Create a branch in a Bitbucket repository."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _branch_name(input.name)
            and re.fullmatch("[0-9a-fA-F]{40}", input.target_hash) is not None
        ):
            return self._defect()
        path = _branches(input.workspace, input.repository)
        payload = {"name": input.name, "target": {"hash": input.target_hash}}
        return await self._write(
            call,
            "POST",
            path,
            payload,
            "created",
            _branch_value,
            lambda value: value.name == input.name and value.target.hash.lower() == input.target_hash.lower(),
            statuses=(201,),
        )


class DeleteBranchOperation(_Mutation[models.BranchRefInput, models.DeletedBranch]):
    """Delete a branch in a Bitbucket repository."""

    operation = "deleteBranch"
    contract = contracts.DELETE_BRANCH_DEFINITION
    output = models.DeletedBranch

    async def invoke(self, call: Call, input: models.BranchRefInput) -> MutationAttempt[models.DeletedBranch]:
        """Delete a branch in a Bitbucket repository."""
        if not (_valid_repository(input.workspace, input.repository) and _branch_name(input.name)):
            return self._defect()
        path = _branches(input.workspace, input.repository)
        path += "/" + _path_segment(input.name)
        value = models.DeletedBranch(input.workspace, input.repository, input.name)
        return await self._delete(call, path, value)


class ListPullRequestCommentsOperation(_Query[models.PullRequestActionInput, models.PullRequestCommentPage]):
    """List comments on a pull request."""

    operation = "listPullRequestComments"
    contract = contracts.LIST_PULL_REQUEST_COMMENTS_DEFINITION
    output = models.PullRequestCommentPage

    async def invoke(
        self, call: Call, input: models.PullRequestActionInput
    ) -> QueryAttempt[models.PullRequestCommentPage]:
        """List comments on a pull request."""
        if not (_valid_repository(input.workspace, input.repository) and _valid_id(input.pull_request_id)):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        return await self._read(call, path, "listed", _comment_page)


class GetPullRequestCommentOperation(_Query[models.PullRequestCommentIDInput, models.PullRequestComment]):
    """Read one pull request comment."""

    operation = "getPullRequestComment"
    contract = contracts.GET_PULL_REQUEST_COMMENT_DEFINITION
    output = models.PullRequestComment

    async def invoke(
        self, call: Call, input: models.PullRequestCommentIDInput
    ) -> QueryAttempt[models.PullRequestComment]:
        """Read one pull request comment."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _valid_id(input.comment_id)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        path += f"/{input.comment_id}"
        return await self._read(call, path, "found", _comment)


class CreatePullRequestCommentOperation(
    _Mutation[models.CreatePullRequestCommentInput, models.PullRequestComment]
):
    """Create a pull request comment."""

    operation = "createPullRequestComment"
    contract = contracts.CREATE_PULL_REQUEST_COMMENT_DEFINITION
    output = models.PullRequestComment

    async def invoke(
        self, call: Call, input: models.CreatePullRequestCommentInput
    ) -> MutationAttempt[models.PullRequestComment]:
        """Create a pull request comment."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _text(input.raw)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        payload = {"content": {"raw": input.raw}}
        return await self._create_limited(
            call, path, payload, _comment, lambda value: value.content.raw == input.raw
        )


class UpdatePullRequestCommentOperation(
    _Mutation[models.UpdatePullRequestCommentInput, models.PullRequestComment]
):
    """Replace pull request comment text."""

    operation = "updatePullRequestComment"
    contract = contracts.UPDATE_PULL_REQUEST_COMMENT_DEFINITION
    output = models.PullRequestComment

    async def invoke(
        self, call: Call, input: models.UpdatePullRequestCommentInput
    ) -> MutationAttempt[models.PullRequestComment]:
        """Replace pull request comment text."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _valid_id(input.comment_id)
            and _text(input.raw)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        path += f"/{input.comment_id}"
        payload = {"content": {"raw": input.raw}}
        return await self._write(
            call,
            "PUT",
            path,
            payload,
            "updated",
            _comment,
            lambda value: value.id == input.comment_id and value.content.raw == input.raw,
        )


class DeletePullRequestCommentOperation(
    _Mutation[models.PullRequestCommentIDInput, models.DeletedPullRequestComment]
):
    """Delete a pull request comment."""

    operation = "deletePullRequestComment"
    contract = contracts.DELETE_PULL_REQUEST_COMMENT_DEFINITION
    output = models.DeletedPullRequestComment

    async def invoke(
        self, call: Call, input: models.PullRequestCommentIDInput
    ) -> MutationAttempt[models.DeletedPullRequestComment]:
        """Delete a pull request comment."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _valid_id(input.comment_id)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        path += f"/{input.comment_id}"
        value = models.DeletedPullRequestComment(
            input.workspace, input.repository, input.pull_request_id, input.comment_id
        )
        return await self._delete(call, path, value)


class ResolvePullRequestCommentOperation(
    _Mutation[models.PullRequestCommentIDInput, models.PullRequestComment]
):
    """Resolve a pull request comment."""

    operation = "resolvePullRequestComment"
    contract = contracts.RESOLVE_PULL_REQUEST_COMMENT_DEFINITION
    output = models.PullRequestComment

    async def invoke(
        self, call: Call, input: models.PullRequestCommentIDInput
    ) -> MutationAttempt[models.PullRequestComment]:
        """Resolve a pull request comment."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _valid_id(input.comment_id)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        path += f"/{input.comment_id}"
        return await self._write(
            call,
            "POST",
            path + "/resolve",
            None,
            "resolved",
            _comment,
            lambda value: value.id == input.comment_id and value.resolution is not None,
            confirm_path=path,
            confirm_statuses=(204, 409),
            comment_confirmation=True,
        )


class UnresolvePullRequestCommentOperation(
    _Mutation[models.PullRequestCommentIDInput, models.PullRequestComment]
):
    """Reopen a resolved pull request comment."""

    operation = "unresolvePullRequestComment"
    contract = contracts.UNRESOLVE_PULL_REQUEST_COMMENT_DEFINITION
    output = models.PullRequestComment

    async def invoke(
        self, call: Call, input: models.PullRequestCommentIDInput
    ) -> MutationAttempt[models.PullRequestComment]:
        """Reopen a resolved pull request comment."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _valid_id(input.comment_id)
        ):
            return self._defect()
        path = _comments(input.workspace, input.repository, input.pull_request_id)
        path += f"/{input.comment_id}"
        return await self._write(
            call,
            "DELETE",
            path + "/resolve",
            None,
            "unresolved",
            _comment,
            lambda value: value.id == input.comment_id and value.resolution is None,
            confirm_path=path,
            confirm_statuses=(204, 409),
            comment_confirmation=True,
        )


class CreatePullRequestOperation(_Mutation[models.CreatePullRequestInput, models.PullRequest]):
    """Create a pull request between two branches of one repository."""

    operation = "createPullRequest"
    contract = contracts.CREATE_PULL_REQUEST_DEFINITION
    output = models.PullRequest

    async def invoke(
        self, call: Call, input: models.CreatePullRequestInput
    ) -> MutationAttempt[models.PullRequest]:
        """Create a pull request between two branches of one repository."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _text(input.title, 512)
            and _text(input.source_branch)
            and _text(input.destination_branch)
            and input.source_branch != input.destination_branch
        ):
            return self._defect()
        path = _pull_requests(input.workspace, input.repository)
        payload = {
            "title": input.title,
            "source": {"branch": {"name": input.source_branch}},
            "destination": {"branch": {"name": input.destination_branch}},
        }
        return await self._create_limited(
            call,
            path,
            payload,
            _pull_request,
            lambda value: value.title == input.title and value.state == "OPEN",
        )


class MergePullRequestOperation(_Mutation[models.PullRequestActionInput, models.PullRequest]):
    """Merge an open pull request into its destination branch."""

    operation = "mergePullRequest"
    contract = contracts.MERGE_PULL_REQUEST_DEFINITION
    output = models.PullRequest

    async def invoke(
        self, call: Call, input: models.PullRequestActionInput
    ) -> MutationAttempt[models.PullRequest]:
        """Merge an open pull request into its destination branch."""
        if not (_valid_repository(input.workspace, input.repository) and _valid_id(input.pull_request_id)):
            return self._defect()
        path = _pull(input.workspace, input.repository, input.pull_request_id)
        return await self._write(
            call,
            "POST",
            path + "/merge",
            None,
            "merged",
            _pull_request,
            lambda value: value.id == input.pull_request_id and value.state == "MERGED",
            auth_status="action",
            confirm_path=path,
            confirm_statuses=(409,),
            related_identity=lambda value: value.id == input.pull_request_id,
        )


class DeclinePullRequestOperation(_Mutation[models.PullRequestActionInput, models.PullRequest]):
    """Decline an open pull request."""

    operation = "declinePullRequest"
    contract = contracts.DECLINE_PULL_REQUEST_DEFINITION
    output = models.PullRequest

    async def invoke(
        self, call: Call, input: models.PullRequestActionInput
    ) -> MutationAttempt[models.PullRequest]:
        """Decline an open pull request."""
        if not (_valid_repository(input.workspace, input.repository) and _valid_id(input.pull_request_id)):
            return self._defect()
        path = _pull(input.workspace, input.repository, input.pull_request_id)
        return await self._write(
            call,
            "POST",
            path + "/decline",
            None,
            "declined",
            _pull_request,
            lambda value: value.id == input.pull_request_id and value.state == "DECLINED",
            auth_status="action",
            confirm_path=path,
            confirm_statuses=(409,),
            related_identity=lambda value: value.id == input.pull_request_id,
        )


class CreateRepositoryOperation(_Mutation[models.CreateRepositoryInput, models.Repository]):
    """Create a private Bitbucket repository under a workspace."""

    operation = "createRepository"
    contract = contracts.CREATE_REPOSITORY_DEFINITION
    output = models.Repository

    async def invoke(
        self, call: Call, input: models.CreateRepositoryInput
    ) -> MutationAttempt[models.Repository]:
        """Create a private Bitbucket repository under a workspace."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _text(input.name, 255)
            and type(input.is_private) is bool
        ):
            return self._defect()
        path = _repository_path(input.workspace, input.repository)
        payload = {"scm": "git", "name": input.name, "is_private": input.is_private}
        full_name = f"{input.workspace}/{input.repository}"
        return await self._write(
            call,
            "POST",
            path,
            payload,
            "created",
            _resource,
            lambda value: (
                value.full_name == full_name
                and value.name == input.name
                and value.is_private == input.is_private
            ),
            statuses=(200, 201),
            availability_delay=True,
            auth_status="repository",
        )


class UpdateRepositoryOperation(_Mutation[models.UpdateRepositoryInput, models.Repository]):
    """Replace a repository's name and visibility."""

    operation = "updateRepository"
    contract = contracts.UPDATE_REPOSITORY_DEFINITION
    output = models.Repository

    async def invoke(
        self, call: Call, input: models.UpdateRepositoryInput
    ) -> MutationAttempt[models.Repository]:
        """Replace a repository's name and visibility."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _text(input.name, 255)
            and type(input.is_private) is bool
        ):
            return self._defect()
        path = _repository_path(input.workspace, input.repository)
        payload = {"name": input.name, "is_private": input.is_private}
        full_name = f"{input.workspace}/{input.repository}"
        return await self._write(
            call,
            "PUT",
            path,
            payload,
            "updated",
            _resource,
            lambda value: (
                value.full_name == full_name
                and value.name == input.name
                and value.is_private == input.is_private
            ),
            statuses=(200, 201),
            availability_delay=True,
            auth_status="repository",
        )


class DeleteRepositoryOperation(_Mutation[models.DeleteRepositoryInput, models.DeletedRepository]):
    """Delete a repository by workspace and slug."""

    operation = "deleteRepository"
    contract = contracts.DELETE_REPOSITORY_DEFINITION
    output = models.DeletedRepository

    async def invoke(
        self, call: Call, input: models.DeleteRepositoryInput
    ) -> MutationAttempt[models.DeletedRepository]:
        """Delete a repository by workspace and slug."""
        if not (_valid_repository(input.workspace, input.repository)):
            return self._defect()
        path = _repository_path(input.workspace, input.repository)
        value = models.DeletedRepository(input.workspace, input.repository)
        return await self._delete(call, path, value, is_repository=True)


class GetRepositoryOperation(_Query[models.GetRepositoryInput, models.Repository]):
    """Read one repository by workspace and repository slug."""

    operation = "getRepository"
    contract = contracts.GET_REPOSITORY_DEFINITION
    output = models.Repository

    async def invoke(self, call: Call, input: models.GetRepositoryInput) -> QueryAttempt[models.Repository]:
        """Read one repository by workspace and repository slug."""
        if not (_valid_repository(input.workspace, input.repository)):
            return self._defect()
        path = _repository_path(input.workspace, input.repository)
        return await self._read(call, path, "found", _resource)


class GetPullRequestOperation(_Query[models.GetPullRequestInput, models.PullRequest]):
    """Read one pull request by workspace, repository, and numeric ID."""

    operation = "getPullRequest"
    contract = contracts.GET_PULL_REQUEST_DEFINITION
    output = models.PullRequest

    async def invoke(self, call: Call, input: models.GetPullRequestInput) -> QueryAttempt[models.PullRequest]:
        """Read one pull request by workspace, repository, and numeric ID."""
        if not (_valid_repository(input.workspace, input.repository) and _valid_id(input.pull_request_id)):
            return self._defect()
        path = _pull(input.workspace, input.repository, input.pull_request_id)
        return await self._read(call, path, "found", _pull_request)


class UpdatePullRequestTitleOperation(_Mutation[models.UpdatePullRequestTitleInput, models.PullRequest]):
    """Replace one pull request title with an absolute value."""

    operation = "updatePullRequestTitle"
    contract = contracts.UPDATE_PULL_REQUEST_TITLE_DEFINITION
    output = models.PullRequest

    async def invoke(
        self, call: Call, input: models.UpdatePullRequestTitleInput
    ) -> MutationAttempt[models.PullRequest]:
        """Replace one pull request title with an absolute value."""
        if not (
            _valid_repository(input.workspace, input.repository)
            and _valid_id(input.pull_request_id)
            and _text(input.title, 512)
        ):
            return self._defect()
        path = _pull(input.workspace, input.repository, input.pull_request_id)
        return await self._write(
            call,
            "PUT",
            path,
            {"title": input.title},
            "updated",
            _pull_request,
            lambda value: value.id == input.pull_request_id and value.title == input.title,
            availability_delay=True,
            auth_status="title",
        )
