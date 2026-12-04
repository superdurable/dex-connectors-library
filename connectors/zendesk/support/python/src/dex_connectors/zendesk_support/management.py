# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Zendesk ticket administration and user and organization operations."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Generic, Protocol, TypeVar, cast
from urllib.parse import quote

from dex_connectors.sdk import (
    Call,
    CallID,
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

from ._generated import definitions as defs
from ._generated import models
from .client import Client, Exchange, bare_email, decode_ticket, decode_ticket_envelope, failure
from .operations import _ZERO_TICKET, _is_definite_refusal, _query_exchange

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Entry = TypeVar("_Entry")
_Document = dict[str, Any]
_MAX_INTEGER = (1 << 63) - 1
_CHECKPOINT = "Zendesk dispatch checkpoint is unavailable"


class _Identified(Protocol):
    @property
    def id(self) -> int: ...


_Resource = TypeVar("_Resource", bound=_Identified)


class _Operation(Generic[_Input, _Output]):
    operation: str
    empty: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Zendesk client is required")
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query definition."""
        return self.contract

    def _defect(self) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            "defect",
            self.empty(),
            Receipt(),
            failure(FailureKind.VALIDATION, self.operation, "Zendesk query input is invalid"),
        )

    async def _read(
        self,
        call: Call,
        path: str,
        branch: str,
        decode: Callable[[_Document], _Output],
        *,
        query: dict[str, str] | None = None,
        has_not_found: bool = False,
    ) -> QueryAttempt[_Output]:
        credentials, problem, _ = await self.client.resolve_write_credentials(call, self.operation)
        if credentials is None:
            return QueryAttempt.branch_result("defect", self.empty(), Receipt(), problem)
        result = await self.client.exchange(call, credentials, self.operation, "GET", path, query=query)
        receipt = self.client.receipt(call, result)
        decision = _query_exchange(result, receipt, self.empty(), has_not_found)
        if decision is not None:
            return cast(QueryAttempt[_Output], decision)
        try:
            value = decode(_document(json.loads(result.body)))
        except (TypeError, ValueError, RecursionError):
            return QueryAttempt.branch_result(
                "invalidResponse",
                self.empty(),
                receipt,
                failure(FailureKind.PROTOCOL, self.operation, "Zendesk returned invalid resource data"),
            )
        return QueryAttempt.branch_result(branch, value, receipt)


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Correlate retries without sending a provider idempotency header."""
        return IdempotencyKey(call_id)

    def _defect(self) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(
            "defect",
            self.empty(),
            Receipt(),
            failure(FailureKind.VALIDATION, self.operation, "Zendesk write input is invalid"),
        )

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(failure(kind, self.operation, message), delay)

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        identity: int,
        branch: str,
        decode: Callable[[Exchange], _Output],
        payload: _Document | None = None,
    ) -> MutationAttempt[_Output]:
        credentials, problem, _ = await self.client.resolve_write_credentials(call, self.operation)
        if credentials is None:
            return MutationAttempt.branch_result("defect", self.empty(), Receipt(), problem)
        result = await self.client.exchange(call, credentials, self.operation, method, path, payload=payload)
        receipt = self.client.receipt(call, result, identity)
        if result.outcome == "success":
            try:
                return MutationAttempt.branch_result(branch, decode(result), receipt)
            except (TypeError, ValueError, RecursionError):
                return self._retry(FailureKind.PROTOCOL, "Zendesk write response is invalid")
        assert result.failure is not None
        if result.outcome == "retry":
            return MutationAttempt.retry(result.failure, result.retry_after)
        if result.outcome == "defect":
            return MutationAttempt.branch_result("defect", self.empty(), receipt, result.failure)
        if not _definite_new_refusal(result):
            return self._retry(
                FailureKind.AVAILABILITY, "Zendesk write outcome is unconfirmed", result.retry_after
            )
        return MutationAttempt.branch_result(
            "notFound" if result.outcome == "notFound" else "providerRejected",
            self.empty(),
            receipt,
            result.failure,
        )


@dataclass(frozen=True, slots=True)
class _ExternalReadback(Generic[_Resource]):
    path: str
    query: dict[str, str]
    decode: Callable[[bytes], Iterable[_Resource]]
    matches_external_id: Callable[[_Resource], bool]


