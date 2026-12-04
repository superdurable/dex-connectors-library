# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Repeat-safe Copper CRM updates and deletions."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)

from . import models
from ._generated import definitions
from .client import _ProviderResponse, _valid_lead_id
from .queries import _company, _id, _lead, _object, _opportunity, _person, _project, _task

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class _Mutation(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Preserve the logical identity of a Dex write across retries."""
        return IdempotencyKey(call_id)

    async def _write(
        self,
        call: Call,
        path: str,
        decode: Callable[[object], _Output],
        payload: dict[str, object] | None = None,
    ) -> MutationAttempt[_Output]:
        response = await self._client._request(call, "DELETE" if payload is None else "PUT", path, payload)
        if response.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Copper credentials are unavailable")
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Copper request failed", response.retry_after)
        if response.status == 429:
            return self._retry(FailureKind.RATE_LIMIT, "Copper rate limited the write", response.retry_after)
        if response.status >= 400:
            if _definite_refusal(response):
                branch = "notFound" if response.status == 404 else "providerRejected"
                return self._terminal(branch, FailureKind.PROVIDER_REJECTION, "Copper rejected the write")
            return self._retry(
                FailureKind.AVAILABILITY, "Copper write outcome is unknown", response.retry_after
            )
        if response.status != 200:
            return self._retry(FailureKind.PROTOCOL, "Copper did not confirm the write")
        try:
            value = decode(json.loads(response.body))
        except (TypeError, ValueError):
            return self._retry(FailureKind.PROTOCOL, "Copper returned an invalid write response")
        return MutationAttempt.branch_result(self._branch, value, Receipt())

    def _invalid(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "Copper write input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "copper", self._definition.operation.operation_id, message)


def _definite_refusal(response: _ProviderResponse) -> bool:
    if response.error or response.status not in _REFUSAL_STATUSES:
        return False
    try:
        answer = {key.lower(): value for key, value in _object(json.loads(response.body)).items()}
        return "id" not in answer and answer.get("error") not in (None, "", {}, [])
    except (TypeError, ValueError):
        return False


def _deleted_id(raw: object) -> int:
    item = _object(raw)
    if item.get("is_deleted") is not True:
        raise ValueError("Copper did not confirm deletion")
    return _id(item)


class UpdateCompanyOperation(_Mutation[models.UpdateCompanyInput, models.CompanyMetadata]):
    """Update a Copper company."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.UPDATE_COMPANY_DEFINITION, models.CompanyMetadata, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateCompanyInput
    ) -> MutationAttempt[models.CompanyMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.company_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/companies/{identity}",
            _company,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeleteCompanyOperation(_Mutation[models.DeleteCompanyInput, models.DeleteCompanyOutput]):
    """Delete a Copper company."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.DELETE_COMPANY_DEFINITION, models.DeleteCompanyOutput, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteCompanyInput
    ) -> MutationAttempt[models.DeleteCompanyOutput]:
        """Validate the write and send it to Copper."""
        identity = input.company_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call, f"/companies/{identity}", lambda raw: models.DeleteCompanyOutput(_deleted_id(raw), True)
        )


class UpdatePersonOperation(_Mutation[models.UpdatePersonInput, models.PersonMetadata]):
    """Update a Copper person."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.UPDATE_PERSON_DEFINITION, models.PersonMetadata, "updated")

    async def invoke(
        self, call: Call, input: models.UpdatePersonInput
    ) -> MutationAttempt[models.PersonMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.person_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/people/{identity}",
            _person,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeletePersonOperation(_Mutation[models.DeletePersonInput, models.DeletePersonOutput]):
    """Delete a Copper person."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.DELETE_PERSON_DEFINITION, models.DeletePersonOutput, "deleted")

    async def invoke(
        self, call: Call, input: models.DeletePersonInput
    ) -> MutationAttempt[models.DeletePersonOutput]:
        """Validate the write and send it to Copper."""
        identity = input.person_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call, f"/people/{identity}", lambda raw: models.DeletePersonOutput(_deleted_id(raw), True)
        )


class UpdateTaskOperation(_Mutation[models.UpdateTaskInput, models.TaskMetadata]):
    """Update a Copper task."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.UPDATE_TASK_DEFINITION, models.TaskMetadata, "updated")

    async def invoke(self, call: Call, input: models.UpdateTaskInput) -> MutationAttempt[models.TaskMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.task_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/tasks/{identity}",
            _task,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeleteTaskOperation(_Mutation[models.DeleteTaskInput, models.DeleteTaskOutput]):
    """Delete a Copper task."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.DELETE_TASK_DEFINITION, models.DeleteTaskOutput, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteTaskInput
    ) -> MutationAttempt[models.DeleteTaskOutput]:
        """Validate the write and send it to Copper."""
        identity = input.task_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call, f"/tasks/{identity}", lambda raw: models.DeleteTaskOutput(_deleted_id(raw), True)
        )


class UpdateProjectOperation(_Mutation[models.UpdateProjectInput, models.ProjectMetadata]):
    """Update a Copper project."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.UPDATE_PROJECT_DEFINITION, models.ProjectMetadata, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateProjectInput
    ) -> MutationAttempt[models.ProjectMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.project_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/projects/{identity}",
            _project,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeleteProjectOperation(_Mutation[models.DeleteProjectInput, models.DeleteProjectOutput]):
    """Delete a Copper project."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.DELETE_PROJECT_DEFINITION, models.DeleteProjectOutput, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteProjectInput
    ) -> MutationAttempt[models.DeleteProjectOutput]:
        """Validate the write and send it to Copper."""
        identity = input.project_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call, f"/projects/{identity}", lambda raw: models.DeleteProjectOutput(_deleted_id(raw), True)
        )


class UpdateOpportunityOperation(_Mutation[models.UpdateOpportunityInput, models.OpportunityMetadata]):
    """Update a Copper opportunity."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(
            client, definitions.UPDATE_OPPORTUNITY_DEFINITION, models.OpportunityMetadata, "updated"
        )

    async def invoke(
        self, call: Call, input: models.UpdateOpportunityInput
    ) -> MutationAttempt[models.OpportunityMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.opportunity_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/opportunities/{identity}",
            _opportunity,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeleteOpportunityOperation(_Mutation[models.DeleteOpportunityInput, models.DeleteOpportunityOutput]):
    """Delete a Copper opportunity."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(
            client, definitions.DELETE_OPPORTUNITY_DEFINITION, models.DeleteOpportunityOutput, "deleted"
        )

    async def invoke(
        self, call: Call, input: models.DeleteOpportunityInput
    ) -> MutationAttempt[models.DeleteOpportunityOutput]:
        """Validate the write and send it to Copper."""
        identity = input.opportunity_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call,
            f"/opportunities/{identity}",
            lambda raw: models.DeleteOpportunityOutput(_deleted_id(raw), True),
        )


class UpdateLeadOperation(_Mutation[models.UpdateLeadInput, models.LeadMetadata]):
    """Update a Copper lead."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.UPDATE_LEAD_DEFINITION, models.LeadMetadata, "updated")

    async def invoke(self, call: Call, input: models.UpdateLeadInput) -> MutationAttempt[models.LeadMetadata]:
        """Validate the write and send it to Copper."""
        identity = input.lead_id
        if not _valid_lead_id(identity) or not input.name.strip():
            return self._invalid()
        return await self._write(
            call,
            f"/leads/{identity}",
            _lead,
            {
                "name": input.name,
                "details": input.details,
            },
        )


class DeleteLeadOperation(_Mutation[models.DeleteLeadInput, models.DeleteLeadOutput]):
    """Delete a Copper lead."""

    def __init__(self, client: Client) -> None:
        """Bind the Copper provider client."""
        super().__init__(client, definitions.DELETE_LEAD_DEFINITION, models.DeleteLeadOutput, "deleted")

    async def invoke(
        self, call: Call, input: models.DeleteLeadInput
    ) -> MutationAttempt[models.DeleteLeadOutput]:
        """Validate the write and send it to Copper."""
        identity = input.lead_id
        if not _valid_lead_id(identity):
            return self._invalid()
        return await self._write(
            call, f"/leads/{identity}", lambda raw: models.DeleteLeadOutput(_deleted_id(raw), True)
        )
