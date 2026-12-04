# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, PROVIDER, CREATE_COMPANY_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, DELETE_COMPANY_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, FIND_LEADS_BY_EMAIL_DEFINITION, GET_ACTIVITY_PAGING_TOKEN_DEFINITION, GET_COMPANY_BY_EXTERNAL_ID_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION, LIST_ACTIVITIES_DEFINITION, LIST_ACTIVITY_TYPES_DEFINITION, UPDATE_LEAD_DEFINITION, UPSERT_COMPANY_DEFINITION, UPSERT_LEAD_BY_EMAIL_DEFINITION, UPSERT_OPPORTUNITY_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import ActivityPage, ActivityPagingToken, ActivityTypes, CompanyProfile, CompanyWriteResult, CreateCompanyInput, CreateLeadInput, CreateOpportunityInput, CreatedLead, DeleteCompanyInput, DeleteOpportunityInput, DeletedCompany, DeletedOpportunity, FindLeadsByEmailInput, GetActivityPagingTokenInput, GetCompanyByExternalIDInput, GetLeadInput, GetOpportunityByExternalIDInput, LeadProfile, LeadProfilesPage, ListActivitiesInput, ListActivityTypesInput, OpportunityProfile, OpportunityWriteResult, SyncedLead, UpdateLeadInput, UpdatedLead, UpsertCompanyInput, UpsertLeadByEmailInput, UpsertOpportunityInput

