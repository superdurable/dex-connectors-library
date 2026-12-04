# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""SendGrid contacts, lists, and transactional mail."""

import ipaddress
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Generic, TypeVar
from urllib.parse import parse_qs, quote, urlsplit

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
    CREATE_LIST_DEFINITION,
    DELETE_CONTACT_DEFINITION,
    DELETE_LIST_DEFINITION,
    GET_CONTACT_DEFINITION,
    GET_LIST_DEFINITION,
    LIST_CONTACTS_DEFINITION,
    LIST_LISTS_DEFINITION,
    SEARCH_CONTACTS_DEFINITION,
    SEND_MAIL_DEFINITION,
    UPDATE_LIST_DEFINITION,
    UPSERT_CONTACT_DEFINITION,
)
from .client import Client, _Exchange
from .models import (
    Contact,
    ContactIDInput,
    ContactJobOutput,
    CreateListInput,
    DeletedListOutput,
    ListContactsInput,
    ListIDInput,
    ListListsInput,
    ListListsOutput,
    MarketingList,
    SearchContactsInput,
    SearchContactsOutput,
    SendMailInput,
    SendMailOutput,
    UpdateListInput,
    UpsertContactInput,
)

Input = TypeVar("Input")
Output = TypeVar("Output")
_CONTACTS = "/v3/marketing/contacts"
_LISTS = "/v3/marketing/lists"
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_DOT_ATOM = re.compile(
    r"""(?:[A-Za-z0-9!#$%&'*+/=?^_`{|}~\-]|[^\x00-\x7f])+(?:\.(?:[A-Za-z0-9!#$%&'*+/=?^_`{|}~\-]|[^\x00-\x7f])+)*\Z"""
)


@dataclass(frozen=True, slots=True)
class _Request:
    method: str
    path: str
    parameters: dict[str, str] | None = None
    payload: dict[str, Any] | None = None