@dataclass(frozen=True, slots=True)
class _Creation(Generic[_Resource, _Output]):
    method: str
    path: str
    status: int
    branch: str
    id_path: Callable[[str], str]
    decode: Callable[[bytes], _Resource]
    convert: Callable[[_Resource], _Output]
    matches: Callable[[_Resource], bool]
    payload: _Document | None = None
    external: _ExternalReadback[_Resource] | None = None
    has_not_found: bool = False


class _Limited(_Mutation[_Input, _Output]):
    async def _create(
        self,
        call: Call,
        request: _Creation[_Resource, _Output],
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                self.empty(),
                Receipt(),
                failure(FailureKind.LOCAL_DEFECT, self.operation, _CHECKPOINT),
            )
        decision = await fence.decide()
        prior = decision.prior_send_upper_bound
        credentials, problem, terminal = await self.client.resolve_write_credentials(call, self.operation)
        if credentials is None:
            assert problem is not None
            if decision.kind == DecisionKind.SEND_ALLOWED and prior == 0:
                try:
                    await fence.record_not_sent()
                except (CheckpointError, DispatchNotAllowedError):
                    # A credential failure prevented the write from starting.
                    pass
            if prior and decision.kind == DecisionKind.READ_BACK_REQUIRED and terminal:
                return MutationAttempt.uncertain(
                    self.empty(), problem, self.client.receipt(call, Exchange("retry"))
                )
            if prior or not terminal:
                return MutationAttempt.retry(problem)
            return MutationAttempt.branch_result("defect", self.empty(), Receipt(), problem)

        marker = decision.marker
        if marker is not None and marker.provider_id and marker.call_id == call.id:
            read = await self.client.exchange(
                call, credentials, self.operation, "GET", request.id_path(marker.provider_id)
            )
            entity = _matching_resource(read, request)
            if entity is not None:
                return self._created(call, read, request, entity)
            return self._retry(FailureKind.AVAILABILITY, "Zendesk ID read-back is unavailable")
        if prior and request.external is not None:
            lookup = request.external
            read = await self.client.exchange(
                call, credentials, self.operation, "GET", lookup.path, query=lookup.query
            )
            if read.outcome != "success":
                return self._retry(
                    FailureKind.AVAILABILITY, "Zendesk external ID read-back is unavailable", read.retry_after
                )
            try:
                for entity in lookup.decode(read.body):
                    if request.matches(entity):
                        return self._created(call, read, request, entity)
                    if lookup.matches_external_id(entity):
                        return self._retry(
                            FailureKind.CONFLICT, "Zendesk external ID belongs to an unconfirmed resource"
                        )
            except (TypeError, ValueError, RecursionError):
                return self._retry(FailureKind.AVAILABILITY, "Zendesk external ID read-back is invalid")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, _CHECKPOINT)
        if decision.kind not in (DecisionKind.SEND_ALLOWED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            return MutationAttempt.uncertain(
                self.empty(),
                failure(FailureKind.TRANSPORT, self.operation, "An earlier Zendesk write may have succeeded"),
                self.client.receipt(call, Exchange("retry")),
            )

        async def send(_: datetime) -> Exchange:
            return await self.client.exchange(
                call, credentials, self.operation, request.method, request.path, payload=request.payload
            )

        try:
            result = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._retry(FailureKind.AVAILABILITY, _CHECKPOINT)
        if result.status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, _CHECKPOINT)
            assert result.failure is not None
            return MutationAttempt.retry(result.failure, result.retry_after)
        entity = _matching_resource(result, request) if result.status == request.status else None
        if entity is not None:
            try:
                await fence.record_provider_id(str(entity.id))
            except (CheckpointError, DispatchNotAllowedError):
                # The provider response already identifies the resource.
                pass
            return self._created(call, result, request, entity)
        if not prior and _definite_new_refusal(result):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, _CHECKPOINT)
            branch = (
                "notFound" if request.has_not_found and result.outcome == "notFound" else "providerRejected"
            )
            return MutationAttempt.branch_result(
                branch, self.empty(), self.client.receipt(call, result), result.failure
            )
        return self._retry(FailureKind.TRANSPORT, "Zendesk write outcome is unconfirmed", result.retry_after)

    def _created(
        self,
        call: Call,
        exchange: Exchange,
        request: _Creation[_Resource, _Output],
        entity: _Resource,
    ) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(
            request.branch, request.convert(entity), self.client.receipt(call, exchange, entity.id)
        )


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _definite_new_refusal(result: Exchange) -> bool:
    return (
        _is_definite_refusal(result) and result.has_readable_error and not result.has_other_provider_identity
    )