class Connection:

    __slots__ = ('_get_opportunity_by_external_id', '_create_opportunity', '_upsert_opportunity', '_delete_opportunity', '_get_company_by_external_id', '_create_company', '_upsert_company', '_delete_company', '_get_activity_paging_token', '_list_activity_types', '_list_activities', '_create_lead', '_upsert_lead_by_email', '_get_lead', '_find_leads_by_email', '_update_lead', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_opportunity_by_external_id: Query[GetOpportunityByExternalIDInput, OpportunityProfile],
        create_opportunity: Mutation[CreateOpportunityInput, OpportunityWriteResult],
        upsert_opportunity: Mutation[UpsertOpportunityInput, OpportunityWriteResult],
        delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
        get_company_by_external_id: Query[GetCompanyByExternalIDInput, CompanyProfile],
        create_company: Mutation[CreateCompanyInput, CompanyWriteResult],
        upsert_company: Mutation[UpsertCompanyInput, CompanyWriteResult],
        delete_company: Mutation[DeleteCompanyInput, DeletedCompany],
        get_activity_paging_token: Query[GetActivityPagingTokenInput, ActivityPagingToken],
        list_activity_types: Query[ListActivityTypesInput, ActivityTypes],
        list_activities: Query[ListActivitiesInput, ActivityPage],
        create_lead: Mutation[CreateLeadInput, CreatedLead],
        upsert_lead_by_email: Mutation[UpsertLeadByEmailInput, SyncedLead],
        get_lead: Query[GetLeadInput, LeadProfile],
        find_leads_by_email: Query[FindLeadsByEmailInput, LeadProfilesPage],
        update_lead: Mutation[UpdateLeadInput, UpdatedLead],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != PROVIDER or get_opportunity_by_external_id is None or create_opportunity is None or upsert_opportunity is None or delete_opportunity is None or get_company_by_external_id is None or create_company is None or upsert_company is None or delete_company is None or get_activity_paging_token is None or list_activity_types is None or list_activities is None or create_lead is None or upsert_lead_by_email is None or get_lead is None or find_leads_by_email is None or update_lead is None:
            raise ValueError("Adobe Marketo Engage connection provider and operations are required")
        if get_opportunity_by_external_id.definition().operation != GET_OPPORTUNITY_BY_EXTERNAL_ID_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if upsert_opportunity.definition().operation != UPSERT_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if delete_opportunity.definition().operation != DELETE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if get_company_by_external_id.definition().operation != GET_COMPANY_BY_EXTERNAL_ID_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if create_company.definition().operation != CREATE_COMPANY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if upsert_company.definition().operation != UPSERT_COMPANY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if delete_company.definition().operation != DELETE_COMPANY_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if get_activity_paging_token.definition().operation != GET_ACTIVITY_PAGING_TOKEN_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if list_activity_types.definition().operation != LIST_ACTIVITY_TYPES_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if list_activities.definition().operation != LIST_ACTIVITIES_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if create_lead.definition().operation != CREATE_LEAD_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if upsert_lead_by_email.definition().operation != UPSERT_LEAD_BY_EMAIL_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if find_leads_by_email.definition().operation != FIND_LEADS_BY_EMAIL_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        if update_lead.definition().operation != UPDATE_LEAD_DEFINITION.operation:
            raise ValueError("Adobe Marketo Engage connection operation identity differs")
        self.reference = reference
        self._get_opportunity_by_external_id = get_opportunity_by_external_id
        self._create_opportunity = create_opportunity
        self._upsert_opportunity = upsert_opportunity
        self._delete_opportunity = delete_opportunity
        self._get_company_by_external_id = get_company_by_external_id
        self._create_company = create_company
        self._upsert_company = upsert_company
        self._delete_company = delete_company
        self._get_activity_paging_token = get_activity_paging_token
        self._list_activity_types = list_activity_types
        self._list_activities = list_activities
        self._create_lead = create_lead
        self._upsert_lead_by_email = upsert_lead_by_email
        self._get_lead = get_lead
        self._find_leads_by_email = find_leads_by_email
        self._update_lead = update_lead
        self._client = client

    def get_opportunity_by_external_id(self) -> Query[GetOpportunityByExternalIDInput, OpportunityProfile]:
        return self._get_opportunity_by_external_id

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, OpportunityWriteResult]:
        return self._create_opportunity

    def upsert_opportunity(self) -> Mutation[UpsertOpportunityInput, OpportunityWriteResult]:
        return self._upsert_opportunity

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, DeletedOpportunity]:
        return self._delete_opportunity

    def get_company_by_external_id(self) -> Query[GetCompanyByExternalIDInput, CompanyProfile]:
        return self._get_company_by_external_id

    def create_company(self) -> Mutation[CreateCompanyInput, CompanyWriteResult]:
        return self._create_company

    def upsert_company(self) -> Mutation[UpsertCompanyInput, CompanyWriteResult]:
        return self._upsert_company

    def delete_company(self) -> Mutation[DeleteCompanyInput, DeletedCompany]:
        return self._delete_company

    def get_activity_paging_token(self) -> Query[GetActivityPagingTokenInput, ActivityPagingToken]:
        return self._get_activity_paging_token

    def list_activity_types(self) -> Query[ListActivityTypesInput, ActivityTypes]:
        return self._list_activity_types

    def list_activities(self) -> Query[ListActivitiesInput, ActivityPage]:
        return self._list_activities

    def create_lead(self) -> Mutation[CreateLeadInput, CreatedLead]:
        return self._create_lead

    def upsert_lead_by_email(self) -> Mutation[UpsertLeadByEmailInput, SyncedLead]:
        return self._upsert_lead_by_email

    def get_lead(self) -> Query[GetLeadInput, LeadProfile]:
        return self._get_lead

    def find_leads_by_email(self) -> Query[FindLeadsByEmailInput, LeadProfilesPage]:
        return self._find_leads_by_email

    def update_lead(self) -> Mutation[UpdateLeadInput, UpdatedLead]:
        return self._update_lead

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "adobe_marketo.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Adobe Marketo Engage connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.adobe_marketo.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Adobe Marketo Engage client is required")
    return Connection(reference, client.get_opportunity_by_external_id(), client.create_opportunity(), client.upsert_opportunity(), client.delete_opportunity(), client.get_company_by_external_id(), client.create_company(), client.upsert_company(), client.delete_company(), client.get_activity_paging_token(), client.list_activity_types(), client.list_activities(), client.create_lead(), client.upsert_lead_by_email(), client.get_lead(), client.find_leads_by_email(), client.update_lead(), client)

setattr(new_connection, '__module__', 'dex_connectors.adobe_marketo.connection')


