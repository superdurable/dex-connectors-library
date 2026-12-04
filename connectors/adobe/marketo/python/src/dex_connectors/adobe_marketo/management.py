# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Marketo activities and selected lead, company, and opportunity fields."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from ipaddress import ip_address
from typing import TYPE_CHECKING, Generic, TypeVar, cast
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
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as contracts
from ._generated import models

if TYPE_CHECKING:
    from .client import Client, _Exchange

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_RATES = {"602", "606", "607", "615"}
_TRANSIENT = {"604", "608", "611", "614", "500", "502"}
_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_LEADS = "/v1/leads.json"
_FIELDS = "id,firstName,lastName"


@dataclass(frozen=True, slots=True)
class _Resource:
    collection: str
    external_field: str
    identity_field: str
    name_field: str
    external_limit: int

    @property
    def path(self) -> str:
        return f"/v1/{self.collection}.json"

    def lookup(self, external_id: str) -> str:
        return _path(
            self.path,
            filterType=self.external_field,
            filterValues=external_id,
            fields=f"{self.identity_field},{self.name_field}",
        )

    def upsert(self, action: str, external_id: str, name: str) -> dict[str, object]:
        return {
            "action": action,
            "dedupeBy": "dedupeFields",
            "input": [
                {
                    self.external_field: external_id,
                    self.name_field: name,
                }
            ],
        }

    def delete(self, external_id: str) -> dict[str, object]:
        return {"deleteBy": "dedupeFields", "input": [{self.external_field: external_id}]}

    def valid_external_id(self, value: str) -> bool:
        return (
            bool(value) and len(value) <= self.external_limit and value.isascii() and value.strip() == value
        )

    def read_id(self, row: dict[str, object]) -> int | str:
        return _integer(row, "id") if self.identity_field == "id" else _text(row, self.identity_field)


_COMPANY = _Resource("companies", "externalCompanyId", "id", "company", 255)
_OPPORTUNITY = _Resource("opportunities", "externalOpportunityId", "marketoGUID", "name", 50)


@dataclass(frozen=True, slots=True)
class _Problem:
    kind: FailureKind
    message: str
    branch: str = ""
    delay: float = 0


class _Operation(Generic[_Input, _Output]):
    operation: str

    def __init__(self, client: Client) -> None:
        self.client = client

    def _failure(self, issue: _Problem) -> Failure:
        return Failure(issue.kind, "adobe-marketo", self.operation, issue.message)


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self.contract

    def _defect(self, empty: _Output, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            "defect",
            empty,
            Receipt(),
            self._failure(
                _Problem(FailureKind.VALIDATION, message),
            ),
        )

    async def _query(
        self,
        call: Call,
        path: str,
        empty: _Output,
        decode: Callable[[dict[str, object]], _Output | None],
        *,
        resource: bool = False,
        auth_branch: str = "defect",
    ) -> QueryAttempt[_Output]:
        exchange = await self.client._request(call, "GET", path)
        issue = _exchange_problem(exchange, resource, auth_branch=auth_branch)
        if issue is None:
            try:
                envelope = _envelope(exchange.body)
                if envelope["success"] is False:
                    code = _code(envelope, "errors", allow_empty=resource)
                    issue = _transient_code(code, exchange.retry_after) or _rejected()
                else:
                    value = decode(envelope)
                    if value is None:
                        return QueryAttempt.branch_result("notFound", empty, Receipt())
                    return QueryAttempt.branch_result("found", value, Receipt())
            except ValueError:
                issue = _invalid()
        if issue.branch:
            return QueryAttempt.branch_result(issue.branch, empty, Receipt(), self._failure(issue))
        return QueryAttempt.retry(self._failure(issue), issue.delay)