def _matching_resource(result: Exchange, request: _Creation[_Resource, _Output]) -> _Resource | None:
    if result.outcome != "success":
        return None
    try:
        value = request.decode(result.body)
        return value if request.matches(value) else None
    except (TypeError, ValueError, RecursionError):
        return None


def _document(value: object) -> _Document:
    if not isinstance(value, dict):
        raise ValueError("Zendesk response is not an object")
    return cast(_Document, value)


def _array(value: object) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError("Zendesk response is missing an array")
    return value


def _string(value: object) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Zendesk field is not a string")
    return value


def _strings(value: object) -> tuple[str, ...]:
    return () if value is None else tuple(_string(item) for item in _array(value))


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -_MAX_INTEGER - 1 <= value <= _MAX_INTEGER:
        raise ValueError("Zendesk field is not a signed 64-bit integer")
    return value


def _boolean(value: object) -> bool:
    if value is None:
        return False
    if type(value) is not bool:
        raise ValueError("Zendesk field is not a boolean")
    return value


def _positive_id(value: object) -> bool:
    return type(value) is int and 0 < value <= _MAX_INTEGER


def _nonnegative(value: object) -> int:
    count = _integer(value)
    if count < 0:
        raise ValueError("Zendesk count is negative")
    return count


def _page_query(size: int, cursor: str) -> tuple[int, dict[str, str]] | None:
    if (
        type(size) is not int
        or not 0 <= size <= 100
        or len(cursor.encode()) > 2048
        or any(char in cursor for char in "\r\n\t")
    ):
        return None
    size = size or 25
    query = {"page[size]": str(size)}
    if cursor:
        query["page[after]"] = cursor
    return size, query


def _page(
    document: _Document,
    field: str,
    size: int,
    decode: Callable[[Any], _Entry],
) -> tuple[tuple[_Entry, ...], str]:
    items = _array(document.get(field))
    meta = _document({} if document.get("meta") is None else document["meta"])
    has_more = _boolean(meta.get("has_more"))
    cursor = _string(meta.get("after_cursor"))
    if len(items) > size or (has_more and not cursor):
        raise ValueError("Zendesk cursor page is unconfirmed")
    return tuple(decode(item) for item in items), cursor if has_more else ""


def _user(value: Any) -> models.User:
    row = _document(value)
    identity, name = _integer(row.get("id")), _string(row.get("name"))
    if not _positive_id(identity) or not name.strip():
        raise ValueError("Zendesk user is missing its ID or name")
    return models.User(
        identity,
        name,
        _string(row.get("email")),
        _string(row.get("external_id")),
        _string(row.get("role")),
        _integer(row.get("organization_id")),
        _string(row.get("phone")),
        _strings(row.get("tags")),
        _boolean(row.get("suspended")),
    )


def _organization(value: Any) -> models.Organization:
    row = _document(value)
    identity, name = _integer(row.get("id")), _string(row.get("name"))
    if not _positive_id(identity) or not name.strip():
        raise ValueError("Zendesk organization is missing its ID or name")
    return models.Organization(
        identity,
        name,
        _string(row.get("external_id")),
        _strings(row.get("domain_names")),
        _strings(row.get("tags")),
        _integer(row.get("group_id")),
        _boolean(row.get("shared_tickets")),
        _boolean(row.get("shared_comments")),
    )


def _ticket_field(value: Any) -> models.TicketField:
    row = _document(value)
    identity, title, kind = _integer(row.get("id")), _string(row.get("title")), _string(row.get("type"))
    if not _positive_id(identity) or not title.strip() or not kind.strip():
        raise ValueError("Zendesk ticket field is missing its ID, title, or type")
    return models.TicketField(
        identity, title, kind, _boolean(row.get("active")), _boolean(row.get("required"))
    )


