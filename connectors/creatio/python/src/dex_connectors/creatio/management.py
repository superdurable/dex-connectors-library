# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Typed OData operations for Creatio contacts, accounts, activities, opportunities, and leads."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Generic, Protocol, TypeVar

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

from ._generated import definitions as defs
from ._generated import models
from .client import _CONTACT_UUID, Client, _Exchange

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Document = dict[str, Any]
_FIELDS = dict[str, str]
_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))
_RFC3339 = re.compile(
    r"(\d{4})-(\d{2})-(\d{2})T(\d{1,2}):(\d{2}):(\d{2})(?:[.,]([0-9]+))?(Z|[+-]\d{2}:\d{2})", re.ASCII
)


class _Identified(Protocol):
    @property
    def id(self) -> str: ...


_Resource = TypeVar("_Resource", bound=_Identified)


@dataclass(frozen=True, slots=True)
class _Entity(Generic[_Resource]):
    name: str
    select: str
    decode: Callable[[Any], _Resource]

    @property
    def path(self) -> str:
        return "/0/odata/" + self.name

    def record_path(self, identity: str) -> str:
        return self.path + "(" + identity + ")"


class _Operation(Generic[_Input, _Output]):
    operation: str
    empty: Callable[[], _Output]

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Creatio client is required")
        self.client = client

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "creatio", self.operation, message)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self.contract

    def _branch(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self.empty(), Receipt(), self._failure(kind, message))

    def _defect(self) -> QueryAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Creatio lookup input invalid")

    async def _read(
        self, call: Call, path: str, query: _FIELDS, branch: str, decode: Callable[[Any], _Output]
    ) -> QueryAttempt[_Output]:
        token = await self.client.resolve_access_token(call)
        if isinstance(token, _Exchange):
            if token.error == "credential":
                return self._branch(
                    "defect", FailureKind.AUTHENTICATION, "Creatio connection needs authorization"
                )
            return QueryAttempt.retry(
                self._failure(FailureKind.TRANSPORT, "Creatio credential minting failed")
            )
        response = await self.client.send_odata(token, "GET", path, query=query)
        problem = _retry_status(response)
        if problem is not None:
            return QueryAttempt.retry(
                self._failure(problem, "Creatio lookup unavailable"), response.retry_after
            )
        if branch == "found" and response.status == 404:
            return self._branch("notFound", FailureKind.NOT_FOUND, "Creatio resource was not found")
        if response.error == "too_large":
            return self._branch(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Creatio response exceeded the limit"
            )
        if response.error:
            return QueryAttempt.retry(self._failure(FailureKind.TRANSPORT, "Creatio lookup response failed"))
        if response.status != 200:
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Creatio rejected HTTP {response.status}"
            )
        try:
            return QueryAttempt.branch_result(branch, decode(json.loads(response.body)), Receipt())
        except (ValueError, TypeError, RecursionError):
            return self._branch(
                "invalidResponse", FailureKind.PROTOCOL, "Creatio returned invalid OData JSON"
            )


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Correlate Dex attempts without a provider idempotency header."""
        return IdempotencyKey(call_id)

    def _branch(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self.empty(), Receipt(), self._failure(kind, message))

    def _defect(self) -> MutationAttempt[_Output]:
        return self._branch("defect", FailureKind.VALIDATION, "Creatio write input invalid")

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    async def _write(
        self, call: Call, path: str, branch: str, result: _Output, fields: _FIELDS | None = None
    ) -> MutationAttempt[_Output]:
        token = await self.client.resolve_access_token(call)
        if isinstance(token, _Exchange):
            if token.error == "credential":
                return self._branch(
                    "defect", FailureKind.AUTHENTICATION, "Creatio connection needs authorization"
                )
            return self._retry(FailureKind.TRANSPORT, "Creatio credential minting failed")
        response = await self.client.send_odata(token, "DELETE" if fields is None else "PATCH", path, fields)
        problem = _retry_status(response)
        if problem is not None:
            return self._retry(problem, "Creatio write unavailable", response.retry_after)
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Creatio write response failed")
        if response.status == 204:
            return MutationAttempt.branch_result(branch, result, Receipt())
        if _definite_refusal(response):
            if response.status == 404:
                return self._branch("notFound", FailureKind.NOT_FOUND, "Creatio resource was not found")
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Creatio rejected HTTP {response.status}"
            )
        return self._retry(FailureKind.AVAILABILITY, "Creatio write outcome unknown", response.retry_after)


class _Limited(_Mutation[_Input, _Resource]):
    async def _create(
        self, call: Call, entity: _Entity[_Resource], fields: _FIELDS, lookup: _FIELDS | None
    ) -> MutationAttempt[_Resource]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._branch("defect", FailureKind.LOCAL_DEFECT, "dispatch fence unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Creatio checkpoint is unreadable")
        prior = decision.prior_send_upper_bound or 0
        token = await self.client.resolve_access_token(call)
        if isinstance(token, _Exchange):
            if token.error == "credential":
                if prior:
                    return self._retry(FailureKind.AVAILABILITY, "earlier creation may have succeeded")
                return self._branch(
                    "defect", FailureKind.AUTHENTICATION, "Creatio connection needs authorization"
                )
            return self._retry(FailureKind.TRANSPORT, "Creatio credential minting failed")
        if prior or decision.kind != DecisionKind.SEND_ALLOWED:
            marker = decision.marker
            if marker is not None and marker.provider_id:
                return await self._confirm_saved(token, entity, marker.provider_id)
            if lookup is not None and not await self._scan_lookup(token, entity, lookup):
                return self._retry(FailureKind.AVAILABILITY, "Creatio read-back unavailable")
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return self._uncertain("previous creation cannot be confirmed")
        resolved_token = token

        async def send(_: datetime) -> _Exchange:
            return await self.client.send_odata(resolved_token, "POST", entity.path, fields)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "dispatch did not start")
        except TimeoutError:
            return self._retry(FailureKind.TRANSPORT, "Creatio creation outcome unknown")
        if response.status in (429, 503):
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, "retry checkpoint unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Creatio did not create the resource", response.retry_after)
        if response.error or response.status == 408 or response.status >= 500:
            return self._retry(FailureKind.TRANSPORT, "Creatio creation outcome unknown")
        if response.status >= 400:
            if prior or not _definite_refusal(response):
                if prior + 1 >= call.max_sends:
                    return self._uncertain("Creatio creation cannot be confirmed")
                return self._retry(FailureKind.AVAILABILITY, "Creatio creation outcome unknown")
            if not await _record_resend(fence):
                return self._retry(FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
            return self._branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, f"Creatio rejected HTTP {response.status}"
            )
        try:
            if response.status != 201:
                raise ValueError("Creatio returned unexpected status")
            result = entity.decode(json.loads(response.body))
        except (ValueError, TypeError, RecursionError):
            return self._retry(FailureKind.PROTOCOL, "Creatio returned invalid creation JSON")
        try:
            await fence.record_provider_id(result.id)
        except (CheckpointError, DispatchNotAllowedError):
            return self._retry(FailureKind.AVAILABILITY, "provider ID checkpoint unavailable")
        return MutationAttempt.branch_result("created", result, Receipt())

    async def _confirm_saved(
        self, token: str, entity: _Entity[_Resource], identity: str
    ) -> MutationAttempt[_Resource]:
        if not _uuid(identity):
            return self._uncertain("saved Creatio ID is invalid")
        response = await self.client.send_odata(
            token, "GET", entity.record_path(identity), query={"$select": entity.select}
        )
        if response.error or response.status == 429 or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Creatio read-back unavailable", response.retry_after
            )
        if response.status != 200:
            return self._uncertain("saved Creatio ID cannot be confirmed")
        try:
            result = _matching_record(entity, json.loads(response.body), identity, case_insensitive=True)
        except (ValueError, TypeError, RecursionError):
            return self._uncertain("saved Creatio ID returned invalid data")
        return MutationAttempt.branch_result("created", result, Receipt())

    async def _scan_lookup(self, token: str, entity: _Entity[_Resource], lookup: _FIELDS) -> bool:
        filter_text = " and ".join(
            key + " eq '" + value.replace("'", "''") + "'" for key, value in lookup.items()
        )
        query = {"$filter": filter_text, "$select": entity.select, "$top": "2"}
        response = await self.client.send_odata(token, "GET", entity.path, query=query)
        if response.error or response.status == 429 or response.status >= 500:
            return False
        if response.status != 200:
            return True
        try:
            for row in _records(json.loads(response.body)):
                entity.decode(row)
                fields = _object(row)
                if all(_lookup_matches(fields, key, value) for key, value in lookup.items()):
                    break
        except (ValueError, TypeError, RecursionError):
            return False
        return True

    def _uncertain(self, message: str) -> MutationAttempt[_Resource]:
        return MutationAttempt.uncertain(
            self.empty(), self._failure(FailureKind.TRANSPORT, message), Receipt()
        )


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _retry_status(response: _Exchange) -> FailureKind | None:
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500:
        return FailureKind.AVAILABILITY
    return None


def _definite_refusal(response: _Exchange) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        row = _object(json.loads(response.body))
    except (ValueError, TypeError, RecursionError):
        return False
    if any(key.lower() == "id" for key in row):
        return False
    refusal = _field(row, "error")
    return refusal is not None and refusal not in ("", {}, [])


def _uuid(value: str) -> bool:
    return _CONTACT_UUID.fullmatch(value) is not None


def _object(value: Any) -> _Document:
    if not isinstance(value, dict):
        raise ValueError("Creatio object required")
    return value


def _field(row: _Document, field: str) -> Any:
    matches = (value for key, value in row.items() if key.lower() == field.lower())
    return next(matches, None)


def _text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Creatio text invalid")
    return value


def _identity_fields(value: Any, name_field: str) -> tuple[str, str]:
    row = _object(value)
    identity, name = _text(_field(row, "Id")), _text(_field(row, name_field))
    if not _uuid(identity) or not name.strip():
        raise ValueError("Creatio identity missing")
    return identity, name


def _contact(value: Any) -> models.ContactSummary:
    identity, name = _identity_fields(value, "Name")
    return models.ContactSummary(identity, name, _text(_field(_object(value), "Email")))


_CONTACT = _Entity("Contact", "Id,Name,Email", _contact)
_ACCOUNT = _Entity("Account", "Id,Name", lambda row: models.AccountSummary(*_identity_fields(row, "Name")))
_ACTIVITY = _Entity(
    "Activity", "Id,Title", lambda row: models.ActivitySummary(*_identity_fields(row, "Title"))
)
_LEAD = _Entity("Lead", "Id,LeadName", lambda row: models.LeadSummary(*_identity_fields(row, "LeadName")))
_OPPORTUNITY = _Entity(
    "Opportunity", "Id,Name", lambda row: models.OpportunitySummary(*_identity_fields(row, "Name"))
)


def _matching_record(
    entity: _Entity[_Resource], value: Any, identity: str, *, case_insensitive: bool
) -> _Resource:
    result = entity.decode(value)
    matches = result.id.lower() == identity.lower() if case_insensitive else result.id == identity
    if not matches:
        raise ValueError("Creatio returned a different UUID")
    return result


def _records(value: Any) -> list[Any]:
    rows = _field(_object(value), "value")
    if not isinstance(rows, list):
        raise ValueError("Creatio page missing")
    return rows


def _page_query(select: str, number: int, size: int) -> _FIELDS | None:
    if type(number) is not int or type(size) is not int or not 0 <= number <= 5000 or not 0 <= size <= 200:
        return None
    number, size = number or 1, size or 20
    return {"$select": select, "$top": str(size), "$skip": str((number - 1) * size), "$orderby": "Id"}


def _lookup_matches(row: _Document, key: str, expected: str) -> bool:
    value = _text(_field(row, key))
    return value.lower() == expected.lower() if key == "Email" else value == expected


def _named(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 255


def _replacement(**fields: str | None) -> _FIELDS:
    return {key: value for key, value in fields.items() if value is not None}


def _instant(value: str) -> int:
    match = _RFC3339.fullmatch(value)
    if match is None:
        raise ValueError("Creatio activity requires RFC3339 time")
    year, month, day, hour, minute, second, fraction, zone = match.groups()
    year_number = int(year)
    if year_number == 0:
        day_number = date(400, int(month), int(day)).toordinal() - 146097
    else:
        day_number = date(year_number, int(month), int(day)).toordinal()
    hours, minutes, seconds = int(hour), int(minute), int(second)
    if hours > 23 or minutes > 59 or seconds > 59:
        raise ValueError("Creatio activity time invalid")
    offset = 0
    if zone != "Z":
        offset_hours, offset_minutes = int(zone[1:3]), int(zone[4:])
        if offset_hours > 24 or offset_minutes > 60:
            raise ValueError("Creatio activity offset invalid")
        offset = (1 if zone[0] == "+" else -1) * (offset_hours * 60 + offset_minutes) * 60
    whole = day_number * 86400 + hours * 3600 + minutes * 60 + seconds - offset
    return whole * 1_000_000_000 + int((fraction or "").ljust(9, "0")[:9])


def _valid_activity_times(start: str | None, due: str | None, *, ordered: bool = False) -> bool:
    try:
        starts = _instant(start) if start is not None else None
        ends = _instant(due) if due is not None else None
    except ValueError:
        return False
    return not ordered or (starts is not None and ends is not None and starts < ends)


class GetLeadOperation(_Query[models.GetLeadInput, models.LeadSummary]):
    """Read one lead's UUID and name through OData 4."""

    operation = "getLead"
    contract = defs.GET_LEAD_DEFINITION
    empty = models.LeadSummary

    async def invoke(self, call: Call, input: models.GetLeadInput) -> QueryAttempt[models.LeadSummary]:
        """Execute the get lead operation inside a Dex Step."""
        identity = input.lead_id
        if not _uuid(identity):
            return self._defect()
        return await self._read(
            call,
            _LEAD.record_path(identity),
            {"$select": _LEAD.select},
            "found",
            lambda value: _matching_record(_LEAD, value, identity, case_insensitive=False),
        )