class _MarketingQuery(Generic[Input, Output]):
    _definition: QueryDefinition
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Request]
    _decode: Callable[[bytes, Input], Output]
    _success: str
    _not_found = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SendGrid client is required")
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: Input) -> QueryAttempt[Output]:
        """Validate the input and make one Marketing API request."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            request = self._request(input)
        except ValueError:
            return QueryAttempt.branch_result(
                "defect", empty, Receipt(), _failure(operation, FailureKind.VALIDATION)
            )
        return await self._client.invoke_query(
            call,
            operation,
            self._success,
            request.method,
            request.path,
            request.parameters or {},
            _encode(request.payload),
            empty,
            lambda body: self._decode(body, input),
            not_found=self._not_found,
        )


class _MarketingMutation(Generic[Input, Output]):
    _definition: MutationDefinition
    _empty: Callable[[], Output]
    _request: Callable[[Input], _Request]
    _decode: Callable[[bytes, Input], Output]
    _success: str
    _accepted: int
    _not_found = False

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("SendGrid client is required")
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest Mutation contract and retry policy."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: Input) -> IdempotencyKey:
        """Return the stable Dex receipt identity."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: Input) -> MutationAttempt[Output]:
        """Validate the mutation and classify a bounded provider attempt."""
        operation = self._definition.operation.operation_id
        empty = self._empty()
        try:
            request = self._request(input)
            body = _encode(request.payload)
        except ValueError:
            return _branch(operation, "defect", empty, FailureKind.VALIDATION)
        if operation in ("createList", "sendMail"):
            return await self._limited(call, operation, request, body, input, empty)
        response = await self._client._request(
            call, request.method, request.path, request.parameters or {}, body
        )
        if response.error == "credential":
            return _branch(operation, "defect", empty, FailureKind.AUTHENTICATION)
        status = response.status
        if status == 429:
            kind = FailureKind.AVAILABILITY if operation == "deleteContact" else FailureKind.RATE_LIMIT
            return _retry(operation, kind, response.retry_after)
        if status >= 500 or response.error == "request" or (status == 408 and operation != "deleteContact"):
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        if status != self._accepted:
            if _refused(status, response.body):
                if status == 404 and self._not_found:
                    return _branch(operation, "notFound", empty, FailureKind.NOT_FOUND)
                return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            return _retry(operation, FailureKind.TRANSPORT)
        if response.error:
            if operation == "deleteContact":
                return _retry(operation, FailureKind.TRANSPORT)
            return _retry(
                operation,
                FailureKind.RESPONSE_TOO_LARGE if response.error == "too_large" else FailureKind.AVAILABILITY,
            )
        try:
            result = self._decode(response.body, input)
        except ValueError:
            return _retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result(self._success, result, _receipt(call))

    async def _limited(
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
        marker = decision.marker
        if operation == "createList" and marker and marker.provider_id:
            return await self._confirm_list(call, input, empty, marker.provider_id)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain(call, operation, empty)

        async def send(deadline: datetime) -> _Exchange:
            return await self._client._request(call, request.method, request.path, {}, body, deadline)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return _retry(operation, FailureKind.AVAILABILITY)
        if response.status in (429, 503) or response.error == "credential":
            if not await _record_can_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            return _retry(operation, FailureKind.AVAILABILITY, response.retry_after)
        prior = decision.prior_send_upper_bound
        at_cap = prior + 1 >= call.max_sends
        if response.error or (
            response.status != self._accepted and not _refused(response.status, response.body)
        ):
            return _uncertain(call, operation, empty) if at_cap else _retry(operation, FailureKind.TRANSPORT)
        if response.status != self._accepted:
            if not await _record_can_resend(fence):
                return _retry(operation, FailureKind.AVAILABILITY)
            if not prior:
                return _branch(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
            return (
                _retry(operation, FailureKind.TRANSPORT)
                if prior < call.max_sends
                else _uncertain(call, operation, empty)
            )
        try:
            result = self._decode(response.body, input)
        except ValueError:
            return _uncertain(call, operation, empty) if at_cap else _retry(operation, FailureKind.PROTOCOL)
        provider_id = result.id if isinstance(result, MarketingList) else ""
        if provider_id:
            try:
                await fence.record_provider_id(provider_id)
            except (CheckpointError, DispatchNotAllowedError):
                return _retry(operation, FailureKind.AVAILABILITY)
        return MutationAttempt.branch_result(self._success, result, _receipt(call, provider_id))

    async def _confirm_list(
        self, call: Call, input: Input, empty: Output, identity: str
    ) -> MutationAttempt[Output]:
        response = await self._client._request(call, "GET", _LISTS + "/" + _escape_path(identity), {}, None)
        if not response.error and response.status == 200:
            try:
                result = self._decode(response.body, input)
                if isinstance(result, MarketingList) and result.id == identity:
                    return MutationAttempt.branch_result(self._success, result, _receipt(call, identity))
            except ValueError:
                pass
        return _uncertain(call, "createList", empty)


async def _record_can_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _receipt(call: Call, object_id: str = "") -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="sendgrid",
        provider_object_id=object_id,
    )


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "sendgrid", operation, "SendGrid " + kind.value.lower().replace("_", " "))


def _branch(operation: str, branch: str, empty: Output, kind: FailureKind) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)


def _uncertain(call: Call, operation: str, empty: Output) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.TRANSPORT), _receipt(call))


def _encode(body: dict[str, Any] | None) -> bytes | None:
    return None if body is None else json.dumps(body, separators=(",", ":"), ensure_ascii=False).encode()


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("expected a provider object")
    return value


def _text(document: dict[str, Any], key: str) -> str:
    value = document.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("expected string")
    return value


def _count(document: dict[str, Any], key: str) -> int:
    value = document.get(key)
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError("expected signed count")
    return value


def _required(value: str) -> str:
    if not value:
        raise ValueError("missing provider field")
    return value


def _id(value: str) -> str:
    if not value or len(value.encode()) > 128 or any(c in value for c in "/?#\r\n"):
        raise ValueError("invalid resource ID")
    return value


def _escape_path(value: str) -> str:
    return quote(value, safe="$&+:=@")


def _named_list(value: str) -> str:
    if not value.strip() or len(value.encode()) > 100:
        raise ValueError("invalid list name")
    return value


def _contact(value: Any) -> Contact:
    data = _object(value)
    return Contact(
        _required(_text(data, "id")),
        _text(data, "email"),
        _text(data, "first_name"),
        _text(data, "last_name"),
    )


def _contacts(body: bytes, limit: int = 0) -> SearchContactsOutput:
    data = _object(json.loads(body))
    result = data.get("result")
    if not isinstance(result, list):
        raise ValueError("missing contacts")
    contacts = tuple(_contact(item) for item in result)
    return SearchContactsOutput(contacts[:limit] if limit else contacts, _count(data, "contact_count"))


def _job(body: bytes, _input: object) -> ContactJobOutput:
    return ContactJobOutput(_required(_text(_object(json.loads(body)), "job_id")))