def _read_entity(
    document: _Document,
    name: str,
    decode: Callable[[Any], _Resource],
    expected_id: int,
) -> _Resource:
    entity = decode(document.get(name))
    if entity.id != expected_id:
        raise ValueError("Zendesk returned a different resource")
    return entity


def _no_content(result: Exchange, output: _Output) -> _Output:
    if result.status != 204:
        raise ValueError("Zendesk did not acknowledge deletion")
    return output


def _domains(value: Iterable[str] | None) -> bool:
    return value is None or all(
        domain.strip() and len(domain.encode()) <= 255 and not any(char in domain for char in " \r\n\t")
        for domain in value
    )


def _external_id(value: str, call: Call) -> str:
    return value or f"dex-{call.id}"


def _valid_external_id(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 255 and not any(char in value for char in "\r\n\t")


def _equal_fold(first: str, second: str) -> bool:
    return len(first) == len(second) and first.casefold() == second.casefold()


def _empty_recovery() -> models.RecoverSuspendedTicketOutput:
    return models.RecoverSuspendedTicketOutput(_ZERO_TICKET)


class ListTicketsOperation(_Query[models.ListTicketsInput, models.ListTicketsOutput]):
    """List one bounded cursor page of tickets available to the agent."""

    operation = "listTickets"
    contract = defs.LIST_TICKETS_DEFINITION
    empty = models.ListTicketsOutput

    async def invoke(
        self, call: Call, input: models.ListTicketsInput
    ) -> QueryAttempt[models.ListTicketsOutput]:
        """Execute listTickets inside a Dex Step."""
        pagination = _page_query(input.page_size, input.cursor)
        if pagination is None:
            return self._defect()
        size, query = pagination
        return await self._read(
            call,
            "/tickets",
            "listed",
            lambda row: models.ListTicketsOutput(
                *_page(
                    row, "tickets", size, lambda wire: decode_ticket(wire, self.client.agent_ticket_url)[0]
                )
            ),
            query=query,
        )


class DeleteTicketOperation(_Mutation[models.DeleteTicketInput, models.DeleteTicketOutput]):
    """Soft-delete one ticket by ID when the connection has delete permission."""

    operation = "deleteTicket"
    contract = defs.DELETE_TICKET_DEFINITION
    empty = models.DeleteTicketOutput

    async def invoke(
        self, call: Call, input: models.DeleteTicketInput
    ) -> MutationAttempt[models.DeleteTicketOutput]:
        """Execute deleteTicket inside a Dex Step."""
        identity = input.ticket_id
        if not _positive_id(identity):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            f"/tickets/{identity}",
            identity,
            "deleted",
            lambda result: _no_content(result, models.DeleteTicketOutput(identity)),
        )


class RecoverSuspendedTicketOperation(
    _Limited[models.RecoverSuspendedTicketInput, models.RecoverSuspendedTicketOutput]
):
    """Recover one suspended ticket, assigning the authenticated agent as requester."""

    operation = "recoverSuspendedTicket"
    contract = defs.RECOVER_SUSPENDED_TICKET_DEFINITION
    empty = staticmethod(_empty_recovery)

    async def invoke(
        self, call: Call, input: models.RecoverSuspendedTicketInput
    ) -> MutationAttempt[models.RecoverSuspendedTicketOutput]:
        """Execute recoverSuspendedTicket inside a Dex Step."""
        identity = input.suspended_ticket_id
        if not _positive_id(identity):
            return self._defect()
        return await self._create(
            call,
            _Creation(
                "PUT",
                f"/suspended_tickets/{identity}/recover",
                200,
                "recovered",
                lambda provider_id: "/tickets/" + provider_id,
                lambda wire: decode_ticket_envelope(wire, self.client.agent_ticket_url)[0],
                models.RecoverSuspendedTicketOutput,
                lambda ticket: True,
                has_not_found=True,
            ),
        )


class ListTicketFieldsOperation(_Query[models.ListTicketFieldsInput, models.ListTicketFieldsOutput]):
    """List one cursor page of system and custom ticket fields visible to the agent."""

    operation = "listTicketFields"
    contract = defs.LIST_TICKET_FIELDS_DEFINITION
    empty = models.ListTicketFieldsOutput

    async def invoke(
        self, call: Call, input: models.ListTicketFieldsInput
    ) -> QueryAttempt[models.ListTicketFieldsOutput]:
        """Execute listTicketFields inside a Dex Step."""
        pagination = _page_query(input.page_size, input.cursor)
        if pagination is None:
            return self._defect()
        size, query = pagination
        return await self._read(
            call,
            "/ticket_fields",
            "listed",
            lambda row: models.ListTicketFieldsOutput(*_page(row, "ticket_fields", size, _ticket_field)),
            query=query,
        )