class ListLeadsOperation(_Query[models.ListLeadsInput, models.LeadsPage]):
    """Read one bounded page of lead IDs and names."""

    operation = "listLeads"
    contract = defs.LIST_LEADS_DEFINITION
    empty = models.LeadsPage

    async def invoke(self, call: Call, input: models.ListLeadsInput) -> QueryAttempt[models.LeadsPage]:
        """Execute the list leads operation inside a Dex Step."""
        query = _page_query(_LEAD.select, input.page_number, input.page_size)
        if query is None:
            return self._defect()
        return await self._read(
            call,
            _LEAD.path,
            query,
            "listed",
            lambda value: models.LeadsPage(tuple(_LEAD.decode(row) for row in _records(value))),
        )


class CreateLeadOperation(_Limited[models.CreateLeadInput, models.LeadSummary]):
    """Create one lead with a bounded send count."""

    operation = "createLead"
    contract = defs.CREATE_LEAD_DEFINITION
    empty = models.LeadSummary

    async def invoke(self, call: Call, input: models.CreateLeadInput) -> MutationAttempt[models.LeadSummary]:
        """Execute the create lead operation inside a Dex Step."""
        if not (_named(input.name)):
            return self._defect()
        fields = {"LeadName": input.name}
        return await self._create(call, _LEAD, fields, {"LeadName": input.name})