@dataclass(frozen=True, slots=True)
class _WriteResult:
    identity: int | str
    status: str
    code: str

    @property
    def has_identity(self) -> bool:
        return self.identity > 0 if isinstance(self.identity, int) else bool(self.identity)


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Correlate attempts with the original call."""
        return IdempotencyKey(call_id)

    def _problem(self, empty: _Output, issue: _Problem) -> MutationAttempt[_Output]:
        failure = self._failure(issue)
        if issue.branch and issue.branch != "invalidResponse":
            return MutationAttempt.branch_result(issue.branch, empty, Receipt(), failure)
        return MutationAttempt.retry(failure, issue.delay)

    def _defect(self, empty: _Output, message: str) -> MutationAttempt[_Output]:
        return self._problem(empty, _Problem(FailureKind.VALIDATION, message, "defect"))

    async def _safe_write(
        self,
        call: Call,
        path: str,
        payload: object,
        empty: _Output,
        branch: str,
        make_output: Callable[[_WriteResult], _Output],
        *,
        resource: _Resource | None = None,
        update_id: int = 0,
    ) -> MutationAttempt[_Output]:
        exchange = await self.client._request(call, "POST", path, payload)
        first_attempt = call.context is None or call.context.attempt == 1
        if (exchange.error == "credential" and not first_attempt) or (
            exchange.status not in (0, 200, 429, 503)
            and (not first_attempt or not _definite_refusal(exchange))
        ):
            delay = exchange.retry_after if resource is not None else 0
            return self._problem(
                empty, _Problem(FailureKind.TRANSPORT, "Marketo write outcome is unknown", delay=delay)
            )
        issue = _exchange_problem(exchange, resource is not None)
        if issue is not None:
            return self._problem(empty, issue)
        try:
            result = _write_result(exchange.body, resource, update_only=bool(update_id))
        except ValueError:
            return self._problem(empty, _invalid())
        code = result.code
        issue = _transient_code(code, exchange.retry_after)
        if issue is not None:
            return self._problem(empty, issue)
        if update_id and code == "702":
            return self._problem(
                empty,
                _Problem(
                    FailureKind.NOT_FOUND, "Marketo lead was not found", "notFound" if first_attempt else ""
                ),
            )
        if branch == "deleted":
            valid = code == "1013" or not code and result.status == "deleted"
        elif branch == "updated":
            valid = not code and result.identity == update_id and result.status == "updated"
        else:
            if (resource is None and code in {"1005", "1007"}) or (
                resource is not None and code == "1005" and first_attempt
            ):
                return self._problem(empty, _rejected())
            valid = not code and result.has_identity and result.status in {"created", "updated"}
        if not valid:
            return self._problem(empty, _invalid())
        return MutationAttempt.branch_result(
            branch, make_output(result), _receipt(call, str(result.identity))
        )

    async def _limited(
        self,
        call: Call,
        path: str,
        payload: object,
        empty: _Output,
        make_output: Callable[[_WriteResult], _Output],
        *,
        resource: _Resource | None = None,
    ) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._problem(
                empty, _Problem(FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable", "defect")
            )
        decision = await fence.decide()
        checkpoint = _Problem(FailureKind.AVAILABILITY, "Marketo creation checkpoint is unavailable")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._problem(empty, checkpoint)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain(call, empty, FailureKind.TRANSPORT)
        prior = decision.prior_send_upper_bound

        async def send(_: datetime) -> _Exchange:
            return await self.client._request(call, "POST", path, payload)

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
            return self._problem(empty, checkpoint)
        transport = FailureKind.TRANSPORT
        protocol = FailureKind.PROTOCOL if resource is None else transport
        unknown_http = FailureKind.AVAILABILITY if resource is None else transport
        if exchange.error in {"credential", "refresh"}:
            if prior or decision.marker is not None and decision.marker.provider_id:
                return self._unknown(
                    call, empty, prior, FailureKind.AUTHENTICATION if resource is None else transport
                )
            if not await _record_refusal(fence):
                return self._problem(empty, checkpoint)
            return self._problem(empty, _auth_problem() if exchange.error == "credential" else _transport())
        if exchange.error == "request":
            return self._unknown(call, empty, prior, transport)
        if exchange.status in (429, 503):
            if not await _record_refusal(fence):
                return self._problem(empty, checkpoint)
            return self._problem(empty, _temporary(exchange.status, exchange.retry_after))
        if exchange.status != 200:
            if not prior and _definite_refusal(exchange):
                if not await _record_refusal(fence):
                    return self._problem(empty, checkpoint)
                return self._problem(empty, _rejected())
            return self._unknown(call, empty, prior, unknown_http)
        if exchange.error:
            return self._unknown(call, empty, prior, protocol)
        try:
            result = _write_result(exchange.body, resource)
        except ValueError:
            return self._unknown(call, empty, prior, protocol)
        issue = _transient_code(result.code, exchange.retry_after)
        if issue is not None:
            return self._problem(empty, issue)
        if result.code == "1005":
            if prior:
                return self._unknown(call, empty, prior, transport)
            if not await _record_refusal(fence):
                return self._problem(empty, checkpoint)
            return self._problem(
                empty,
                _Problem(FailureKind.PROVIDER_REJECTION, "Marketo already has this record", "alreadyExists"),
            )
        if result.code or not result.has_identity or result.status != "created":
            return self._unknown(call, empty, prior, protocol)
        try:
            await fence.record_provider_id(str(result.identity))
        except (CheckpointError, DispatchNotAllowedError):
            pass  # The successful provider response already confirms creation.
        return MutationAttempt.branch_result(
            "created", make_output(result), _receipt(call, str(result.identity))
        )

    def _unknown(self, call: Call, empty: _Output, prior: int, kind: FailureKind) -> MutationAttempt[_Output]:
        if prior + 1 >= call.max_sends:
            return self._uncertain(call, empty, kind)
        return self._problem(empty, _Problem(kind, "Marketo create outcome is unknown"))

    def _uncertain(self, call: Call, empty: _Output, kind: FailureKind) -> MutationAttempt[_Output]:
        issue = _Problem(kind, "Marketo create reached the send cap without confirmation")
        empty_id = "" if self.operation == "createOpportunity" else "0"
        return MutationAttempt.uncertain(empty, self._failure(issue), _receipt(call, empty_id))


class GetOpportunityByExternalIDOperation(
    _Query[models.GetOpportunityByExternalIDInput, models.OpportunityProfile]
):
    """Read one opportunity GUID and name by its external ID."""

    contract = contracts.GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION
    operation = "getOpportunityByExternalID"

    async def invoke(
        self, call: Call, input: models.GetOpportunityByExternalIDInput
    ) -> QueryAttempt[models.OpportunityProfile]:
        """Read one opportunity GUID and name by its external ID."""
        empty = models.OpportunityProfile()
        if not _OPPORTUNITY.valid_external_id(input.external_opportunity_id):
            return self._defect(empty, "Marketo external ID is invalid")
        return await self._query(
            call,
            _OPPORTUNITY.lookup(input.external_opportunity_id),
            empty,
            _opportunity_profile,
            resource=True,
        )


class CreateOpportunityOperation(_Mutation[models.CreateOpportunityInput, models.OpportunityWriteResult]):
    """Create one opportunity by external ID with bounded sends."""

    contract = contracts.CREATE_OPPORTUNITY_DEFINITION
    operation = "createOpportunity"

    async def invoke(
        self, call: Call, input: models.CreateOpportunityInput
    ) -> MutationAttempt[models.OpportunityWriteResult]:
        """Create one opportunity by external ID with bounded sends."""
        empty = models.OpportunityWriteResult()
        if not _OPPORTUNITY.valid_external_id(input.external_opportunity_id) or not _valid_name(input.name):
            return self._defect(empty, "Marketo external ID or name is invalid")
        payload = _OPPORTUNITY.upsert("createOnly", input.external_opportunity_id, input.name)
        return await self._limited(
            call,
            _OPPORTUNITY.path,
            payload,
            empty,
            lambda result: models.OpportunityWriteResult(str(result.identity), result.status),
            resource=_OPPORTUNITY,
        )


class UpsertOpportunityOperation(_Mutation[models.UpsertOpportunityInput, models.OpportunityWriteResult]):
    """Create or replace an opportunity name using its external ID."""

    contract = contracts.UPSERT_OPPORTUNITY_DEFINITION
    operation = "upsertOpportunity"

    async def invoke(
        self, call: Call, input: models.UpsertOpportunityInput
    ) -> MutationAttempt[models.OpportunityWriteResult]:
        """Create or replace an opportunity name using its external ID."""
        empty = models.OpportunityWriteResult()
        if not _OPPORTUNITY.valid_external_id(input.external_opportunity_id) or not _valid_name(input.name):
            return self._defect(empty, "Marketo external ID or name is invalid")
        payload = _OPPORTUNITY.upsert("createOrUpdate", input.external_opportunity_id, input.name)
        return await self._safe_write(
            call,
            _OPPORTUNITY.path,
            payload,
            empty,
            "synced",
            lambda result: models.OpportunityWriteResult(str(result.identity), result.status),
            resource=_OPPORTUNITY,
        )


class DeleteOpportunityOperation(_Mutation[models.DeleteOpportunityInput, models.DeletedOpportunity]):
    """Delete an opportunity by external ID."""

    contract = contracts.DELETE_OPPORTUNITY_DEFINITION
    operation = "deleteOpportunity"

    async def invoke(
        self, call: Call, input: models.DeleteOpportunityInput
    ) -> MutationAttempt[models.DeletedOpportunity]:
        """Delete an opportunity by external ID."""
        empty = models.DeletedOpportunity()
        if not _OPPORTUNITY.valid_external_id(input.external_opportunity_id):
            return self._defect(empty, "Marketo external ID is invalid")
        return await self._safe_write(
            call,
            f"/v1/{_OPPORTUNITY.collection}/delete.json",
            _OPPORTUNITY.delete(input.external_opportunity_id),
            empty,
            "deleted",
            lambda _: models.DeletedOpportunity(True),
            resource=_OPPORTUNITY,
        )


class GetCompanyByExternalIDOperation(_Query[models.GetCompanyByExternalIDInput, models.CompanyProfile]):
    """Read one company ID and name by its external company ID."""

    contract = contracts.GET_COMPANY_BY_EXTERNAL_ID_DEFINITION
    operation = "getCompanyByExternalID"

    async def invoke(
        self, call: Call, input: models.GetCompanyByExternalIDInput
    ) -> QueryAttempt[models.CompanyProfile]:
        """Read one company ID and name by its external company ID."""
        empty = models.CompanyProfile()
        if not _COMPANY.valid_external_id(input.external_company_id):
            return self._defect(empty, "Marketo external ID is invalid")
        return await self._query(
            call, _COMPANY.lookup(input.external_company_id), empty, _company_profile, resource=True
        )


class CreateCompanyOperation(_Mutation[models.CreateCompanyInput, models.CompanyWriteResult]):
    """Create one company by external ID with bounded sends."""

    contract = contracts.CREATE_COMPANY_DEFINITION
    operation = "createCompany"

    async def invoke(
        self, call: Call, input: models.CreateCompanyInput
    ) -> MutationAttempt[models.CompanyWriteResult]:
        """Create one company by external ID with bounded sends."""
        empty = models.CompanyWriteResult()
        if not _COMPANY.valid_external_id(input.external_company_id) or not _valid_name(input.company):
            return self._defect(empty, "Marketo external ID or name is invalid")
        payload = _COMPANY.upsert("createOnly", input.external_company_id, input.company)
        return await self._limited(
            call,
            _COMPANY.path,
            payload,
            empty,
            lambda result: models.CompanyWriteResult(int(result.identity), result.status),
            resource=_COMPANY,
        )


class UpsertCompanyOperation(_Mutation[models.UpsertCompanyInput, models.CompanyWriteResult]):
    """Create or replace a company's name using its external ID."""

    contract = contracts.UPSERT_COMPANY_DEFINITION
    operation = "upsertCompany"

    async def invoke(
        self, call: Call, input: models.UpsertCompanyInput
    ) -> MutationAttempt[models.CompanyWriteResult]:
        """Create or replace a company's name using its external ID."""
        empty = models.CompanyWriteResult()
        if not _COMPANY.valid_external_id(input.external_company_id) or not _valid_name(input.company):
            return self._defect(empty, "Marketo external ID or name is invalid")
        payload = _COMPANY.upsert("createOrUpdate", input.external_company_id, input.company)
        return await self._safe_write(
            call,
            _COMPANY.path,
            payload,
            empty,
            "synced",
            lambda result: models.CompanyWriteResult(int(result.identity), result.status),
            resource=_COMPANY,
        )