class GetTicketFieldOperation(_Query[models.GetTicketFieldInput, models.GetTicketFieldOutput]):
    """Read one ticket field by its numeric Zendesk ID."""

    operation = "getTicketField"
    contract = defs.GET_TICKET_FIELD_DEFINITION
    empty = models.GetTicketFieldOutput

    async def invoke(
        self, call: Call, input: models.GetTicketFieldInput
    ) -> QueryAttempt[models.GetTicketFieldOutput]:
        """Execute getTicketField inside a Dex Step."""
        identity = input.field_id
        if not _positive_id(identity):
            return self._defect()
        return await self._read(
            call,
            f"/ticket_fields/{identity}",
            "found",
            lambda row: models.GetTicketFieldOutput(
                _read_entity(row, "ticket_field", _ticket_field, identity)
            ),
            has_not_found=True,
        )


class ListUsersOperation(_Query[models.ListUsersInput, models.ListUsersOutput]):
    """List one cursor page of users visible to the authenticated agent."""

    operation = "listUsers"
    contract = defs.LIST_USERS_DEFINITION
    empty = models.ListUsersOutput

    async def invoke(self, call: Call, input: models.ListUsersInput) -> QueryAttempt[models.ListUsersOutput]:
        """Execute listUsers inside a Dex Step."""
        pagination = _page_query(input.page_size, input.cursor)
        if pagination is None:
            return self._defect()
        size, query = pagination
        return await self._read(
            call,
            "/users",
            "listed",
            lambda row: models.ListUsersOutput(*_page(row, "users", size, _user)),
            query=query,
        )


class GetUserOperation(_Query[models.GetUserInput, models.GetUserOutput]):
    """Read one user by numeric Zendesk ID."""

    operation = "getUser"
    contract = defs.GET_USER_DEFINITION
    empty = models.GetUserOutput

    async def invoke(self, call: Call, input: models.GetUserInput) -> QueryAttempt[models.GetUserOutput]:
        """Execute getUser inside a Dex Step."""
        identity = input.user_id
        if not _positive_id(identity):
            return self._defect()
        return await self._read(
            call,
            f"/users/{identity}",
            "found",
            lambda row: models.GetUserOutput(_read_entity(row, "user", _user, identity)),
            has_not_found=True,
        )


class SearchUsersOperation(_Query[models.SearchUsersInput, models.SearchUsersOutput]):
    """Search users by a nonempty Zendesk query using offset pagination."""

    operation = "searchUsers"
    contract = defs.SEARCH_USERS_DEFINITION
    empty = models.SearchUsersOutput

    async def invoke(
        self, call: Call, input: models.SearchUsersInput
    ) -> QueryAttempt[models.SearchUsersOutput]:
        """Execute searchUsers inside a Dex Step."""
        text = input.query.strip()
        if (
            not text
            or len(text.encode()) > 512
            or "\r" in text
            or "\n" in text
            or not 0 <= input.page <= 400
            or not 0 <= input.page_size <= 100
        ):
            return self._defect()
        page, size = input.page or 1, input.page_size or 25
        if page * size > 10000:
            return self._defect()

        def decode(document: _Document) -> models.SearchUsersOutput:
            rows = _array(document.get("users"))
            next_page = _string(document.get("next_page"))
            if len(rows) > size:
                raise ValueError("Zendesk returned too many users")
            return models.SearchUsersOutput(
                tuple(_user(row) for row in rows), page + 1 if next_page and page * size < 10000 else 0
            )

        return await self._read(
            call,
            "/users/search",
            "searched",
            decode,
            query={"query": text, "page": str(page), "per_page": str(size)},
        )


