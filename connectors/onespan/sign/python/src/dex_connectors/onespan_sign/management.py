# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Manage OneSpan Sign packages and signer roles."""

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
from .client import Client, _Exchange, _valid_package_id
from .models import (
    AddSignerInput,
    CreatedPackage,
    CreateDraftPackageInput,
    DeletedPackage,
    DeletePackageInput,
    GetSignerRoleInput,
    ListPackagesInput,
    ListSignerRolesInput,
    PackagesPage,
    PackageStatus,
    RemoveSignerInput,
    SendPackageInput,
    SentPackage,
    SignerRoleID,
    SignerRoleIDsPage,
    TrashedPackage,
    TrashPackageInput,
    UpdatedPackage,
    UpdatePackageNameInput,
    UpdateSignerInput,
)

_Output = TypeVar("_Output")
_PACKAGE_STATUSES = frozenset({"DRAFT", "SENT", "COMPLETED", "DECLINED", "EXPIRED", "ARCHIVED"})
_MAX_SIGNED_INTEGER = (1 << 63) - 1


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated OneSpan Sign client."""
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation contract."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: Client) -> None:
        """Bind the authenticated OneSpan Sign client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the stable call ID as the logical write key."""
        return IdempotencyKey(call_id)


class ListPackagesOperation(_Query):
    """List package identities for one status."""

    _definition = definitions.LIST_PACKAGES_DEFINITION

    async def invoke(self, call: Call, input: ListPackagesInput) -> QueryAttempt[PackagesPage]:
        """Fetch the inclusive page without documents or signer details."""
        if (
            not 1 <= input.from_ <= input.to <= _MAX_SIGNED_INTEGER
            or input.to - input.from_ >= 100
            or input.status not in _PACKAGE_STATUSES
        ):
            return _query_branch(call, "defect", PackagesPage(), FailureKind.VALIDATION)
        parameters = {"from": input.from_, "query": input.status, "to": input.to}
        response = await self.client._request(call, "GET", "/packages?" + urlencode(parameters))
        return _query_result(
            call,
            response,
            PackagesPage(),
            "listed",
            partial(_package_page, maximum=input.to - input.from_ + 1),
        )


class ListSignerRolesOperation(_Query):
    """List the IDs of signer roles on one package."""

    _definition = definitions.LIST_SIGNER_ROLES_DEFINITION

    async def invoke(self, call: Call, input: ListSignerRolesInput) -> QueryAttempt[SignerRoleIDsPage]:
        """Return signer role IDs without projecting identity details."""
        if not _valid_package_id(input.package_id):
            return _query_branch(call, "defect", SignerRoleIDsPage(), FailureKind.VALIDATION)
        response = await self.client._get(call, input.package_id)
        return _query_result(
            call, response, SignerRoleIDsPage(), "listed", lambda body: SignerRoleIDsPage(_role_ids(body))
        )


class GetSignerRoleOperation(_Query):
    """Check whether a signer role exists."""

    _definition = definitions.GET_SIGNER_ROLE_DEFINITION

    async def invoke(self, call: Call, input: GetSignerRoleInput) -> QueryAttempt[SignerRoleID]:
        """Return the selected role ID when it is present."""
        empty = SignerRoleID()
        if not _valid_package_id(input.package_id) or not _valid_package_id(input.role_id):
            return _query_branch(call, "defect", empty, FailureKind.VALIDATION)
        response = await self.client._get(call, input.package_id)
        failure = _query_failure(call, response, empty, allow_not_found=True)
        if failure is not None:
            return failure
        try:
            roles = _role_ids(response.body)
        except (ValueError, TypeError):
            return _query_branch(call, "invalidResponse", empty, FailureKind.PROTOCOL)
        if input.role_id not in roles:
            return _query_branch(call, "notFound", empty, FailureKind.NOT_FOUND)
        return QueryAttempt.branch_result("found", SignerRoleID(input.role_id), Receipt())


class CreateDraftPackageOperation(_Mutation):
    """Create one draft transaction package."""

    _definition = definitions.CREATE_DRAFT_PACKAGE_DEFINITION

    async def invoke(self, call: Call, input: CreateDraftPackageInput) -> MutationAttempt[CreatedPackage]:
        """Return the new package ID or the bounded dispatch outcome."""
        if not _valid_name(input.name):
            return _mutation_branch(call, "defect", CreatedPackage(), FailureKind.VALIDATION)
        return await _limited_write(
            self.client,
            call,
            self._definition,
            "/packages",
            {"name": input.name, "status": "DRAFT", "type": "PACKAGE"},
            "created",
            CreatedPackage(),
            _created_package,
        )


class SendPackageOperation(_Mutation):
    """Send a prepared package for signing."""

    _definition = definitions.SEND_PACKAGE_DEFINITION

    async def invoke(self, call: Call, input: SendPackageInput) -> MutationAttempt[SentPackage]:
        """Return a confirmed send or report uncertainty at the send cap."""
        if not _valid_package_id(input.package_id):
            return _mutation_branch(call, "defect", SentPackage(), FailureKind.VALIDATION)
        output = SentPackage(input.package_id, "SENT")
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _package_path(input.package_id) + "/status",
            {"status": "SENT"},
            "sent",
            SentPackage(),
            lambda body: output if not body else None,
            is_delivery=True,
        )


class AddSignerOperation(_Mutation):
    """Add one named signer role to a draft."""

    _definition = definitions.ADD_SIGNER_DEFINITION

    async def invoke(self, call: Call, input: AddSignerInput) -> MutationAttempt[SignerRoleID]:
        """Return the requested role ID when OneSpan confirms addition."""
        if not _valid_signer(input):
            return _mutation_branch(call, "defect", SignerRoleID(), FailureKind.VALIDATION)
        return await _limited_write(
            self.client,
            call,
            self._definition,
            _package_path(input.package_id) + "/roles",
            _signer_body(input),
            "added",
            SignerRoleID(),
            partial(_added_signer, role_id=input.role_id),
        )


class UpdatePackageNameOperation(_Mutation):
    """Replace a draft transaction's title."""

    _definition = definitions.UPDATE_PACKAGE_NAME_DEFINITION

    async def invoke(self, call: Call, input: UpdatePackageNameInput) -> MutationAttempt[UpdatedPackage]:
        """Return the package ID and confirmed title."""
        if not _valid_package_id(input.package_id) or not _valid_name(input.name):
            return _mutation_branch(call, "defect", UpdatedPackage(), FailureKind.VALIDATION)
        response = await self.client._request(
            call, "PUT", _package_path(input.package_id), {"name": input.name}
        )
        return _safe_result(
            call, response, "updated", UpdatedPackage(), UpdatedPackage(input.package_id, input.name)
        )