class DeleteCompanyOperation(_Mutation[models.DeleteCompanyInput, models.DeletedCompany]):
    """Delete a company by external ID."""

    contract = contracts.DELETE_COMPANY_DEFINITION
    operation = "deleteCompany"

    async def invoke(
        self, call: Call, input: models.DeleteCompanyInput
    ) -> MutationAttempt[models.DeletedCompany]:
        """Delete a company by external ID."""
        empty = models.DeletedCompany()
        if not _COMPANY.valid_external_id(input.external_company_id):
            return self._defect(empty, "Marketo external ID is invalid")
        return await self._safe_write(
            call,
            f"/v1/{_COMPANY.collection}/delete.json",
            _COMPANY.delete(input.external_company_id),
            empty,
            "deleted",
            lambda _: models.DeletedCompany(True),
            resource=_COMPANY,
        )


class GetActivityPagingTokenOperation(_Query[models.GetActivityPagingTokenInput, models.ActivityPagingToken]):
    """Get an activity cursor for an ISO 8601 date and time."""

    contract = contracts.GET_ACTIVITY_PAGING_TOKEN_DEFINITION
    operation = "getActivityPagingToken"

    async def invoke(
        self, call: Call, input: models.GetActivityPagingTokenInput
    ) -> QueryAttempt[models.ActivityPagingToken]:
        """Get an activity cursor for an ISO 8601 date and time."""
        empty = models.ActivityPagingToken()
        if not _valid_date(input.since_datetime):
            return self._defect(empty, "activity timestamp must use RFC 3339 with a timezone")
        path = _path("/v1/activities/pagingtoken.json", sinceDatetime=input.since_datetime)
        return await self._query(call, path, empty, _paging_token, auth_branch="providerRejected")


