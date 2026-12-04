# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Authenticated Copper reads with Go-compatible decisions."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, TypeVar

import httpx
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import GET_LEAD_DEFINITION, LIST_LEAD_STATUSES_DEFINITION
from .models import GetLeadInput, LeadMetadata, LeadStatusesList, LeadStatusMetadata, ListLeadStatusesInput

if TYPE_CHECKING:
    from . import limited, mutations, queries

Output = TypeVar("Output")
USER_AGENT = "Dex Connector (https://superdurable.io)"


@dataclass(frozen=True, slots=True)
class _Outcome:
    """One classified provider failure or retry."""

    branch: str
    failure: Failure
    is_retry: bool = False
    retry_after_seconds: float = 0

    def with_empty(self, empty: Output) -> QueryAttempt[Output]:
        """Apply a provider decision to the operation's empty output."""
        if self.is_retry:
            return QueryAttempt.retry(self.failure, self.retry_after_seconds)
        return QueryAttempt.branch_result(self.branch, empty, Receipt(), self.failure)


@dataclass(frozen=True, slots=True)
class _ProviderResponse:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(operation: str, branch: str, kind: FailureKind, message: str) -> _Outcome:
    return _Outcome(branch, Failure(kind, "copper", operation, message))


def _invalid(operation: str, empty: Output) -> QueryAttempt[Output]:
    return _failure(
        operation, "invalidResponse", FailureKind.PROTOCOL, "Copper returned invalid JSON"
    ).with_empty(empty)