class CreateUserOperation(_Limited[models.CreateUserInput, models.CreateUserOutput]):
    """Create an end user. A blank external ID enables read-back by Dex call ID."""

    operation = "createUser"
    contract = defs.CREATE_USER_DEFINITION
    empty = models.CreateUserOutput

    async def invoke(
        self, call: Call, input: models.CreateUserInput
    ) -> MutationAttempt[models.CreateUserOutput]:
        """Execute createUser inside a Dex Step."""
        external_id = _external_id(input.external_id, call)
        if not input.name.strip() or not bare_email(input.email) or not _valid_external_id(external_id):
            return self._defect()
        payload = {
            "user": {"name": input.name, "email": input.email, "external_id": external_id, "role": "end-user"}
        }
        lookup = (
            None
            if input.external_id
            else _ExternalReadback(
                "/users",
                {"external_id": external_id, "page[size]": "2"},
                lambda wire: _page(_json_document(wire), "users", 2, _user)[0],
                lambda user: _equal_fold(user.external_id, external_id),
            )
        )
        return await self._create(
            call,
            _Creation(
                "POST",
                "/users",
                201,
                "created",
                lambda identity: "/users/" + quote(identity, safe="$&+:=@"),
                lambda wire: _user(_json_document(wire).get("user")),
                models.CreateUserOutput,
                lambda user: (
                    _equal_fold(user.external_id, external_id)
                    and user.name == input.name
                    and _equal_fold(user.email, input.email)
                ),
                payload,
                lookup,
            ),
        )


class UpdateUserOperation(_Mutation[models.UpdateUserInput, models.UpdateUserOutput]):
    """Replace selected end-user profile fields by user ID."""

    operation = "updateUser"
    contract = defs.UPDATE_USER_DEFINITION
    empty = models.UpdateUserOutput

    async def invoke(
        self, call: Call, input: models.UpdateUserInput
    ) -> MutationAttempt[models.UpdateUserOutput]:
        """Execute updateUser inside a Dex Step."""
        update = _replacement(name=input.name, phone=input.phone, tags=input.tags, suspended=input.suspended)
        if (
            not _positive_id(input.user_id)
            or not update
            or (input.name is not None and not input.name.strip())
            or not _valid_tags(input.tags)
        ):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            f"/users/{input.user_id}",
            input.user_id,
            "updated",
            lambda result: models.UpdateUserOutput(
                _read_entity(_json_document(result.body), "user", _user, input.user_id)
            ),
            payload={"user": update},
        )


class DeleteUserOperation(_Mutation[models.DeleteUserInput, models.DeleteUserOutput]):
    """Delete one user by ID; Zendesk does not allow recovery."""

    operation = "deleteUser"
    contract = defs.DELETE_USER_DEFINITION
    empty = models.DeleteUserOutput

    async def invoke(
        self, call: Call, input: models.DeleteUserInput
    ) -> MutationAttempt[models.DeleteUserOutput]:
        """Execute deleteUser inside a Dex Step."""
        identity = input.user_id
        if not _positive_id(identity):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            f"/users/{identity}",
            identity,
            "deleted",
            lambda result: _deleted_user(result, identity),
        )


class ListOrganizationsOperation(_Query[models.ListOrganizationsInput, models.ListOrganizationsOutput]):
    """List one cursor page of organizations visible to the connection's agent."""

    operation = "listOrganizations"
    contract = defs.LIST_ORGANIZATIONS_DEFINITION
    empty = models.ListOrganizationsOutput

    async def invoke(
        self, call: Call, input: models.ListOrganizationsInput
    ) -> QueryAttempt[models.ListOrganizationsOutput]:
        """Execute listOrganizations inside a Dex Step."""
        pagination = _page_query(input.page_size, input.cursor)
        if pagination is None:
            return self._defect()
        size, query = pagination
        return await self._read(
            call,
            "/organizations",
            "listed",
            lambda row: models.ListOrganizationsOutput(*_page(row, "organizations", size, _organization)),
            query=query,
        )


class CountOrganizationsOperation(_Query[models.CountOrganizationsInput, models.CountOrganizationsOutput]):
    """Read Zendesk's approximate organization count."""

    operation = "countOrganizations"
    contract = defs.COUNT_ORGANIZATIONS_DEFINITION
    empty = models.CountOrganizationsOutput

    async def invoke(
        self, call: Call, input: models.CountOrganizationsInput
    ) -> QueryAttempt[models.CountOrganizationsOutput]:
        """Execute countOrganizations inside a Dex Step."""
        return await self._read(
            call,
            "/organizations/count",
            "counted",
            lambda row: models.CountOrganizationsOutput(*_counts(row, "count", "value")),
        )