class TrashPackageOperation(_Mutation):
    """Move a package to Trash."""

    _definition = definitions.TRASH_PACKAGE_DEFINITION

    async def invoke(self, call: Call, input: TrashPackageInput) -> MutationAttempt[TrashedPackage]:
        """Return the package ID after OneSpan confirms the move."""
        if not _valid_package_id(input.package_id):
            return _mutation_branch(call, "defect", TrashedPackage(), FailureKind.VALIDATION)
        response = await self.client._request(call, "PUT", _package_path(input.package_id), {"trashed": True})
        return _safe_result(call, response, "trashed", TrashedPackage(), TrashedPackage(input.package_id))


class DeletePackageOperation(_Mutation):
    """Permanently delete a package."""

    _definition = definitions.DELETE_PACKAGE_DEFINITION

    async def invoke(self, call: Call, input: DeletePackageInput) -> MutationAttempt[DeletedPackage]:
        """Return the ID of the deleted package."""
        if not _valid_package_id(input.package_id):
            return _mutation_branch(call, "defect", DeletedPackage(), FailureKind.VALIDATION)
        response = await self.client._request(call, "DELETE", _package_path(input.package_id))
        return _safe_result(call, response, "deleted", DeletedPackage(), DeletedPackage(input.package_id))


class UpdateSignerOperation(_Mutation):
    """Replace the signer identity on a named role."""

    _definition = definitions.UPDATE_SIGNER_DEFINITION

    async def invoke(self, call: Call, input: UpdateSignerInput) -> MutationAttempt[SignerRoleID]:
        """Return only the role ID after the replacement is confirmed."""
        if not _valid_signer(input):
            return _mutation_branch(call, "defect", SignerRoleID(), FailureKind.VALIDATION)
        response = await self.client._request(
            call, "PUT", _role_path(input.package_id, input.role_id), _signer_body(input)
        )
        return _safe_result(call, response, "updated", SignerRoleID(), SignerRoleID(input.role_id))