class Client:
    """Resolve the Copper API key and owner email per call and bound provider responses."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Copper configuration and credential source are required")
        if type(config.max_response_bytes) is not int or config.max_response_bytes < 1:
            raise ValueError("Copper response limit must be positive")
        if config.timeout_seconds <= 0:
            raise ValueError("Copper timeout must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def list_lead_statuses(self) -> ListLeadStatusesOperation:
        """Bind the lead status discovery Query."""
        return ListLeadStatusesOperation(self)

    def get_lead(self) -> GetLeadOperation:
        """Bind the lead metadata Query."""
        return GetLeadOperation(self)

    def get_company(self) -> queries.GetCompanyOperation:
        """Bind the getCompany Query to this client."""
        from .queries import GetCompanyOperation

        return GetCompanyOperation(self)

    def list_companies(self) -> queries.ListCompaniesOperation:
        """Bind the listCompanies Query to this client."""
        from .queries import ListCompaniesOperation

        return ListCompaniesOperation(self)

    def get_person(self) -> queries.GetPersonOperation:
        """Bind the getPerson Query to this client."""
        from .queries import GetPersonOperation

        return GetPersonOperation(self)

    def list_people(self) -> queries.ListPeopleOperation:
        """Bind the listPeople Query to this client."""
        from .queries import ListPeopleOperation

        return ListPeopleOperation(self)

    def list_customer_sources(self) -> queries.ListCustomerSourcesOperation:
        """Bind the listCustomerSources Query to this client."""
        from .queries import ListCustomerSourcesOperation

        return ListCustomerSourcesOperation(self)

    def list_users(self) -> queries.ListUsersOperation:
        """Bind the listUsers Query to this client."""
        from .queries import ListUsersOperation

        return ListUsersOperation(self)

    def list_tasks(self) -> queries.ListTasksOperation:
        """Bind the listTasks Query to this client."""
        from .queries import ListTasksOperation

        return ListTasksOperation(self)

    def get_task(self) -> queries.GetTaskOperation:
        """Bind the getTask Query to this client."""
        from .queries import GetTaskOperation

        return GetTaskOperation(self)

    def list_projects(self) -> queries.ListProjectsOperation:
        """Bind the listProjects Query to this client."""
        from .queries import ListProjectsOperation

        return ListProjectsOperation(self)

    def get_project(self) -> queries.GetProjectOperation:
        """Bind the getProject Query to this client."""
        from .queries import GetProjectOperation

        return GetProjectOperation(self)

    def list_opportunities(self) -> queries.ListOpportunitiesOperation:
        """Bind the listOpportunities Query to this client."""
        from .queries import ListOpportunitiesOperation

        return ListOpportunitiesOperation(self)

    def get_opportunity(self) -> queries.GetOpportunityOperation:
        """Bind the getOpportunity Query to this client."""
        from .queries import GetOpportunityOperation

        return GetOpportunityOperation(self)

    def list_leads(self) -> queries.ListLeadsOperation:
        """Bind the listLeads Query to this client."""
        from .queries import ListLeadsOperation

        return ListLeadsOperation(self)

    def update_company(self) -> mutations.UpdateCompanyOperation:
        """Bind the updateCompany Mutation to this client."""
        from .mutations import UpdateCompanyOperation

        return UpdateCompanyOperation(self)

    def delete_company(self) -> mutations.DeleteCompanyOperation:
        """Bind the deleteCompany Mutation to this client."""
        from .mutations import DeleteCompanyOperation

        return DeleteCompanyOperation(self)

    def update_person(self) -> mutations.UpdatePersonOperation:
        """Bind the updatePerson Mutation to this client."""
        from .mutations import UpdatePersonOperation

        return UpdatePersonOperation(self)

    def delete_person(self) -> mutations.DeletePersonOperation:
        """Bind the deletePerson Mutation to this client."""
        from .mutations import DeletePersonOperation

        return DeletePersonOperation(self)

    def update_task(self) -> mutations.UpdateTaskOperation:
        """Bind the updateTask Mutation to this client."""
        from .mutations import UpdateTaskOperation

        return UpdateTaskOperation(self)

    def delete_task(self) -> mutations.DeleteTaskOperation:
        """Bind the deleteTask Mutation to this client."""
        from .mutations import DeleteTaskOperation

        return DeleteTaskOperation(self)

    def update_project(self) -> mutations.UpdateProjectOperation:
        """Bind the updateProject Mutation to this client."""
        from .mutations import UpdateProjectOperation

        return UpdateProjectOperation(self)

    def delete_project(self) -> mutations.DeleteProjectOperation:
        """Bind the deleteProject Mutation to this client."""
        from .mutations import DeleteProjectOperation

        return DeleteProjectOperation(self)

    def update_opportunity(self) -> mutations.UpdateOpportunityOperation:
        """Bind the updateOpportunity Mutation to this client."""
        from .mutations import UpdateOpportunityOperation

        return UpdateOpportunityOperation(self)

    def delete_opportunity(self) -> mutations.DeleteOpportunityOperation:
        """Bind the deleteOpportunity Mutation to this client."""
        from .mutations import DeleteOpportunityOperation

        return DeleteOpportunityOperation(self)

    def update_lead(self) -> mutations.UpdateLeadOperation:
        """Bind the updateLead Mutation to this client."""
        from .mutations import UpdateLeadOperation

        return UpdateLeadOperation(self)

    def delete_lead(self) -> mutations.DeleteLeadOperation:
        """Bind the deleteLead Mutation to this client."""
        from .mutations import DeleteLeadOperation

        return DeleteLeadOperation(self)

    def create_company(self) -> limited.CreateCompanyOperation:
        """Bind the createCompany Mutation to this client."""
        from .limited import CreateCompanyOperation

        return CreateCompanyOperation(self)

    def create_person(self) -> limited.CreatePersonOperation:
        """Bind the createPerson Mutation to this client."""
        from .limited import CreatePersonOperation

        return CreatePersonOperation(self)

    def create_task(self) -> limited.CreateTaskOperation:
        """Bind the createTask Mutation to this client."""
        from .limited import CreateTaskOperation

        return CreateTaskOperation(self)

    def create_project(self) -> limited.CreateProjectOperation:
        """Bind the createProject Mutation to this client."""
        from .limited import CreateProjectOperation

        return CreateProjectOperation(self)

    def create_opportunity(self) -> limited.CreateOpportunityOperation:
        """Bind the createOpportunity Mutation to this client."""
        from .limited import CreateOpportunityOperation

        return CreateOpportunityOperation(self)

    def create_lead(self) -> limited.CreateLeadOperation:
        """Bind the createLead Mutation to this client."""
        from .limited import CreateLeadOperation

        return CreateLeadOperation(self)

    async def aclose(self) -> None:
        """Close the transport when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def get(self, call: Call, operation: str, path: str, has_not_found: bool) -> Any:
        """Fetch JSON or classify a provider failure without retaining its body."""
        return await self._query(call, operation, path, has_not_found)

    async def _query(
        self,
        call: Call,
        operation: str,
        path: str,
        has_not_found: bool,
        payload: dict[str, object] | None = None,
    ) -> Any:
        is_search = payload is not None
        response = await self._request(call, "POST" if is_search else "GET", path, payload)
        status = response.status
        if response.error == "credential":
            return _failure(operation, "defect", FailureKind.AUTHENTICATION, "Copper credentials are invalid")
        if response.error == "request":
            kind = FailureKind.AVAILABILITY if is_search else FailureKind.TRANSPORT
            return _Outcome("", Failure(kind, "copper", operation, "Copper request failed"), True)
        if status == 429:
            return _Outcome(
                "",
                Failure(FailureKind.RATE_LIMIT, "copper", operation, "Copper rate limited the request"),
                True,
                response.retry_after,
            )
        if (status == 408 and not is_search) or status >= 500:
            return _Outcome(
                "",
                Failure(FailureKind.AVAILABILITY, "copper", operation, "Copper is temporarily unavailable"),
                True,
                response.retry_after,
            )
        if status == 404 and has_not_found:
            return _failure(operation, "notFound", FailureKind.NOT_FOUND, "Copper did not find the resource")
        if is_search or status == 200:
            if response.error == "too_large":
                return _failure(
                    operation,
                    "invalidResponse",
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Copper response exceeded the configured limit",
                )
            if response.error:
                return _Outcome(
                    "",
                    Failure(FailureKind.TRANSPORT, "copper", operation, "Copper response was interrupted"),
                    True,
                )
        if status != 200:
            return _failure(
                operation,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Copper rejected HTTP {status}",
            )
        try:
            return json.loads(response.body)
        except (ValueError, UnicodeDecodeError):
            return _failure(
                operation, "invalidResponse", FailureKind.PROTOCOL, "Copper returned invalid JSON"
            )

    async def _request(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, object] | None = None,
        *,
        write_credentials: bool = False,
    ) -> _ProviderResponse:
        try:
            credential = await self.credentials.resolve(call)
            api_key = credential.api_key.reveal()
            user_email = credential.user_email.reveal()
            if (
                not is_header_safe_credential(api_key)
                or not is_header_safe_credential(user_email)
                or "@" not in user_email
                or (method == "GET" and not write_credentials and user_email.strip() != user_email)
            ):
                return _ProviderResponse(error="credential")
        except (ValueError, LookupError, OSError, AttributeError):
            return _ProviderResponse(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                json=payload,
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                    "X-PW-AccessToken": api_key,
                    "X-PW-Application": "developer_api",
                    "X-PW-UserEmail": user_email,
                    "User-Agent": USER_AGENT,
                },
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _ProviderResponse(error="request")
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _ProviderResponse(status=status, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _ProviderResponse(status=status, retry_after=retry_after, error="interrupted")
            return _ProviderResponse(status, body, retry_after)
        finally:
            await response.aclose()


class ListLeadStatusesOperation:
    """List Copper lead status IDs and names without private fields."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return LIST_LEAD_STATUSES_DEFINITION

    async def invoke(self, call: Call, input: ListLeadStatusesInput) -> QueryAttempt[LeadStatusesList]:
        """Read visible statuses or select a Go-compatible optional branch."""
        empty = LeadStatusesList()
        if not isinstance(input, ListLeadStatusesInput):
            return _failure(
                "listLeadStatuses", "defect", FailureKind.VALIDATION, "lead status list input is invalid"
            ).with_empty(empty)
        response = await self.client.get(call, "listLeadStatuses", "/lead_statuses", False)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if not isinstance(response, list):
            return _invalid("listLeadStatuses", empty)
        statuses = []
        for item in response:
            if (
                not isinstance(item, dict)
                or type(item.get("id")) is not int
                or item["id"] <= 0
                or not isinstance(item.get("name"), str)
                or not item["name"]
            ):
                return _invalid("listLeadStatuses", empty)
            statuses.append(LeadStatusMetadata(item["id"], item["name"]))
        return QueryAttempt.branch_result("listed", LeadStatusesList(tuple(statuses)), Receipt())


class GetLeadOperation:
    """Read one Copper lead's identity and status."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return GET_LEAD_DEFINITION

    async def invoke(self, call: Call, input: GetLeadInput) -> QueryAttempt[LeadMetadata]:
        """Read a lead after validating its positive decimal ID."""
        empty = LeadMetadata()
        if not isinstance(input, GetLeadInput) or not _valid_lead_id(input.lead_id):
            return _failure(
                "getLead",
                "defect",
                FailureKind.VALIDATION,
                "lead ID must be a positive decimal identifier",
            ).with_empty(empty)
        response = await self.client.get(call, "getLead", f"/leads/{input.lead_id}", True)
        if isinstance(response, _Outcome):
            return response.with_empty(empty)
        if (
            not isinstance(response, dict)
            or type(response.get("id")) is not int
            or response["id"] <= 0
            or not isinstance(response.get("name"), str)
            or not response["name"]
            or not isinstance(response.get("status"), str)
            or not response["status"]
            or (response.get("company_name") is not None and not isinstance(response["company_name"], str))
        ):
            return _invalid("getLead", empty)
        return QueryAttempt.branch_result(
            "found",
            LeadMetadata(
                response["id"],
                response["name"],
                response["status"],
                response.get("company_name") or "",
            ),
            Receipt(),
        )


def _valid_lead_id(lead_id: str) -> bool:
    if not isinstance(lead_id, str) or re.fullmatch(r"[0-9]+", lead_id) is None:
        return False
    digits = lead_id.lstrip("0")
    return bool(digits) and len(digits) <= 19 and int(digits) <= (1 << 63) - 1
