# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Copper creates with bounded dispatch and read-back confirmation."""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, MutationAttempt, Receipt
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import models
from ._generated import definitions
from .client import _ProviderResponse
from .mutations import _definite_refusal, _Input, _Mutation
from .queries import (
    _company,
    _lead,
    _object,
    _opportunity,
    _person,
    _project,
    _task,
    _text,
    _valid_domain,
    _valid_email,
)

if TYPE_CHECKING:
    from .client import Client

_Metadata = TypeVar(
    "_Metadata",
    bound=models.CompanyMetadata
    | models.PersonMetadata
    | models.LeadMetadata
    | models.OpportunityMetadata
    | models.ProjectMetadata
    | models.TaskMetadata,
)


class _LimitedMutation(_Mutation[_Input, _Metadata]):
    async def _create(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        decode: Callable[[object], _Metadata],
        *,
        search_payload: dict[str, object] | None = None,
        matches: Callable[[object, _Metadata], bool | None] | None = None,
        require_checkpoint: bool = True,
    ) -> MutationAttempt[_Metadata]:
        try:
            fence = Fence(
                call, self._definition.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return self._terminal("defect", FailureKind.LOCAL_DEFECT, "Copper dispatch fence is unavailable")
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._retry(FailureKind.AVAILABILITY, "Copper dispatch checkpoint is unreadable")
        prior = decision.prior_send_upper_bound
        provider_id = decision.marker.provider_id if decision.marker else ""
        if search_payload is not None and (prior or decision.kind != DecisionKind.SEND_ALLOWED):
            result = await self._read_search(call, path, search_payload, provider_id, decode, matches)
            if result is not None:
                return result
        if decision.kind != DecisionKind.SEND_ALLOWED and search_payload is None and provider_id:
            return await self._read_by_id(call, path, provider_id, decode)
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return self._uncertain()

        async def send(_: datetime) -> _ProviderResponse:
            return await self._client._request(call, "POST", path, payload)

        try:
            response = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._retry(FailureKind.AVAILABILITY, "Copper dispatch did not start")
        except TimeoutError:
            return self._retry(FailureKind.TRANSPORT, "Copper creation outcome is unknown")
        if response.status in (429, 503):
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Copper retry checkpoint is unavailable")
            kind = FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY
            return self._retry(kind, "Copper did not create the record", response.retry_after)
        if response.error or response.status >= 500:
            return self._retry(FailureKind.TRANSPORT, "Copper creation outcome is unknown")
        if response.status >= 400:
            if prior or not _definite_refusal(response):
                if prior + 1 >= call.max_sends:
                    return self._uncertain()
                return self._retry(FailureKind.AVAILABILITY, "Copper creation outcome is unknown")
            try:
                await fence.record_can_resend()
            except (CheckpointError, DispatchNotAllowedError):
                return self._retry(FailureKind.AVAILABILITY, "Copper refusal checkpoint is unavailable")
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Copper rejected creation"
            )
        try:
            if response.status != 200:
                raise ValueError("Copper did not confirm creation")
            value = decode(json.loads(response.body))
        except (TypeError, ValueError):
            return self._retry(FailureKind.PROTOCOL, "Copper creation response is invalid")
        try:
            await fence.record_provider_id(str(value.id))
        except (CheckpointError, DispatchNotAllowedError):
            if require_checkpoint:
                return self._retry(FailureKind.AVAILABILITY, "Copper provider ID checkpoint is unavailable")
        return self._created(value)

    async def _read_search(
        self,
        call: Call,
        path: str,
        payload: dict[str, object],
        provider_id: str,
        decode: Callable[[object], _Metadata],
        matches: Callable[[object, _Metadata], bool | None] | None,
    ) -> MutationAttempt[_Metadata] | None:
        response = await self._client._request(call, "POST", f"{path}/search", payload)
        if _readback_unavailable(response):
            return self._retry(FailureKind.AVAILABILITY, "Copper read-back is unavailable")
        if response.status != 200:
            return None
        try:
            records = json.loads(response.body)
            if records is None and path == "/people":
                return None
            if not isinstance(records, list):
                raise ValueError("Copper returned invalid search results")
            for record in records:
                value = decode(record)
                match = matches(record, value) if matches is not None else False
                if match is None:
                    return None
                if match:
                    return self._created(value) if str(value.id) == provider_id else None
        except (TypeError, ValueError):
            return self._retry(FailureKind.AVAILABILITY, "Copper read-back is unavailable")
        return None

    async def _read_by_id(
        self,
        call: Call,
        path: str,
        provider_id: str,
        decode: Callable[[object], _Metadata],
    ) -> MutationAttempt[_Metadata]:
        response = await self._client._request(
            call, "GET", f"{path}/{quote(provider_id, safe='')}", write_credentials=True
        )
        if _readback_unavailable(response):
            return self._retry(
                FailureKind.AVAILABILITY, "Copper read-back is unavailable", response.retry_after
            )
        if response.status == 200:
            try:
                value = decode(json.loads(response.body))
                if str(value.id) == provider_id:
                    return self._created(value)
            except (TypeError, ValueError):
                pass  # An invalid lookup cannot confirm the saved ID.
        return self._uncertain()

    def _uncertain(self) -> MutationAttempt[_Metadata]:
        return MutationAttempt.uncertain(
            self._empty(),
            self._failure(FailureKind.TRANSPORT, "Copper creation outcome is unknown"),
            Receipt(),
        )

    def _created(self, value: _Metadata) -> MutationAttempt[_Metadata]:
        return MutationAttempt.branch_result(self._branch, value, Receipt())