class UpdateLeadOperation(_Mutation[models.UpdateLeadInput, models.LeadWriteOutput]):
    """Patch selected Lead fields while preserving other fields."""

    operation = "updateLead"
    contract = defs.UPDATE_LEAD_DEFINITION
    empty = models.LeadWriteOutput

    async def invoke(
        self, call: Call, input: models.UpdateLeadInput
    ) -> MutationAttempt[models.LeadWriteOutput]:
        """Execute the update lead operation inside a Dex Step."""
        identity = input.lead_id
        fields = _replacement(LeadName=input.name)
        if not _uuid(identity) or not fields or not (input.name is not None and bool(input.name.strip())):
            return self._defect()
        return await self._write(
            call, _LEAD.record_path(identity), "updated", models.LeadWriteOutput(identity), fields
        )


class DeleteLeadOperation(_Mutation[models.DeleteLeadInput, models.LeadWriteOutput]):
    """Permanently delete one Lead by UUID."""

    operation = "deleteLead"
    contract = defs.DELETE_LEAD_DEFINITION
    empty = models.LeadWriteOutput

    async def invoke(
        self, call: Call, input: models.DeleteLeadInput
    ) -> MutationAttempt[models.LeadWriteOutput]:
        """Execute the delete lead operation inside a Dex Step."""
        identity = input.lead_id
        if not _uuid(identity):
            return self._defect()
        return await self._write(
            call, _LEAD.record_path(identity), "deleted", models.LeadWriteOutput(identity)
        )