class RemoveSignerOperation(_Mutation):
    """Remove a signer role from a draft."""

    _definition = definitions.REMOVE_SIGNER_DEFINITION

    async def invoke(self, call: Call, input: RemoveSignerInput) -> MutationAttempt[SignerRoleID]:
        """Return the confirmed removed role ID."""
        if not _valid_package_id(input.package_id) or not _valid_package_id(input.role_id):
            return _mutation_branch(call, "defect", SignerRoleID(), FailureKind.VALIDATION)
        response = await self.client._request(call, "DELETE", _role_path(input.package_id, input.role_id))
        return _safe_result(call, response, "removed", SignerRoleID(), SignerRoleID(input.role_id))


async def _limited_write(
    client: Client,
    call: Call,
    definition: MutationDefinition,
    path: str,
    payload: dict[str, Any],
    branch: str,
    empty: _Output,
    decode: Callable[[bytes], _Output | None],
    *,
    is_delivery: bool = False,
) -> MutationAttempt[_Output]:
    try:
        fence = Fence(call, definition.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(call, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _mutation_retry(call, FailureKind.AVAILABILITY)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(empty, _failure(call, FailureKind.TRANSPORT), Receipt())
    send = partial(client._request, call, "POST", path, payload)
    try:
        response = await fence.dispatch(lambda _deadline: send())
        return await _limited_result(
            call,
            fence,
            response,
            decision.prior_send_upper_bound,
            branch,
            empty,
            decode,
            is_delivery,
        )
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _mutation_retry(call, FailureKind.AVAILABILITY)


async def _limited_result(
    call: Call,
    fence: Fence,
    response: _Exchange,
    prior: int,
    branch: str,
    empty: _Output,
    decode: Callable[[bytes], _Output | None],
    is_delivery: bool,
) -> MutationAttempt[_Output]:
    can_resend = prior + 1 < call.max_sends
    if response.error == "credential":
        if prior:
            return _mutation_retry(call, FailureKind.AUTHENTICATION)
        await fence.record_not_sent()
        return _mutation_branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    if response.status in (429, 503):
        await fence.record_can_resend()
        kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
        return _mutation_retry(call, kind, response.retry_after)
    if response.error or response.status >= 500:
        return _unknown(call, empty, can_resend, FailureKind.AVAILABILITY, response.retry_after)
    accepted = (204,) if is_delivery else (200, 201)
    if response.status not in accepted:
        if not _definite_refusal(response):
            return _unknown(call, empty, can_resend, FailureKind.TRANSPORT, response.retry_after)
        if prior:
            return _unknown(call, empty, can_resend, FailureKind.TRANSPORT)
        await fence.record_can_resend()
        if is_delivery and response.status == 404:
            return _mutation_branch(call, "notFound", empty, FailureKind.NOT_FOUND)
        return _mutation_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    value = decode(response.body)
    if value is None:
        return _unknown(call, empty, can_resend, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(branch, value, Receipt())


def _safe_result(
    call: Call,
    response: _Exchange,
    branch: str,
    empty: _Output,
    output: _Output,
) -> MutationAttempt[_Output]:
    if response.error == "credential":
        return _mutation_branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return _mutation_retry(call, FailureKind.TRANSPORT)
    if response.status == 429:
        return _mutation_retry(call, FailureKind.RATE_LIMIT, response.retry_after)
    if response.status == 408 or response.status >= 500:
        return _mutation_retry(call, FailureKind.AVAILABILITY, response.retry_after)
    if response.status == 200:
        if response.error or not _confirmed_receipt(response.body, output):
            return _mutation_retry(call, FailureKind.PROTOCOL)
    elif response.status != 204:
        if not _definite_refusal(response):
            return _mutation_retry(call, FailureKind.TRANSPORT, response.retry_after)
        if response.status == 404:
            return _mutation_branch(call, "notFound", empty, FailureKind.NOT_FOUND)
        return _mutation_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    elif response.error == "too_large":
        return _mutation_retry(call, FailureKind.RESPONSE_TOO_LARGE)
    elif response.error:
        return _mutation_retry(call, FailureKind.TRANSPORT)
    elif response.body:
        return _mutation_retry(call, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(branch, output, Receipt())


def _query_result(
    call: Call,
    response: _Exchange,
    empty: _Output,
    branch: str,
    decode: Callable[[bytes], _Output],
) -> QueryAttempt[_Output]:
    failure = _query_failure(call, response, empty)
    if failure is not None:
        return failure
    try:
        output = decode(response.body)
    except (ValueError, TypeError):
        return _query_branch(call, "invalidResponse", empty, FailureKind.PROTOCOL)
    return QueryAttempt.branch_result(branch, output, Receipt())


def _query_failure(
    call: Call,
    response: _Exchange,
    empty: _Output,
    *,
    allow_not_found: bool = False,
) -> QueryAttempt[_Output] | None:
    if response.error == "credential":
        return _query_branch(call, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT))
    if response.status == 429:
        return QueryAttempt.retry(_failure(call, FailureKind.RATE_LIMIT), response.retry_after)
    if response.status == 408 or response.status >= 500:
        return QueryAttempt.retry(_failure(call, FailureKind.AVAILABILITY), response.retry_after)
    if allow_not_found and response.status == 404:
        return _query_branch(call, "notFound", empty, FailureKind.NOT_FOUND)
    if response.status != 200:
        return _query_branch(call, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if response.error == "too_large":
        return _query_branch(call, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return QueryAttempt.retry(_failure(call, FailureKind.TRANSPORT))
    return None


def _package_page(body: bytes, *, maximum: int) -> PackagesPage:
    document = _document(body)
    records = document.get("results")
    count = document.get("count")
    count = 0 if count is None else count
    if (
        not isinstance(records, list)
        or len(records) > maximum
        or type(count) is not int
        or not 0 <= count <= _MAX_SIGNED_INTEGER
    ):
        raise ValueError("invalid package page")
    packages = []
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("invalid package")
        record_id, name, status = record.get("id"), record.get("name"), record.get("status")
        if (
            not isinstance(record_id, str)
            or not isinstance(name, str)
            or not isinstance(status, str)
            or not _valid_package_id(record_id)
            or not _valid_name(name)
            or status not in _PACKAGE_STATUSES
        ):
            raise ValueError("invalid package")
        packages.append(PackageStatus(record_id, name, status))
    return PackagesPage(tuple(packages), count)


def _role_ids(body: bytes) -> tuple[str, ...]:
    roles = _document(body).get("roles")
    if not isinstance(roles, list):
        raise ValueError("invalid roles")
    ids: list[str] = []
    for role in roles:
        if role is None:
            continue
        if not isinstance(role, dict) or not _string_fields(role, ("id", "type")):
            raise ValueError("invalid role")
        signers = role.get("signers")
        if signers is not None and (
            not isinstance(signers, list)
            or any(
                signer is not None
                and (not isinstance(signer, dict) or not _string_fields(signer, ("email",)))
                for signer in signers
            )
        ):
            raise ValueError("invalid signer")
        if role.get("type") == "SIGNER":
            role_id = role.get("id")
            if not isinstance(role_id, str) or not _valid_package_id(role_id):
                raise ValueError("invalid signer role ID")
            ids.append(role_id)
    return tuple(ids)


def _confirmed_receipt(body: bytes, expected: object) -> bool:
    try:
        fields = _document(body)
    except ValueError:
        return False
    if fields.get("error") is not None or not _string_fields(fields, ("id", "name", "status")):
        return False
    trashed = fields.get("trashed")
    if trashed is not None and type(trashed) is not bool:
        return False
    record_id = fields.get("id")
    if isinstance(expected, UpdatedPackage):
        return record_id == expected.id and fields.get("name") == expected.name
    if isinstance(expected, TrashedPackage):
        return record_id == expected.id and (trashed is True or fields.get("status") == "TRASH")
    if isinstance(expected, DeletedPackage):
        return record_id == expected.id
    return isinstance(expected, SignerRoleID) and record_id == expected.role_id


def _created_package(body: bytes) -> CreatedPackage | None:
    record_id = _created_id(body)
    return CreatedPackage(record_id) if _valid_package_id(record_id) else None


def _added_signer(body: bytes, *, role_id: str) -> SignerRoleID | None:
    return SignerRoleID(role_id) if _created_id(body) == role_id else None


def _created_id(body: bytes) -> str:
    try:
        fields = _document(body)
    except ValueError:
        return ""
    value = fields.get("id")
    return value if isinstance(value, str) and fields.get("error") is None else ""


def _definite_refusal(response: _Exchange) -> bool:
    if response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        fields = _document(response.body)
    except ValueError:
        return False
    if "id" in fields or "status" in fields:
        return False
    error = fields.get("error")
    nested = error.get("message") if isinstance(error, dict) else None
    return any(isinstance(message, str) and message.strip() for message in (nested, fields.get("message")))


def _document(body: bytes) -> dict[str, Any]:
    value = json.loads(body)
    if not isinstance(value, dict):
        raise ValueError("invalid provider response")
    return value


def _string_fields(fields: dict[str, Any], names: tuple[str, ...]) -> bool:
    return all(fields.get(name) is None or isinstance(fields[name], str) for name in names)


def _valid_name(name: str) -> bool:
    return (
        0 < len(name.encode()) <= 256 and name.strip() == name and not any(char in name for char in "\r\n\0")
    )


def _valid_signer(input: AddSignerInput | UpdateSignerInput) -> bool:
    email = input.email
    return (
        _valid_package_id(input.package_id)
        and _valid_package_id(input.role_id)
        and len(email.encode()) <= 320
        and email.count("@") == 1
        and not any(char in email for char in "\r\n\0")
        and _valid_name(input.first_name)
        and _valid_name(input.last_name)
    )


def _signer_body(input: AddSignerInput | UpdateSignerInput) -> dict[str, Any]:
    return {
        "id": input.role_id,
        "name": input.role_id,
        "type": "SIGNER",
        "signers": [{"email": input.email, "firstName": input.first_name, "lastName": input.last_name}],
    }


def _package_path(package_id: str) -> str:
    return "/packages/" + quote(package_id, safe="")


def _role_path(package_id: str, role_id: str) -> str:
    return _package_path(package_id) + "/roles/" + quote(role_id, safe="")


def _failure(call: Call, kind: FailureKind) -> Failure:
    return Failure(
        kind, "onespan-sign", call.operation.operation_id, "OneSpan Sign request failed: " + kind.value
    )


def _query_branch(call: Call, branch: str, empty: _Output, kind: FailureKind) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind))


def _mutation_branch(call: Call, branch: str, empty: _Output, kind: FailureKind) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind))


def _mutation_retry(call: Call, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(call, kind), delay)


def _unknown(
    call: Call, empty: _Output, can_resend: bool, kind: FailureKind, delay: float = 0
) -> MutationAttempt[_Output]:
    if can_resend:
        return _mutation_retry(call, kind, delay)
    return MutationAttempt.uncertain(empty, _failure(call, kind), Receipt())