class ListActivityTypesOperation(_Query[models.ListActivityTypesInput, models.ActivityTypes]):
    """List activity type IDs and names without provider attributes."""

    contract = contracts.LIST_ACTIVITY_TYPES_DEFINITION
    operation = "listActivityTypes"

    async def invoke(
        self, call: Call, input: models.ListActivityTypesInput
    ) -> QueryAttempt[models.ActivityTypes]:
        """List activity type IDs and names without provider attributes."""
        empty = models.ActivityTypes()
        return await self._query(call, "/v1/activities/types.json", empty, _activity_types)


class ListActivitiesOperation(_Query[models.ListActivitiesInput, models.ActivityPage]):
    """Read one page of activity IDs, lead IDs, types, and dates without activity attributes."""

    contract = contracts.LIST_ACTIVITIES_DEFINITION
    operation = "listActivities"

    async def invoke(
        self, call: Call, input: models.ListActivitiesInput
    ) -> QueryAttempt[models.ActivityPage]:
        """Read one page of activity IDs, lead IDs, types, and dates without activity attributes."""
        empty = models.ActivityPage()
        if (
            not _valid_token(input.next_page_token)
            or not input.activity_type_ids
            or len(input.activity_type_ids) > 10
            or not all(_positive(value) for value in input.activity_type_ids)
        ):
            return self._defect(empty, "activity cursor or type IDs are invalid")
        path = _path(
            "/v1/activities.json",
            nextPageToken=input.next_page_token,
            activityTypeIds=",".join(str(value) for value in input.activity_type_ids),
        )
        return await self._query(call, path, empty, _activities, auth_branch="providerRejected")