def new_connection_with_operations(
    get_opportunity_by_external_id: Query[GetOpportunityByExternalIDInput, OpportunityProfile],
    create_opportunity: Mutation[CreateOpportunityInput, OpportunityWriteResult],
    upsert_opportunity: Mutation[UpsertOpportunityInput, OpportunityWriteResult],
    delete_opportunity: Mutation[DeleteOpportunityInput, DeletedOpportunity],
    get_company_by_external_id: Query[GetCompanyByExternalIDInput, CompanyProfile],
    create_company: Mutation[CreateCompanyInput, CompanyWriteResult],
    upsert_company: Mutation[UpsertCompanyInput, CompanyWriteResult],
    delete_company: Mutation[DeleteCompanyInput, DeletedCompany],
    get_activity_paging_token: Query[GetActivityPagingTokenInput, ActivityPagingToken],
    list_activity_types: Query[ListActivityTypesInput, ActivityTypes],
    list_activities: Query[ListActivitiesInput, ActivityPage],
    create_lead: Mutation[CreateLeadInput, CreatedLead],
    upsert_lead_by_email: Mutation[UpsertLeadByEmailInput, SyncedLead],
    get_lead: Query[GetLeadInput, LeadProfile],
    find_leads_by_email: Query[FindLeadsByEmailInput, LeadProfilesPage],
    update_lead: Mutation[UpdateLeadInput, UpdatedLead],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_opportunity_by_external_id, create_opportunity, upsert_opportunity, delete_opportunity, get_company_by_external_id, create_company, upsert_company, delete_company, get_activity_paging_token, list_activity_types, list_activities, create_lead, upsert_lead_by_email, get_lead, find_leads_by_email, update_lead)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.adobe_marketo.connection')


class CredentialMaterialError(ValueError):
    "Stored Adobe Marketo Engage credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Adobe Marketo Engage stored credential does not match the connector credential fields")
    if set(material) - set(('client_id', 'client_secret', 'access_token')):
        raise CredentialMaterialError("Adobe Marketo Engage stored credential does not match the connector credential fields")
    is_shared = shared
    client_id = material.get("client_id")
    if client_id is not None and not (isinstance(client_id, str)):
        raise CredentialMaterialError("Adobe Marketo Engage credential client_id has an invalid type")
    client_secret = material.get("client_secret")
    if client_secret is not None and not (isinstance(client_secret, str)):
        raise CredentialMaterialError("Adobe Marketo Engage credential client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Adobe Marketo Engage credential access_token has an invalid type")
    if not client_id:
        raise CredentialMaterialError("Adobe Marketo Engage credential client_id is required")
    if not client_secret and not is_shared:
        raise CredentialMaterialError("Adobe Marketo Engage credential client_secret is required")
    if not access_token and is_shared:
        raise CredentialMaterialError("Adobe Marketo Engage credential access_token is required")
    return Credentials(client_id, SecretString(client_secret or ''), SecretString(access_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.client_id:
        material["client_id"] = credentials.client_id
    if credentials.client_secret.reveal():
        material["client_secret"] = credentials.client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Adobe Marketo Engage", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Adobe Marketo Engage connection requires loaded project configuration")
    reference = ConnectionRef(PROVIDER, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Adobe Marketo Engage project connection is missing or duplicated")
    if matching[0].provider != PROVIDER:
        raise ValueError("Adobe Marketo Engage project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.adobe_marketo.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"restEndpoint", "tokenEndpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Adobe Marketo Engage configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "restEndpoint" in value:
        rest_endpoint = value["restEndpoint"]
        if not (isinstance(rest_endpoint, str) and bool(rest_endpoint)):
            raise ValueError("Adobe Marketo Engage configuration restEndpoint has an invalid type")
        config_arguments['rest_endpoint'] = rest_endpoint
    else:
        raise ValueError("Adobe Marketo Engage configuration restEndpoint is required")
    if "tokenEndpoint" in value:
        token_endpoint = value["tokenEndpoint"]
        if not (isinstance(token_endpoint, str) and bool(token_endpoint)):
            raise ValueError("Adobe Marketo Engage configuration tokenEndpoint has an invalid type")
        config_arguments['token_endpoint'] = token_endpoint
    else:
        raise ValueError("Adobe Marketo Engage configuration tokenEndpoint is required")
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Adobe Marketo Engage configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Adobe Marketo Engage configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