class GetAccountOperation(_Query[models.GetAccountInput, models.AccountSummary]):
    """Read one account's UUID and name through OData 4."""

    operation = "getAccount"
    contract = defs.GET_ACCOUNT_DEFINITION
    empty = models.AccountSummary

    async def invoke(self, call: Call, input: models.GetAccountInput) -> QueryAttempt[models.AccountSummary]:
        """Execute the get account operation inside a Dex Step."""
        identity = input.account_id
        if not _uuid(identity):
            return self._defect()
        return await self._read(
            call,
            _ACCOUNT.record_path(identity),
            {"$select": _ACCOUNT.select},
            "found",
            lambda value: _matching_record(_ACCOUNT, value, identity, case_insensitive=False),
        )


class ListAccountsOperation(_Query[models.ListAccountsInput, models.AccountsPage]):
    """Read one bounded page of account IDs and names."""

    operation = "listAccounts"
    contract = defs.LIST_ACCOUNTS_DEFINITION
    empty = models.AccountsPage

    async def invoke(self, call: Call, input: models.ListAccountsInput) -> QueryAttempt[models.AccountsPage]:
        """Execute the list accounts operation inside a Dex Step."""
        query = _page_query(_ACCOUNT.select, input.page_number, input.page_size)
        if query is None:
            return self._defect()
        return await self._read(
            call,
            _ACCOUNT.path,
            query,
            "listed",
            lambda value: models.AccountsPage(tuple(_ACCOUNT.decode(row) for row in _records(value))),
        )