def _marketing_list(value: Any) -> MarketingList:
    data = _object(value)
    return MarketingList(
        _required(_text(data, "id")), _required(_text(data, "name")), _count(data, "contact_count")
    )


def _created_list(body: bytes, input: CreateListInput) -> MarketingList:
    value = _marketing_list(json.loads(body))
    if value.name != input.name:
        raise ValueError("created list name differs")
    return value


def _lists(body: bytes, _input: ListListsInput) -> ListListsOutput:
    data = _object(json.loads(body))
    result = data.get("result")
    if not isinstance(result, list):
        raise ValueError("missing lists")
    metadata = data.get("_metadata")
    metadata = {} if metadata is None else _object(metadata)
    next_url = _text(metadata, "next")
    next_token = ""
    if next_url:
        parsed = urlsplit(next_url)
        if parsed.scheme not in ("http", "https"):
            raise ValueError("invalid next page URL")
        next_token = _required(parse_qs(parsed.query).get("page_token", [""])[0])
    return ListListsOutput(
        tuple(_marketing_list(item) for item in result), _count(metadata, "count"), next_token
    )


def _refused(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        errors = _object(json.loads(body)).get("errors")
        if not isinstance(errors, list):
            return False
        messages = [_text(_object(item), "message") for item in errors if item is not None]
        return any(message.strip() for message in messages)
    except ValueError:
        return False


def _address(value: str) -> str:
    local, separator, domain = value.rpartition("@")
    if not separator or len(value.encode()) > 254 or _DOT_ATOM.fullmatch(local) is None:
        raise ValueError("invalid mail address")
    if domain.startswith("[") and domain.endswith("]") and "%" not in domain:
        ipaddress.ip_address(domain[1:-1])
    elif _DOT_ATOM.fullmatch(domain) is None:
        raise ValueError("invalid mail domain")
    return value


def _search(input: SearchContactsInput) -> _Request:
    if not input.query.strip() or len(input.query.encode()) > 4096:
        raise ValueError("invalid contact query")
    return _Request("POST", _CONTACTS + "/search", payload={"query": input.query})


def _list_contacts(input: ListContactsInput) -> _Request:
    if type(input.limit) is not int or not 0 <= input.limit <= 50:
        raise ValueError("invalid contact limit")
    return _Request("GET", _CONTACTS)


def _list_lists(input: ListListsInput) -> _Request:
    if (
        type(input.page_size) is not int
        or not 0 <= input.page_size <= 1000
        or len(input.page_token.encode()) > 2048
    ):
        raise ValueError("invalid list pagination")
    params = {"page_size": str(input.page_size or 100)}
    if input.page_token:
        params["page_token"] = input.page_token
    return _Request("GET", _LISTS, params)


def _upsert(input: UpsertContactInput) -> _Request:
    if len(input.first_name.encode()) > 50 or len(input.last_name.encode()) > 50:
        raise ValueError("invalid contact name")
    body = {"email": _address(input.email).lower()}
    if input.first_name:
        body["first_name"] = input.first_name
    if input.last_name:
        body["last_name"] = input.last_name
    return _Request("PUT", _CONTACTS, payload={"contacts": [body]})


def _mail(input: SendMailInput) -> _Request:
    if (
        not input.to
        or len(input.to) + len(input.cc) + len(input.bcc) > 1000
        or not input.subject.strip()
        or len(input.subject.encode()) > 998
        or not (input.text or input.html)
        or len(input.text.encode()) + len(input.html.encode()) > 1 << 20
    ):
        raise ValueError("invalid mail input")
    recipients = {
        field: [{"email": _address(value)} for value in addresses]
        for field, addresses in (("to", input.to), ("cc", input.cc), ("bcc", input.bcc))
        if addresses
    }
    content = [
        {"type": kind, "value": text}
        for kind, text in (("text/plain", input.text), ("text/html", input.html))
        if text
    ]
    return _Request(
        "POST",
        "/v3/mail/send",
        payload={
            "from": {"email": _address(input.from_)},
            "personalizations": [recipients],
            "subject": input.subject,
            "content": content,
        },
    )


class GetContactOperation(_MarketingQuery[ContactIDInput, Contact]):
    """Read one marketing contact."""

    _definition = GET_CONTACT_DEFINITION
    _empty = staticmethod(Contact)
    _success = "found"
    _request = staticmethod(lambda input: _Request("GET", _CONTACTS + "/" + _escape_path(_id(input.id))))
    _decode = staticmethod(lambda body, _input: _contact(json.loads(body)))
    _not_found = True


class SearchContactsOperation(_MarketingQuery[SearchContactsInput, SearchContactsOutput]):
    """Search marketing contacts with a bounded SGQL expression."""

    _definition = SEARCH_CONTACTS_DEFINITION
    _empty = staticmethod(SearchContactsOutput)
    _success = "found"
    _request = staticmethod(_search)
    _decode = staticmethod(lambda body, _input: _contacts(body))


class ListContactsOperation(_MarketingQuery[ListContactsInput, SearchContactsOutput]):
    """Read the recent contact sample."""

    _definition = LIST_CONTACTS_DEFINITION
    _empty = staticmethod(SearchContactsOutput)
    _success = "listed"
    _request = staticmethod(_list_contacts)
    _decode = staticmethod(lambda body, input: _contacts(body, input.limit))


class UpsertContactOperation(_MarketingMutation[UpsertContactInput, ContactJobOutput]):
    """Queue a contact upsert by email."""

    _definition = UPSERT_CONTACT_DEFINITION
    _empty = staticmethod(ContactJobOutput)
    _success = "queued"
    _request = staticmethod(_upsert)
    _decode = staticmethod(_job)
    _accepted = 202


class DeleteContactOperation(_MarketingMutation[ContactIDInput, ContactJobOutput]):
    """Queue deletion of one contact."""

    _definition = DELETE_CONTACT_DEFINITION
    _empty = staticmethod(ContactJobOutput)
    _success = "queued"
    _request = staticmethod(lambda input: _Request("DELETE", _CONTACTS, {"ids": _id(input.id)}))
    _decode = staticmethod(_job)
    _accepted = 202


class GetListOperation(_MarketingQuery[ListIDInput, MarketingList]):
    """Read one static marketing list."""

    _definition = GET_LIST_DEFINITION
    _empty = staticmethod(MarketingList)
    _success = "found"
    _request = staticmethod(lambda input: _Request("GET", _LISTS + "/" + _escape_path(_id(input.id))))
    _decode = staticmethod(lambda body, _input: _marketing_list(json.loads(body)))
    _not_found = True


class ListListsOperation(_MarketingQuery[ListListsInput, ListListsOutput]):
    """Read one page of static marketing lists."""

    _definition = LIST_LISTS_DEFINITION
    _empty = staticmethod(ListListsOutput)
    _success = "listed"
    _request = staticmethod(_list_lists)
    _decode = staticmethod(_lists)


class UpdateListOperation(_MarketingMutation[UpdateListInput, MarketingList]):
    """Replace a static marketing list name."""

    _definition = UPDATE_LIST_DEFINITION
    _empty = staticmethod(MarketingList)
    _success = "updated"
    _request = staticmethod(
        lambda input: _Request(
            "PATCH", _LISTS + "/" + _escape_path(_id(input.id)), payload={"name": _named_list(input.name)}
        )
    )
    _decode = staticmethod(lambda body, _input: _marketing_list(json.loads(body)))
    _accepted = 200
    _not_found = True


class DeleteListOperation(_MarketingMutation[ListIDInput, DeletedListOutput]):
    """Delete a list while retaining its contacts."""

    _definition = DELETE_LIST_DEFINITION
    _empty = staticmethod(DeletedListOutput)
    _success = "deleted"
    _request = staticmethod(lambda input: _Request("DELETE", _LISTS + "/" + _escape_path(_id(input.id))))
    _decode = staticmethod(lambda _body, input: DeletedListOutput(input.id))
    _accepted = 204
    _not_found = True


class CreateListOperation(_MarketingMutation[CreateListInput, MarketingList]):
    """Create a static marketing list."""

    _definition = CREATE_LIST_DEFINITION
    _empty = staticmethod(MarketingList)
    _success = "created"
    _request = staticmethod(lambda input: _Request("POST", _LISTS, payload={"name": _named_list(input.name)}))
    _decode = staticmethod(_created_list)
    _accepted = 201


class SendMailOperation(_MarketingMutation[SendMailInput, SendMailOutput]):
    """Submit one transactional email for delivery."""

    _definition = SEND_MAIL_DEFINITION
    _empty = staticmethod(SendMailOutput)
    _success = "accepted"
    _request = staticmethod(_mail)
    _decode = staticmethod(lambda _body, _input: SendMailOutput(True))
    _accepted = 202