class GetOrganizationOperation(_Query[models.GetOrganizationInput, models.GetOrganizationOutput]):
    """Read one organization by its numeric Zendesk ID."""

    operation = "getOrganization"
    contract = defs.GET_ORGANIZATION_DEFINITION
    empty = models.GetOrganizationOutput

    async def invoke(
        self, call: Call, input: models.GetOrganizationInput
    ) -> QueryAttempt[models.GetOrganizationOutput]:
        """Execute getOrganization inside a Dex Step."""
        identity = input.organization_id
        if not _positive_id(identity):
            return self._defect()
        return await self._read(
            call,
            f"/organizations/{identity}",
            "found",
            lambda row: models.GetOrganizationOutput(
                _read_entity(row, "organization", _organization, identity)
            ),
            has_not_found=True,
        )


class GetOrganizationRelatedOperation(
    _Query[models.GetOrganizationRelatedInput, models.GetOrganizationRelatedOutput]
):
    """Read ticket and user counts related to one organization."""

    operation = "getOrganizationRelated"
    contract = defs.GET_ORGANIZATION_RELATED_DEFINITION
    empty = models.GetOrganizationRelatedOutput

    async def invoke(
        self, call: Call, input: models.GetOrganizationRelatedInput
    ) -> QueryAttempt[models.GetOrganizationRelatedOutput]:
        """Execute getOrganizationRelated inside a Dex Step."""
        identity = input.organization_id
        if not _positive_id(identity):
            return self._defect()
        return await self._read(
            call,
            f"/organizations/{identity}/related",
            "found",
            lambda row: models.GetOrganizationRelatedOutput(
                *_counts(row, "organization_related", "tickets_count", "users_count")
            ),
            has_not_found=True,
        )


class ListUserOrganizationsOperation(
    _Query[models.ListUserOrganizationsInput, models.ListUserOrganizationsOutput]
):
    """List one cursor page of organizations associated with a user."""

    operation = "listUserOrganizations"
    contract = defs.LIST_USER_ORGANIZATIONS_DEFINITION
    empty = models.ListUserOrganizationsOutput

    async def invoke(
        self, call: Call, input: models.ListUserOrganizationsInput
    ) -> QueryAttempt[models.ListUserOrganizationsOutput]:
        """Execute listUserOrganizations inside a Dex Step."""
        pagination = _page_query(input.page_size, input.cursor)
        if pagination is None or not _positive_id(input.user_id):
            return self._defect()
        size, query = pagination
        return await self._read(
            call,
            f"/users/{input.user_id}/organizations",
            "listed",
            lambda row: models.ListUserOrganizationsOutput(*_page(row, "organizations", size, _organization)),
            query=query,
            has_not_found=True,
        )


class GetUserRelatedOperation(_Query[models.GetUserRelatedInput, models.GetUserRelatedOutput]):
    """Read ticket and subscription counts related to one user."""

    operation = "getUserRelated"
    contract = defs.GET_USER_RELATED_DEFINITION
    empty = models.GetUserRelatedOutput

    async def invoke(
        self, call: Call, input: models.GetUserRelatedInput
    ) -> QueryAttempt[models.GetUserRelatedOutput]:
        """Execute getUserRelated inside a Dex Step."""
        identity = input.user_id
        if not _positive_id(identity):
            return self._defect()
        return await self._read(
            call,
            f"/users/{identity}/related",
            "found",
            lambda row: models.GetUserRelatedOutput(
                *_counts(
                    row,
                    "user_related",
                    "assigned_tickets",
                    "requested_tickets",
                    "ccd_tickets",
                    "organization_subscriptions",
                )
            ),
            has_not_found=True,
        )