def _readback_unavailable(response: _ProviderResponse) -> bool:
    return bool(response.error) or response.status == 429 or response.status >= 500


def _lead_email(value: object) -> str:
    raw = _object(value).get("email")
    return _text(_object(raw), "email") if raw is not None else ""


class CreateCompanyOperation(_LimitedMutation[models.CreateCompanyInput, models.CompanyMetadata]):
    """Create a Copper company."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_COMPANY_DEFINITION, models.CompanyMetadata, "created")

    async def invoke(
        self, call: Call, input: models.CreateCompanyInput
    ) -> MutationAttempt[models.CompanyMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or len(input.name.encode()) > 255 or not _valid_domain(input.email_domain):
            return self._invalid()
        return await self._create(
            call,
            "/companies",
            {"name": input.name, "email_domain": input.email_domain},
            _company,
            search_payload={"email_domains": input.email_domain},
            matches=lambda _, value: (
                False
                if value.email_domain.casefold() != input.email_domain.casefold()
                else True
                if value.name == input.name
                else None
            ),
        )


class CreatePersonOperation(_LimitedMutation[models.CreatePersonInput, models.PersonMetadata]):
    """Create a Copper person."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PERSON_DEFINITION, models.PersonMetadata, "created")

    async def invoke(
        self, call: Call, input: models.CreatePersonInput
    ) -> MutationAttempt[models.PersonMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or "@" not in input.email or "\r" in input.email or "\n" in input.email:
            return self._invalid()
        return await self._create(
            call,
            "/people",
            {"name": input.name, "emails": [{"email": input.email, "category": "work"}]},
            _person,
            search_payload={"email": input.email},
            matches=lambda _, value: (
                value.email.casefold() == input.email.casefold() and value.name == input.name
            ),
            require_checkpoint=False,
        )


class CreateTaskOperation(_LimitedMutation[models.CreateTaskInput, models.TaskMetadata]):
    """Create a Copper task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_TASK_DEFINITION, models.TaskMetadata, "created")

    async def invoke(self, call: Call, input: models.CreateTaskInput) -> MutationAttempt[models.TaskMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or len(input.name.encode()) > 255:
            return self._invalid()
        return await self._create(
            call,
            "/tasks",
            {"name": input.name},
            _task,
        )


class CreateProjectOperation(_LimitedMutation[models.CreateProjectInput, models.ProjectMetadata]):
    """Create a Copper project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_PROJECT_DEFINITION, models.ProjectMetadata, "created")

    async def invoke(
        self, call: Call, input: models.CreateProjectInput
    ) -> MutationAttempt[models.ProjectMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or len(input.name.encode()) > 255:
            return self._invalid()
        return await self._create(
            call,
            "/projects",
            {"name": input.name},
            _project,
            search_payload={"name": input.name},
            matches=lambda _, value: value.name == input.name,
        )


class CreateOpportunityOperation(_LimitedMutation[models.CreateOpportunityInput, models.OpportunityMetadata]):
    """Create a Copper opportunity."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.CREATE_OPPORTUNITY_DEFINITION, models.OpportunityMetadata, "created"
        )

    async def invoke(
        self, call: Call, input: models.CreateOpportunityInput
    ) -> MutationAttempt[models.OpportunityMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or len(input.name.encode()) > 255:
            return self._invalid()
        return await self._create(
            call,
            "/opportunities",
            {"name": input.name},
            _opportunity,
            search_payload={"name": input.name},
            matches=lambda _, value: value.name == input.name,
        )


class CreateLeadOperation(_LimitedMutation[models.CreateLeadInput, models.LeadMetadata]):
    """Create a Copper lead."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.CREATE_LEAD_DEFINITION, models.LeadMetadata, "created")

    async def invoke(self, call: Call, input: models.CreateLeadInput) -> MutationAttempt[models.LeadMetadata]:
        """Validate input and dispatch a bounded create."""
        if not input.name.strip() or len(input.name.encode()) > 255 or not _valid_email(input.email):
            return self._invalid()
        return await self._create(
            call,
            "/leads",
            {"name": input.name, "email": {"email": input.email, "category": "work"}},
            _lead,
            search_payload={"emails": input.email},
            matches=lambda raw, value: (
                _lead_email(raw).casefold() == input.email.casefold() and value.name == input.name
            ),
        )