class CreateAccountOperation(_Limited[models.CreateAccountInput, models.AccountSummary]):
    """Create one account with a bounded send count."""

    operation = "createAccount"
    contract = defs.CREATE_ACCOUNT_DEFINITION
    empty = models.AccountSummary

    async def invoke(
        self, call: Call, input: models.CreateAccountInput
    ) -> MutationAttempt[models.AccountSummary]:
        """Execute the create account operation inside a Dex Step."""
        if not (_named(input.name)):
            return self._defect()
        fields = {"Name": input.name}
        return await self._create(call, _ACCOUNT, fields, {"Name": input.name})


class UpdateAccountOperation(_Mutation[models.UpdateAccountInput, models.AccountWriteOutput]):
    """Patch selected Account fields while preserving other fields."""

    operation = "updateAccount"
    contract = defs.UPDATE_ACCOUNT_DEFINITION
    empty = models.AccountWriteOutput

    async def invoke(
        self, call: Call, input: models.UpdateAccountInput
    ) -> MutationAttempt[models.AccountWriteOutput]:
        """Execute the update account operation inside a Dex Step."""
        identity = input.account_id
        fields = _replacement(Name=input.name)
        if not _uuid(identity) or not fields or not (input.name is not None and bool(input.name.strip())):
            return self._defect()
        return await self._write(
            call, _ACCOUNT.record_path(identity), "updated", models.AccountWriteOutput(identity), fields
        )