class CreateLeadOperation(_Mutation[models.CreateLeadInput, models.CreatedLead]):
    """Create one lead by email with createOnly and bounded sends."""

    contract = contracts.CREATE_LEAD_DEFINITION
    operation = "createLead"

    async def invoke(self, call: Call, input: models.CreateLeadInput) -> MutationAttempt[models.CreatedLead]:
        """Create one lead by email with createOnly and bounded sends."""
        empty = models.CreatedLead()
        if not input.email.isascii() or not _valid_email(input.email):
            return self._defect(empty, "email must be a valid ASCII address")
        payload = _lead_body("createOnly", "email", input.email, input.first_name, input.last_name)
        return await self._limited(
            call,
            _LEADS,
            payload,
            empty,
            lambda result: models.CreatedLead(int(result.identity), result.status),
        )


class UpsertLeadByEmailOperation(_Mutation[models.UpsertLeadByEmailInput, models.SyncedLead]):
    """Create or replace selected names on the lead matching one email."""

    contract = contracts.UPSERT_LEAD_BY_EMAIL_DEFINITION
    operation = "upsertLeadByEmail"

    async def invoke(
        self, call: Call, input: models.UpsertLeadByEmailInput
    ) -> MutationAttempt[models.SyncedLead]:
        """Create or replace selected names on the lead matching one email."""
        empty = models.SyncedLead()
        if (
            not input.email.isascii()
            or not _valid_email(input.email)
            or input.first_name is None
            and input.last_name is None
        ):
            return self._defect(empty, "email or name fields are invalid")
        payload = _lead_body("createOrUpdate", "email", input.email, input.first_name, input.last_name)
        return await self._safe_write(
            call,
            _LEADS,
            payload,
            empty,
            "synced",
            lambda result: models.SyncedLead(int(result.identity), result.status),
        )


