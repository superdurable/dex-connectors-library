# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Copper Query metadata projections and bounded search inputs."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition, Receipt

from . import models
from ._generated import definitions
from .client import _failure, _invalid, _Outcome, _valid_lead_id

if TYPE_CHECKING:
    from .client import Client

_Output = TypeVar("_Output")
_Item = TypeVar("_Item")


class _ResourceQuery(Generic[_Output]):
    def __init__(
        self, client: Client, definition: QueryDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self._definition

    async def _read(
        self,
        call: Call,
        path: str,
        decode: Callable[[object], _Output],
        payload: dict[str, object] | None = None,
    ) -> QueryAttempt[_Output]:
        operation = self._definition.operation.operation_id
        result = await self._client._query(call, operation, path, self._branch == "found", payload)
        if isinstance(result, _Outcome):
            return result.with_empty(self._empty())
        try:
            value = decode(result)
        except (TypeError, ValueError):
            return _invalid(operation, self._empty())
        return QueryAttempt.branch_result(self._branch, value, Receipt())

    def _defect(self) -> QueryAttempt[_Output]:
        return _failure(
            self._definition.operation.operation_id,
            "defect",
            FailureKind.VALIDATION,
            "Copper query input is invalid",
        ).with_empty(self._empty())


def _object(raw: object) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValueError("Copper returned a non-object")
    return raw


def _text(item: dict[str, object], key: str) -> str:
    value = item.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Copper returned a non-string field")
    return value


def _id(item: dict[str, object]) -> int:
    value = item.get("id")
    if type(value) is not int or not 1 <= value <= 2**63 - 1:
        raise ValueError("Copper returned an invalid ID")
    return value


def _work_email(item: dict[str, object]) -> str:
    emails = item.get("emails")
    if emails is None:
        return ""
    if not isinstance(emails, list):
        raise ValueError("Copper returned an invalid email list")
    addresses = []
    for entry in emails:
        address = {} if entry is None else _object(entry)
        addresses.append((_text(address, "category"), _text(address, "email")))
    return next((email for category, email in addresses if category == "work"), "")


def _decode_list(raw: object, decode: Callable[[object], _Item]) -> tuple[_Item, ...]:
    if not isinstance(raw, list):
        raise ValueError("Copper returned a non-array search response")
    return tuple(decode(item) for item in raw)


def _page_payload(page_number: int, page_size: int) -> dict[str, object] | None:
    if (
        type(page_number) is not int
        or not 0 <= page_number <= 5000
        or type(page_size) is not int
        or not 0 <= page_size <= 200
    ):
        return None
    return {name: value for name, value in (("page_number", page_number), ("page_size", page_size)) if value}


def _valid_name(value: str) -> bool:
    return len(value.encode()) <= 255 and "\n" not in value and "\r" not in value


def _valid_domain(value: str) -> bool:
    return (
        len(value.encode()) <= 253
        and "." in value
        and not any(c in value for c in "@ /\\\r\n\t")
        and value.strip() == value
    )


def _valid_email(value: str) -> bool:
    parts = value.split("@")
    return (
        len(value.encode()) <= 254
        and len(parts) == 2
        and bool(parts[0])
        and "." in parts[1]
        and not any(c in value for c in " /\\\r\n\t")
        and value.strip() == value
    )


def _company(raw: object) -> models.CompanyMetadata:
    item = _object(raw)
    name = _text(item, "name")
    details = _text(item, "details")
    email_domain = _text(item, "email_domain")
    if not name.strip():
        raise ValueError("Copper returned incomplete company metadata")
    return models.CompanyMetadata(id=_id(item), name=name, details=details, email_domain=email_domain)


def _person(raw: object) -> models.PersonMetadata:
    item = _object(raw)
    name = _text(item, "name")
    details = _text(item, "details")
    email = _work_email(item)
    if not name.strip():
        raise ValueError("Copper returned incomplete person metadata")
    return models.PersonMetadata(id=_id(item), name=name, details=details, email=email)


def _lead(raw: object) -> models.LeadMetadata:
    item = _object(raw)
    name = _text(item, "name")
    status = _text(item, "status")
    company_name = _text(item, "company_name")
    if not name or not status:
        raise ValueError("Copper returned incomplete lead metadata")
    return models.LeadMetadata(id=_id(item), name=name, status=status, company_name=company_name)


def _task(raw: object) -> models.TaskMetadata:
    item = _object(raw)
    name = _text(item, "name")
    status = _text(item, "status")
    if not name.strip() or not status.strip():
        raise ValueError("Copper returned incomplete task metadata")
    return models.TaskMetadata(id=_id(item), name=name, status=status)


def _project(raw: object) -> models.ProjectMetadata:
    item = _object(raw)
    name = _text(item, "name")
    status = _text(item, "status")
    if not name.strip() or not status.strip():
        raise ValueError("Copper returned incomplete project metadata")
    return models.ProjectMetadata(id=_id(item), name=name, status=status)


def _opportunity(raw: object) -> models.OpportunityMetadata:
    item = _object(raw)
    name = _text(item, "name")
    status = _text(item, "status")
    if not name.strip() or not status.strip():
        raise ValueError("Copper returned incomplete opportunity metadata")
    return models.OpportunityMetadata(id=_id(item), name=name, status=status)


def _user(raw: object) -> models.UserMetadata:
    item = _object(raw)
    name = _text(item, "name")
    email = _text(item, "email")
    if not name.strip() or not email.strip():
        raise ValueError("Copper returned incomplete user metadata")
    return models.UserMetadata(id=_id(item), name=name, email=email)


def _customer_source(raw: object) -> models.CustomerSourceMetadata:
    item = _object(raw)
    name = _text(item, "name")
    if not name.strip():
        raise ValueError("Copper returned incomplete customer_source metadata")
    return models.CustomerSourceMetadata(id=_id(item), name=name)


class GetCompanyOperation(_ResourceQuery[models.CompanyMetadata]):
    """Read Copper company."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_COMPANY_DEFINITION, models.CompanyMetadata, "found")

    async def invoke(self, call: Call, input: models.GetCompanyInput) -> QueryAttempt[models.CompanyMetadata]:
        """Validate input and read a bounded provider response."""
        identity = input.company_id
        if not _valid_lead_id(identity):
            return self._defect()
        return await self._read(call, f"/companies/{identity}", _company)


class ListCompaniesOperation(_ResourceQuery[models.CompaniesPage]):
    """List Copper companies."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_COMPANIES_DEFINITION, models.CompaniesPage, "listed")

    async def invoke(
        self, call: Call, input: models.ListCompaniesInput
    ) -> QueryAttempt[models.CompaniesPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.name:
            if not (_valid_name(input.name)):
                return self._defect()
            payload["name"] = input.name
        if input.email_domain:
            if not (_valid_domain(input.email_domain)):
                return self._defect()
            payload["email_domains"] = input.email_domain
        return await self._read(
            call,
            "/companies/search",
            lambda value: models.CompaniesPage(_decode_list(value, _company)),
            payload,
        )


class GetPersonOperation(_ResourceQuery[models.PersonMetadata]):
    """Read Copper person."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_PERSON_DEFINITION, models.PersonMetadata, "found")

    async def invoke(self, call: Call, input: models.GetPersonInput) -> QueryAttempt[models.PersonMetadata]:
        """Validate input and read a bounded provider response."""
        identity = input.person_id
        if not _valid_lead_id(identity):
            return self._defect()
        return await self._read(call, f"/people/{identity}", _person)


class ListPeopleOperation(_ResourceQuery[models.PeoplePage]):
    """List Copper people."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_PEOPLE_DEFINITION, models.PeoplePage, "listed")

    async def invoke(self, call: Call, input: models.ListPeopleInput) -> QueryAttempt[models.PeoplePage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.name:
            if not (_valid_name(input.name)):
                return self._defect()
            payload["name"] = input.name
        if input.email:
            if not (len(input.email.encode()) <= 254 and "\r" not in input.email and "\n" not in input.email):
                return self._defect()
            payload["emails"] = [input.email]
        return await self._read(
            call, "/people/search", lambda value: models.PeoplePage(_decode_list(value, _person)), payload
        )


class ListCustomerSourcesOperation(_ResourceQuery[models.CustomerSourcesList]):
    """List Copper sources."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.LIST_CUSTOMER_SOURCES_DEFINITION, models.CustomerSourcesList, "listed"
        )

    async def invoke(
        self, call: Call, input: models.ListCustomerSourcesInput
    ) -> QueryAttempt[models.CustomerSourcesList]:
        """Validate input and read a bounded provider response."""
        return await self._read(
            call,
            "/customer_sources",
            lambda value: models.CustomerSourcesList(_decode_list(value, _customer_source)),
        )


class ListUsersOperation(_ResourceQuery[models.UsersPage]):
    """List Copper users."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_USERS_DEFINITION, models.UsersPage, "listed")

    async def invoke(self, call: Call, input: models.ListUsersInput) -> QueryAttempt[models.UsersPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        return await self._read(
            call, "/users/search", lambda value: models.UsersPage(_decode_list(value, _user)), payload
        )


class ListTasksOperation(_ResourceQuery[models.TasksPage]):
    """List Copper tasks."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_TASKS_DEFINITION, models.TasksPage, "listed")

    async def invoke(self, call: Call, input: models.ListTasksInput) -> QueryAttempt[models.TasksPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.status:
            if input.status not in ("Open", "Completed"):
                return self._defect()
            payload["statuses"] = [input.status]
        return await self._read(
            call, "/tasks/search", lambda value: models.TasksPage(_decode_list(value, _task)), payload
        )


class GetTaskOperation(_ResourceQuery[models.TaskMetadata]):
    """Read Copper task."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_TASK_DEFINITION, models.TaskMetadata, "found")

    async def invoke(self, call: Call, input: models.GetTaskInput) -> QueryAttempt[models.TaskMetadata]:
        """Validate input and read a bounded provider response."""
        identity = input.task_id
        if not _valid_lead_id(identity):
            return self._defect()
        return await self._read(call, f"/tasks/{identity}", _task)


class ListProjectsOperation(_ResourceQuery[models.ProjectsPage]):
    """List Copper projects."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_PROJECTS_DEFINITION, models.ProjectsPage, "listed")

    async def invoke(self, call: Call, input: models.ListProjectsInput) -> QueryAttempt[models.ProjectsPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.name:
            if not (_valid_name(input.name)):
                return self._defect()
            payload["name"] = input.name
        return await self._read(
            call,
            "/projects/search",
            lambda value: models.ProjectsPage(_decode_list(value, _project)),
            payload,
        )


class GetProjectOperation(_ResourceQuery[models.ProjectMetadata]):
    """Read Copper project."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_PROJECT_DEFINITION, models.ProjectMetadata, "found")

    async def invoke(self, call: Call, input: models.GetProjectInput) -> QueryAttempt[models.ProjectMetadata]:
        """Validate input and read a bounded provider response."""
        identity = input.project_id
        if not _valid_lead_id(identity):
            return self._defect()
        return await self._read(call, f"/projects/{identity}", _project)


class ListOpportunitiesOperation(_ResourceQuery[models.OpportunitiesPage]):
    """List Copper opportunities."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.LIST_OPPORTUNITIES_DEFINITION, models.OpportunitiesPage, "listed"
        )

    async def invoke(
        self, call: Call, input: models.ListOpportunitiesInput
    ) -> QueryAttempt[models.OpportunitiesPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.name:
            if not (_valid_name(input.name)):
                return self._defect()
            payload["name"] = input.name
        return await self._read(
            call,
            "/opportunities/search",
            lambda value: models.OpportunitiesPage(_decode_list(value, _opportunity)),
            payload,
        )


class GetOpportunityOperation(_ResourceQuery[models.OpportunityMetadata]):
    """Read Copper opportunity."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.GET_OPPORTUNITY_DEFINITION, models.OpportunityMetadata, "found")

    async def invoke(
        self, call: Call, input: models.GetOpportunityInput
    ) -> QueryAttempt[models.OpportunityMetadata]:
        """Validate input and read a bounded provider response."""
        identity = input.opportunity_id
        if not _valid_lead_id(identity):
            return self._defect()
        return await self._read(call, f"/opportunities/{identity}", _opportunity)


class ListLeadsOperation(_ResourceQuery[models.LeadsPage]):
    """List Copper leads."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_LEADS_DEFINITION, models.LeadsPage, "listed")

    async def invoke(self, call: Call, input: models.ListLeadsInput) -> QueryAttempt[models.LeadsPage]:
        """Validate input and read a bounded provider response."""
        payload = _page_payload(input.page_number, input.page_size)
        if payload is None:
            return self._defect()
        if input.name:
            if not (_valid_name(input.name)):
                return self._defect()
            payload["name"] = input.name
        if input.email:
            if not (_valid_email(input.email)):
                return self._defect()
            payload["emails"] = input.email
        return await self._read(
            call, "/leads/search", lambda value: models.LeadsPage(_decode_list(value, _lead)), payload
        )