class DeleteAccountOperation(_Mutation[models.DeleteAccountInput, models.AccountWriteOutput]):
    """Permanently delete one Account by UUID."""

    operation = "deleteAccount"
    contract = defs.DELETE_ACCOUNT_DEFINITION
    empty = models.AccountWriteOutput

    async def invoke(
        self, call: Call, input: models.DeleteAccountInput
    ) -> MutationAttempt[models.AccountWriteOutput]:
        """Execute the delete account operation inside a Dex Step."""
        identity = input.account_id
        if not _uuid(identity):
            return self._defect()
        return await self._write(
            call, _ACCOUNT.record_path(identity), "deleted", models.AccountWriteOutput(identity)
        )


class GetOpportunityOperation(_Query[models.GetOpportunityInput, models.OpportunitySummary]):
    """Read one opportunity's UUID and name through OData 4."""

    operation = "getOpportunity"
    contract = defs.GET_OPPORTUNITY_DEFINITION
    empty = models.OpportunitySummary

    async def invoke(
        self, call: Call, input: models.GetOpportunityInput
    ) -> QueryAttempt[models.OpportunitySummary]:
        """Execute the get opportunity operation inside a Dex Step."""
        identity = input.opportunity_id
        if not _uuid(identity):
            return self._defect()
        return await self._read(
            call,
            _OPPORTUNITY.record_path(identity),
            {"$select": _OPPORTUNITY.select},
            "found",
            lambda value: _matching_record(_OPPORTUNITY, value, identity, case_insensitive=True),
        )


class ListOpportunitiesOperation(_Query[models.ListOpportunitiesInput, models.OpportunitiesPage]):
    """Read one bounded page of opportunity IDs and names."""

    operation = "listOpportunities"
    contract = defs.LIST_OPPORTUNITIES_DEFINITION
    empty = models.OpportunitiesPage

    async def invoke(
        self, call: Call, input: models.ListOpportunitiesInput
    ) -> QueryAttempt[models.OpportunitiesPage]:
        """Execute the list opportunities operation inside a Dex Step."""
        query = _page_query(_OPPORTUNITY.select, input.page_number, input.page_size)
        if query is None:
            return self._defect()
        return await self._read(
            call,
            _OPPORTUNITY.path,
            query,
            "listed",
            lambda value: models.OpportunitiesPage(
                tuple(_OPPORTUNITY.decode(row) for row in _records(value))
            ),
        )


class CreateOpportunityOperation(_Limited[models.CreateOpportunityInput, models.OpportunitySummary]):
    """Create one opportunity with a bounded send count."""

    operation = "createOpportunity"
    contract = defs.CREATE_OPPORTUNITY_DEFINITION
    empty = models.OpportunitySummary

    async def invoke(
        self, call: Call, input: models.CreateOpportunityInput
    ) -> MutationAttempt[models.OpportunitySummary]:
        """Execute the create opportunity operation inside a Dex Step."""
        if not (
            _named(input.name)
            and all(_uuid(identity) for identity in (input.contact_id, input.account_id, input.owner_id))
        ):
            return self._defect()
        fields = {
            "Name": input.name,
            "ContactId": input.contact_id,
            "AccountId": input.account_id,
            "OwnerId": input.owner_id,
        }
        return await self._create(call, _OPPORTUNITY, fields, {"Name": input.name})


class UpdateOpportunityOperation(_Mutation[models.UpdateOpportunityInput, models.OpportunityWriteOutput]):
    """Patch selected Opportunity fields while preserving other fields."""

    operation = "updateOpportunity"
    contract = defs.UPDATE_OPPORTUNITY_DEFINITION
    empty = models.OpportunityWriteOutput

    async def invoke(
        self, call: Call, input: models.UpdateOpportunityInput
    ) -> MutationAttempt[models.OpportunityWriteOutput]:
        """Execute the update opportunity operation inside a Dex Step."""
        identity = input.opportunity_id
        fields = _replacement(
            Name=input.name, ContactId=input.contact_id, AccountId=input.account_id, OwnerId=input.owner_id
        )
        if (
            not _uuid(identity)
            or not fields
            or not (
                (input.name is None or bool(input.name.strip()))
                and all(
                    identity is None or _uuid(identity)
                    for identity in (input.contact_id, input.account_id, input.owner_id)
                )
            )
        ):
            return self._defect()
        return await self._write(
            call,
            _OPPORTUNITY.record_path(identity),
            "updated",
            models.OpportunityWriteOutput(identity),
            fields,
        )