class FindLeadsByEmailOperation(_Query[models.FindLeadsByEmailInput, models.LeadProfilesPage]):
    """Find a cursor page of leads by email, returning only IDs and names."""

    contract = contracts.FIND_LEADS_BY_EMAIL_DEFINITION
    operation = "findLeadsByEmail"

    async def invoke(
        self, call: Call, input: models.FindLeadsByEmailInput
    ) -> QueryAttempt[models.LeadProfilesPage]:
        """Find a cursor page of leads by email, returning only IDs and names."""
        empty = models.LeadProfilesPage()
        if not _valid_email(input.email) or not _valid_token(input.next_page_token, optional=True):
            return self._defect(empty, "email or page token is invalid")
        query = {"filterType": "email", "filterValues": input.email, "fields": _FIELDS}
        if input.next_page_token:
            query["nextPageToken"] = input.next_page_token
        return await self._query(call, _path(_LEADS, **query), empty, _lead_page)


class UpdateLeadOperation(_Mutation[models.UpdateLeadInput, models.UpdatedLead]):
    """Set one lead's selected names by ID using Marketo updateOnly."""

    contract = contracts.UPDATE_LEAD_DEFINITION
    operation = "updateLead"

    async def invoke(self, call: Call, input: models.UpdateLeadInput) -> MutationAttempt[models.UpdatedLead]:
        """Set one lead's selected names by ID using Marketo updateOnly."""
        empty = models.UpdatedLead()
        if not _positive(input.lead_id) or input.first_name is None and input.last_name is None:
            return self._defect(empty, "lead ID or names are invalid")
        payload = _lead_body("updateOnly", "id", input.lead_id, input.first_name, input.last_name)
        return await self._safe_write(
            call,
            _LEADS,
            payload,
            empty,
            "updated",
            lambda result: models.UpdatedLead(int(result.identity), result.status),
            update_id=input.lead_id,
        )


def _receipt(call: Call, identity: str) -> Receipt:
    return Receipt(call.id, "adobe-marketo", datetime.now(UTC), call.idempotency_key, identity)


def _invalid() -> _Problem:
    return _Problem(FailureKind.PROTOCOL, "Marketo returned incomplete or invalid data", "invalidResponse")


def _rejected() -> _Problem:
    return _Problem(FailureKind.PROVIDER_REJECTION, "Marketo rejected the request", "providerRejected")


def _auth_problem(branch: str = "defect") -> _Problem:
    return _Problem(FailureKind.AUTHENTICATION, "Marketo connection needs authorization", branch)


def _transport(delay: float = 0) -> _Problem:
    return _Problem(FailureKind.TRANSPORT, "Marketo request or credential refresh failed", delay=delay)


def _temporary(status: int, delay: float) -> _Problem:
    kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
    return _Problem(kind, "Marketo is temporarily unavailable", delay=delay)