class CreateOrganizationOperation(_Limited[models.CreateOrganizationInput, models.CreateOrganizationOutput]):
    """Create an organization. A blank external ID enables read-back by Dex call ID."""

    operation = "createOrganization"
    contract = defs.CREATE_ORGANIZATION_DEFINITION
    empty = models.CreateOrganizationOutput

    async def invoke(
        self, call: Call, input: models.CreateOrganizationInput
    ) -> MutationAttempt[models.CreateOrganizationOutput]:
        """Execute createOrganization inside a Dex Step."""
        external_id = _external_id(input.external_id, call)
        if not input.name.strip() or not _valid_external_id(external_id) or not _domains(input.domain_names):
            return self._defect()
        payload = {
            "organization": _replacement(
                name=input.name, external_id=external_id, domain_names=input.domain_names
            )
        }
        lookup = (
            None
            if input.external_id
            else _ExternalReadback(
                "/organizations/search",
                {"external_id": external_id},
                lambda wire: (
                    _organization(row) for row in _array(_json_document(wire).get("organizations"))
                ),
                lambda organization: _equal_fold(organization.external_id, external_id),
            )
        )
        return await self._create(
            call,
            _Creation(
                "POST",
                "/organizations",
                201,
                "created",
                lambda identity: "/organizations/" + quote(identity, safe="$&+:=@"),
                lambda wire: _organization(_json_document(wire).get("organization")),
                models.CreateOrganizationOutput,
                lambda organization: (
                    _equal_fold(organization.external_id, external_id) and organization.name == input.name
                ),
                payload,
                lookup,
            ),
        )


class UpdateOrganizationOperation(_Mutation[models.UpdateOrganizationInput, models.UpdateOrganizationOutput]):
    """Replace selected organization fields by numeric ID."""

    operation = "updateOrganization"
    contract = defs.UPDATE_ORGANIZATION_DEFINITION
    empty = models.UpdateOrganizationOutput

    async def invoke(
        self, call: Call, input: models.UpdateOrganizationInput
    ) -> MutationAttempt[models.UpdateOrganizationOutput]:
        """Execute updateOrganization inside a Dex Step."""
        update = _replacement(
            name=input.name,
            domain_names=input.domain_names,
            tags=input.tags,
            group_id=input.group_id,
            shared_tickets=input.shared_tickets,
            shared_comments=input.shared_comments,
        )
        if (
            not _positive_id(input.organization_id)
            or not update
            or (input.name is not None and not input.name.strip())
            or not _domains(input.domain_names)
            or (input.group_id is not None and not _positive_id(input.group_id))
        ):
            return self._defect()
        return await self._write(
            call,
            "PUT",
            f"/organizations/{input.organization_id}",
            input.organization_id,
            "updated",
            lambda result: models.UpdateOrganizationOutput(
                _read_entity(
                    _json_document(result.body), "organization", _organization, input.organization_id
                )
            ),
            payload={"organization": update},
        )


class DeleteOrganizationOperation(_Mutation[models.DeleteOrganizationInput, models.DeleteOrganizationOutput]):
    """Delete one organization by numeric ID."""

    operation = "deleteOrganization"
    contract = defs.DELETE_ORGANIZATION_DEFINITION
    empty = models.DeleteOrganizationOutput

    async def invoke(
        self, call: Call, input: models.DeleteOrganizationInput
    ) -> MutationAttempt[models.DeleteOrganizationOutput]:
        """Execute deleteOrganization inside a Dex Step."""
        identity = input.organization_id
        if not _positive_id(identity):
            return self._defect()
        return await self._write(
            call,
            "DELETE",
            f"/organizations/{identity}",
            identity,
            "deleted",
            lambda result: _no_content(result, models.DeleteOrganizationOutput(identity)),
        )


def _json_document(body: bytes) -> _Document:
    return _document(json.loads(body))


def _counts(row: _Document, envelope: str, *fields: str) -> tuple[int, ...]:
    document = _document(row.get(envelope))
    return tuple(_nonnegative(document.get(field)) for field in fields)


def _valid_tags(tags: Iterable[str] | None) -> bool:
    return tags is None or all(tag.strip() and len(tag.encode()) <= 255 for tag in tags)


def _replacement(**fields: object) -> _Document:
    return {name: value for name, value in fields.items() if value is not None}


def _deleted_user(result: Exchange, identity: int) -> models.DeleteUserOutput:
    user = _document(_json_document(result.body).get("user"))
    if result.status != 200 or _integer(user.get("id")) != identity or user.get("active") is not False:
        raise ValueError("Zendesk did not confirm the user deletion")
    return models.DeleteUserOutput(identity)