class DeleteOpportunityOperation(_Mutation[models.DeleteOpportunityInput, models.OpportunityWriteOutput]):
    """Permanently delete one Opportunity by UUID."""

    operation = "deleteOpportunity"
    contract = defs.DELETE_OPPORTUNITY_DEFINITION
    empty = models.OpportunityWriteOutput

    async def invoke(
        self, call: Call, input: models.DeleteOpportunityInput
    ) -> MutationAttempt[models.OpportunityWriteOutput]:
        """Execute the delete opportunity operation inside a Dex Step."""
        identity = input.opportunity_id
        if not _uuid(identity):
            return self._defect()
        return await self._write(
            call, _OPPORTUNITY.record_path(identity), "deleted", models.OpportunityWriteOutput(identity)
        )


class GetActivityOperation(_Query[models.GetActivityInput, models.ActivitySummary]):
    """Read one activity's UUID and title through OData 4."""

    operation = "getActivity"
    contract = defs.GET_ACTIVITY_DEFINITION
    empty = models.ActivitySummary

    async def invoke(
        self, call: Call, input: models.GetActivityInput
    ) -> QueryAttempt[models.ActivitySummary]:
        """Execute the get activity operation inside a Dex Step."""
        identity = input.activity_id
        if not _uuid(identity):
            return self._defect()
        return await self._read(
            call,
            _ACTIVITY.record_path(identity),
            {"$select": _ACTIVITY.select},
            "found",
            lambda value: _matching_record(_ACTIVITY, value, identity, case_insensitive=True),
        )


class ListActivitiesOperation(_Query[models.ListActivitiesInput, models.ActivitiesPage]):
    """Read one bounded page of activity IDs and titles."""

    operation = "listActivities"
    contract = defs.LIST_ACTIVITIES_DEFINITION
    empty = models.ActivitiesPage

    async def invoke(
        self, call: Call, input: models.ListActivitiesInput
    ) -> QueryAttempt[models.ActivitiesPage]:
        """Execute the list activities operation inside a Dex Step."""
        query = _page_query(_ACTIVITY.select, input.page_number, input.page_size)
        if query is None:
            return self._defect()
        return await self._read(
            call,
            _ACTIVITY.path,
            query,
            "listed",
            lambda value: models.ActivitiesPage(tuple(_ACTIVITY.decode(row) for row in _records(value))),
        )


class CreateActivityOperation(_Limited[models.CreateActivityInput, models.ActivitySummary]):
    """Create one activity with a bounded send count."""

    operation = "createActivity"
    contract = defs.CREATE_ACTIVITY_DEFINITION
    empty = models.ActivitySummary

    async def invoke(
        self, call: Call, input: models.CreateActivityInput
    ) -> MutationAttempt[models.ActivitySummary]:
        """Execute the create activity operation inside a Dex Step."""
        if not (_named(input.title) and _valid_activity_times(input.start, input.due, ordered=True)):
            return self._defect()
        fields = {"Title": input.title, "Start": input.start, "Due": input.due}
        return await self._create(call, _ACTIVITY, fields, {"Title": input.title})


class UpdateActivityOperation(_Mutation[models.UpdateActivityInput, models.ActivityWriteOutput]):
    """Patch selected Activity fields while preserving other fields."""

    operation = "updateActivity"
    contract = defs.UPDATE_ACTIVITY_DEFINITION
    empty = models.ActivityWriteOutput

    async def invoke(
        self, call: Call, input: models.UpdateActivityInput
    ) -> MutationAttempt[models.ActivityWriteOutput]:
        """Execute the update activity operation inside a Dex Step."""
        identity = input.activity_id
        fields = _replacement(Title=input.title, Start=input.start, Due=input.due)
        if (
            not _uuid(identity)
            or not fields
            or not (
                (input.title is None or bool(input.title.strip()))
                and _valid_activity_times(input.start, input.due)
            )
        ):
            return self._defect()
        return await self._write(
            call, _ACTIVITY.record_path(identity), "updated", models.ActivityWriteOutput(identity), fields
        )