def _exchange_problem(exchange: _Exchange, resource: bool, *, auth_branch: str = "defect") -> _Problem | None:
    if exchange.error == "credential":
        return _auth_problem(auth_branch)
    if exchange.error in {"refresh", "request"}:
        return _transport(exchange.retry_after if resource else 0)
    if exchange.status in (408, 429) or exchange.status >= 500:
        return _temporary(exchange.status, exchange.retry_after)
    if exchange.status != 200:
        return _rejected()
    if exchange.error and resource:
        return _invalid()
    if exchange.error == "too_large":
        return _Problem(
            FailureKind.RESPONSE_TOO_LARGE,
            "Marketo response exceeded the configured limit",
            "invalidResponse",
        )
    if exchange.error:
        return _transport()
    return None


def _transient_code(code: str, delay: float) -> _Problem | None:
    if code in _RATES:
        return _temporary(429, delay)
    if code in _TRANSIENT:
        return _temporary(503, delay)
    return None


def _definite_refusal(exchange: _Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSALS:
        return False
    try:
        envelope = _envelope(exchange.body)
        return envelope["success"] is False and bool(_code(envelope, "errors"))
    except ValueError:
        return False


async def _record_refusal(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _path(path: str, **query: str) -> str:
    return path + "?" + urlencode(sorted(query.items()))


def _valid_name(name: str) -> bool:
    return bool(name) and len(name.encode()) <= 255 and name.strip() == name


def _valid_email(email: str) -> bool:
    local, separator, domain = email.partition("@")
    if not separator or not _email_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        literal = domain[1:-1]
        if "%" in literal:
            return False
        try:
            ip_address(literal)
        except ValueError:
            return False
        return True
    return _email_atom(domain)


def _email_atom(value: str) -> bool:
    excluded = '()<>[]:;@\\,"'
    return (
        bool(value)
        and value.strip() == value
        and not value.startswith(".")
        and not value.endswith(".")
        and ".." not in value
        and all(
            ord(character) >= 128 or ("!" <= character <= "~" and character not in excluded)
            for character in value
        )
    )


def _valid_token(token: str, *, optional: bool = False) -> bool:
    return bool(token or optional) and len(token.encode()) <= 2048 and not any(c in token for c in "\r\n")


def _valid_date(value: str) -> bool:
    match = re.fullmatch(
        r"([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{1,2}):([0-9]{2}):([0-9]{2})"
        r"(?:[.,][0-9]+)?(?:Z|[+-]([0-9]{2}):([0-9]{2}))",
        value,
    )
    if not match:
        return False
    year, month, day, hour, minute, second, offset_hour, offset_minute = [
        int(group or "0") for group in match.groups()
    ]
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
    return (
        1 <= month <= 12
        and 1 <= day <= days[month - 1]
        and hour < 24
        and minute < 60
        and second < 60
        and offset_hour <= 24
        and offset_minute <= 60
    )


def _lead_body(
    action: str, lookup: str, identity: int | str, first: str | None, last: str | None
) -> dict[str, object]:
    row: dict[str, object] = {lookup: identity}
    if first is not None:
        row["firstName"] = first
    if last is not None:
        row["lastName"] = last
    return {"action": action, "lookupField": lookup, "input": [row]}


def _document(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("expected Marketo object")
    return cast(dict[str, object], value)


def _not_json(_: str) -> object:
    raise ValueError("non-JSON numeric constant")


def _envelope(body: bytes) -> dict[str, object]:
    envelope = _document(json.loads(body, parse_constant=_not_json))
    if not isinstance(envelope.get("success"), bool):
        raise ValueError("missing Marketo success flag")
    return envelope


def _text(row: dict[str, object], key: str) -> str:
    value = row.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError(f"invalid Marketo text {key}")
    return value


def _integer(row: dict[str, object], key: str) -> int:
    value = row.get(key)
    if value is None:
        return 0
    if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
        raise ValueError(f"invalid Marketo integer {key}")
    return value


def _positive(value: int) -> bool:
    return type(value) is int and 0 < value < (1 << 63)


def _rows(envelope: dict[str, object], key: str = "result") -> list[dict[str, object]]:
    rows = envelope.get(key)
    if not isinstance(rows, list):
        raise ValueError(f"missing Marketo {key}")
    return [_document(row) if row is not None else {} for row in rows]


def _code(envelope: dict[str, object], key: str, *, allow_empty: bool = False) -> str:
    if allow_empty and envelope.get(key) is None:
        return ""
    rows = _rows(envelope, key)
    if not rows:
        if allow_empty:
            return ""
        raise ValueError("missing Marketo error code")
    return _text(rows[0], "code")


def _write_result(body: bytes, resource: _Resource | None, *, update_only: bool = False) -> _WriteResult:
    envelope = _envelope(body)
    zero: int | str = "" if resource is _OPPORTUNITY else 0
    if envelope["success"] is False:
        return _WriteResult(zero, "", _code(envelope, "errors") or "unknown")
    rows = _rows(envelope)
    if len(rows) != 1:
        raise ValueError("unexpected Marketo write result count")
    row = rows[0]
    identity = _integer(row, "id") if resource is None else resource.read_id(row)
    status = _text(row, "status")
    code = _code(row, "reasons") if status == "skipped" and not update_only else ""
    return _WriteResult(
        identity, status, (code or "unknown") if status == "skipped" and not update_only else code
    )


def _resource_row(envelope: dict[str, object]) -> dict[str, object] | None:
    rows = _rows(envelope)
    if len(rows) > 1:
        raise ValueError("Marketo returned multiple matches")
    return rows[0] if rows else None


def _company_profile(envelope: dict[str, object]) -> models.CompanyProfile | None:
    row = _resource_row(envelope)
    if row is None:
        return None
    identity = _integer(row, "id")
    if identity <= 0:
        raise ValueError("Marketo company ID is missing")
    return models.CompanyProfile(identity, _text(row, "company"))


def _opportunity_profile(envelope: dict[str, object]) -> models.OpportunityProfile | None:
    row = _resource_row(envelope)
    if row is None:
        return None
    identity = _text(row, "marketoGUID")
    if not identity:
        raise ValueError("Marketo opportunity GUID is missing")
    return models.OpportunityProfile(identity, _text(row, "name"))


def _paging_token(envelope: dict[str, object]) -> models.ActivityPagingToken:
    token = _text(envelope, "nextPageToken")
    if not _valid_token(token):
        raise ValueError("invalid Marketo activity cursor")
    return models.ActivityPagingToken(token)


def _activity_types(envelope: dict[str, object]) -> models.ActivityTypes:
    values = []
    for row in _rows(envelope):
        identity, name = _integer(row, "id"), _text(row, "name")
        if identity <= 0 or not name:
            raise ValueError("invalid Marketo activity type")
        values.append(models.ActivityType(identity, name))
    return models.ActivityTypes(tuple(values))


def _activities(envelope: dict[str, object]) -> models.ActivityPage:
    more = envelope.get("moreResult")
    token = _paging_token(envelope).next_page_token
    if not isinstance(more, bool):
        raise ValueError("invalid Marketo activity pagination")
    values = []
    for row in _rows(envelope):
        identifier = _integer(row, "id")
        guid = _text(row, "marketoGUID") or (str(identifier) if identifier > 0 else "")
        lead, kind = _integer(row, "leadId"), _integer(row, "activityTypeId")
        date = _text(row, "activityDate")
        if not guid or lead <= 0 or kind <= 0 or not date:
            raise ValueError("invalid Marketo activity")
        values.append(models.ActivityMetadata(guid, lead, kind, date))
    return models.ActivityPage(tuple(values), token, more)


def _lead_page(envelope: dict[str, object]) -> models.LeadProfilesPage:
    leads = []
    for row in _rows(envelope):
        identity = _integer(row, "id")
        if identity <= 0:
            raise ValueError("Marketo lead ID is missing")
        leads.append(models.LeadProfile(identity, _text(row, "firstName"), _text(row, "lastName")))
    return models.LeadProfilesPage(tuple(leads), _text(envelope, "nextPageToken"))