class DeleteActivityOperation(_Mutation[models.DeleteActivityInput, models.ActivityWriteOutput]):
    """Permanently delete one Activity by UUID."""

    operation = "deleteActivity"
    contract = defs.DELETE_ACTIVITY_DEFINITION
    empty = models.ActivityWriteOutput

    async def invoke(
        self, call: Call, input: models.DeleteActivityInput
    ) -> MutationAttempt[models.ActivityWriteOutput]:
        """Execute the delete activity operation inside a Dex Step."""
        identity = input.activity_id
        if not _uuid(identity):
            return self._defect()
        return await self._write(
            call, _ACTIVITY.record_path(identity), "deleted", models.ActivityWriteOutput(identity)
        )


class ListContactsOperation(_Query[models.ListContactsInput, models.ContactsPage]):
    """Read one bounded page of contact IDs, names, and emails."""

    operation = "listContacts"
    contract = defs.LIST_CONTACTS_DEFINITION
    empty = models.ContactsPage

    async def invoke(self, call: Call, input: models.ListContactsInput) -> QueryAttempt[models.ContactsPage]:
        """Execute the list contacts operation inside a Dex Step."""
        query = _page_query(_CONTACT.select, input.page_number, input.page_size)
        if query is None:
            return self._defect()
        return await self._read(
            call,
            _CONTACT.path,
            query,
            "listed",
            lambda value: models.ContactsPage(tuple(_CONTACT.decode(row) for row in _records(value))),
        )


class CreateContactOperation(_Limited[models.CreateContactInput, models.ContactSummary]):
    """Create one contact with a bounded send count."""

    operation = "createContact"
    contract = defs.CREATE_CONTACT_DEFINITION
    empty = models.ContactSummary

    async def invoke(
        self, call: Call, input: models.CreateContactInput
    ) -> MutationAttempt[models.ContactSummary]:
        """Execute the create contact operation inside a Dex Step."""
        if not (
            _named(input.name)
            and len(input.email.encode()) <= 254
            and not any(char in input.email for char in "\r\n")
        ):
            return self._defect()
        fields = _replacement(Name=input.name, Email=input.email or None)
        return await self._create(
            call, _CONTACT, fields, {"Name": input.name, "Email": input.email} if input.email else None
        )


class UpdateContactOperation(_Mutation[models.UpdateContactInput, models.ContactWriteOutput]):
    """Patch selected Contact fields while preserving other fields."""

    operation = "updateContact"
    contract = defs.UPDATE_CONTACT_DEFINITION
    empty = models.ContactWriteOutput

    async def invoke(
        self, call: Call, input: models.UpdateContactInput
    ) -> MutationAttempt[models.ContactWriteOutput]:
        """Execute the update contact operation inside a Dex Step."""
        identity = input.contact_id
        fields = _replacement(Name=input.name, Email=input.email)
        if (
            not _uuid(identity)
            or not fields
            or not (
                (input.name is None or bool(input.name.strip()))
                and (input.email is None or not any(char in input.email for char in "\r\n"))
            )
        ):
            return self._defect()
        return await self._write(
            call, _CONTACT.record_path(identity), "updated", models.ContactWriteOutput(identity), fields
        )


class DeleteContactOperation(_Mutation[models.DeleteContactInput, models.ContactWriteOutput]):
    """Permanently delete one Contact by UUID."""

    operation = "deleteContact"
    contract = defs.DELETE_CONTACT_DEFINITION
    empty = models.ContactWriteOutput

    async def invoke(
        self, call: Call, input: models.DeleteContactInput
    ) -> MutationAttempt[models.ContactWriteOutput]:
        """Execute the delete contact operation inside a Dex Step."""
        identity = input.contact_id
        if not _uuid(identity):
            return self._defect()
        return await self._write(
            call, _CONTACT.record_path(identity), "deleted", models.ContactWriteOutput(identity)
        )
