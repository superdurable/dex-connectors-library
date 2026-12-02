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
from .definitions import CONNECTOR_ID, CREATE_ACCOUNT_DEFINITION, CREATE_ACTIVITY_DEFINITION, CREATE_CONTACT_DEFINITION, CREATE_LEAD_DEFINITION, CREATE_OPPORTUNITY_DEFINITION, DELETE_ACCOUNT_DEFINITION, DELETE_ACTIVITY_DEFINITION, DELETE_CONTACT_DEFINITION, DELETE_LEAD_DEFINITION, DELETE_OPPORTUNITY_DEFINITION, GET_ACCOUNT_DEFINITION, GET_ACTIVITY_DEFINITION, GET_CONTACT_DEFINITION, GET_LEAD_DEFINITION, GET_OPPORTUNITY_DEFINITION, LIST_ACCOUNTS_DEFINITION, LIST_ACTIVITIES_DEFINITION, LIST_CONTACTS_DEFINITION, LIST_LEADS_DEFINITION, LIST_OPPORTUNITIES_DEFINITION, UPDATE_ACCOUNT_DEFINITION, UPDATE_ACTIVITY_DEFINITION, UPDATE_CONTACT_DEFINITION, UPDATE_LEAD_DEFINITION, UPDATE_OPPORTUNITY_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AccountSummary, AccountWriteOutput, AccountsPage, ActivitiesPage, ActivitySummary, ActivityWriteOutput, ContactSummary, ContactWriteOutput, ContactsPage, CreateAccountInput, CreateActivityInput, CreateContactInput, CreateLeadInput, CreateOpportunityInput, DeleteAccountInput, DeleteActivityInput, DeleteContactInput, DeleteLeadInput, DeleteOpportunityInput, GetAccountInput, GetActivityInput, GetContactInput, GetLeadInput, GetOpportunityInput, LeadSummary, LeadWriteOutput, LeadsPage, ListAccountsInput, ListActivitiesInput, ListContactsInput, ListLeadsInput, ListOpportunitiesInput, OpportunitiesPage, OpportunitySummary, OpportunityWriteOutput, UpdateAccountInput, UpdateActivityInput, UpdateContactInput, UpdateLeadInput, UpdateOpportunityInput

class Connection:

    __slots__ = ('_get_lead', '_list_leads', '_create_lead', '_update_lead', '_delete_lead', '_get_account', '_list_accounts', '_create_account', '_update_account', '_delete_account', '_get_opportunity', '_list_opportunities', '_create_opportunity', '_update_opportunity', '_delete_opportunity', '_get_activity', '_list_activities', '_create_activity', '_update_activity', '_delete_activity', '_get_contact', '_list_contacts', '_create_contact', '_update_contact', '_delete_contact', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_lead: Query[GetLeadInput, LeadSummary],
        list_leads: Query[ListLeadsInput, LeadsPage],
        create_lead: Mutation[CreateLeadInput, LeadSummary],
        update_lead: Mutation[UpdateLeadInput, LeadWriteOutput],
        delete_lead: Mutation[DeleteLeadInput, LeadWriteOutput],
        get_account: Query[GetAccountInput, AccountSummary],
        list_accounts: Query[ListAccountsInput, AccountsPage],
        create_account: Mutation[CreateAccountInput, AccountSummary],
        update_account: Mutation[UpdateAccountInput, AccountWriteOutput],
        delete_account: Mutation[DeleteAccountInput, AccountWriteOutput],
        get_opportunity: Query[GetOpportunityInput, OpportunitySummary],
        list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
        create_opportunity: Mutation[CreateOpportunityInput, OpportunitySummary],
        update_opportunity: Mutation[UpdateOpportunityInput, OpportunityWriteOutput],
        delete_opportunity: Mutation[DeleteOpportunityInput, OpportunityWriteOutput],
        get_activity: Query[GetActivityInput, ActivitySummary],
        list_activities: Query[ListActivitiesInput, ActivitiesPage],
        create_activity: Mutation[CreateActivityInput, ActivitySummary],
        update_activity: Mutation[UpdateActivityInput, ActivityWriteOutput],
        delete_activity: Mutation[DeleteActivityInput, ActivityWriteOutput],
        get_contact: Query[GetContactInput, ContactSummary],
        list_contacts: Query[ListContactsInput, ContactsPage],
        create_contact: Mutation[CreateContactInput, ContactSummary],
        update_contact: Mutation[UpdateContactInput, ContactWriteOutput],
        delete_contact: Mutation[DeleteContactInput, ContactWriteOutput],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_lead is None or list_leads is None or create_lead is None or update_lead is None or delete_lead is None or get_account is None or list_accounts is None or create_account is None or update_account is None or delete_account is None or get_opportunity is None or list_opportunities is None or create_opportunity is None or update_opportunity is None or delete_opportunity is None or get_activity is None or list_activities is None or create_activity is None or update_activity is None or delete_activity is None or get_contact is None or list_contacts is None or create_contact is None or update_contact is None or delete_contact is None:
            raise ValueError("Creatio connection provider and operations are required")
        if get_lead.definition().operation != GET_LEAD_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if list_leads.definition().operation != LIST_LEADS_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if create_lead.definition().operation != CREATE_LEAD_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if update_lead.definition().operation != UPDATE_LEAD_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if delete_lead.definition().operation != DELETE_LEAD_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if get_account.definition().operation != GET_ACCOUNT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if list_accounts.definition().operation != LIST_ACCOUNTS_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if create_account.definition().operation != CREATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if update_account.definition().operation != UPDATE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if delete_account.definition().operation != DELETE_ACCOUNT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if get_opportunity.definition().operation != GET_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if list_opportunities.definition().operation != LIST_OPPORTUNITIES_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if create_opportunity.definition().operation != CREATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if update_opportunity.definition().operation != UPDATE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if delete_opportunity.definition().operation != DELETE_OPPORTUNITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if get_activity.definition().operation != GET_ACTIVITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if list_activities.definition().operation != LIST_ACTIVITIES_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if create_activity.definition().operation != CREATE_ACTIVITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if update_activity.definition().operation != UPDATE_ACTIVITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if delete_activity.definition().operation != DELETE_ACTIVITY_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if get_contact.definition().operation != GET_CONTACT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if list_contacts.definition().operation != LIST_CONTACTS_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if create_contact.definition().operation != CREATE_CONTACT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if update_contact.definition().operation != UPDATE_CONTACT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        if delete_contact.definition().operation != DELETE_CONTACT_DEFINITION.operation:
            raise ValueError("Creatio connection operation identity differs")
        self.reference = reference
        self._get_lead = get_lead
        self._list_leads = list_leads
        self._create_lead = create_lead
        self._update_lead = update_lead
        self._delete_lead = delete_lead
        self._get_account = get_account
        self._list_accounts = list_accounts
        self._create_account = create_account
        self._update_account = update_account
        self._delete_account = delete_account
        self._get_opportunity = get_opportunity
        self._list_opportunities = list_opportunities
        self._create_opportunity = create_opportunity
        self._update_opportunity = update_opportunity
        self._delete_opportunity = delete_opportunity
        self._get_activity = get_activity
        self._list_activities = list_activities
        self._create_activity = create_activity
        self._update_activity = update_activity
        self._delete_activity = delete_activity
        self._get_contact = get_contact
        self._list_contacts = list_contacts
        self._create_contact = create_contact
        self._update_contact = update_contact
        self._delete_contact = delete_contact
        self._client = client

    def get_lead(self) -> Query[GetLeadInput, LeadSummary]:
        return self._get_lead

    def list_leads(self) -> Query[ListLeadsInput, LeadsPage]:
        return self._list_leads

    def create_lead(self) -> Mutation[CreateLeadInput, LeadSummary]:
        return self._create_lead

    def update_lead(self) -> Mutation[UpdateLeadInput, LeadWriteOutput]:
        return self._update_lead

    def delete_lead(self) -> Mutation[DeleteLeadInput, LeadWriteOutput]:
        return self._delete_lead

    def get_account(self) -> Query[GetAccountInput, AccountSummary]:
        return self._get_account

    def list_accounts(self) -> Query[ListAccountsInput, AccountsPage]:
        return self._list_accounts

    def create_account(self) -> Mutation[CreateAccountInput, AccountSummary]:
        return self._create_account

    def update_account(self) -> Mutation[UpdateAccountInput, AccountWriteOutput]:
        return self._update_account

    def delete_account(self) -> Mutation[DeleteAccountInput, AccountWriteOutput]:
        return self._delete_account

    def get_opportunity(self) -> Query[GetOpportunityInput, OpportunitySummary]:
        return self._get_opportunity

    def list_opportunities(self) -> Query[ListOpportunitiesInput, OpportunitiesPage]:
        return self._list_opportunities

    def create_opportunity(self) -> Mutation[CreateOpportunityInput, OpportunitySummary]:
        return self._create_opportunity

    def update_opportunity(self) -> Mutation[UpdateOpportunityInput, OpportunityWriteOutput]:
        return self._update_opportunity

    def delete_opportunity(self) -> Mutation[DeleteOpportunityInput, OpportunityWriteOutput]:
        return self._delete_opportunity

    def get_activity(self) -> Query[GetActivityInput, ActivitySummary]:
        return self._get_activity

    def list_activities(self) -> Query[ListActivitiesInput, ActivitiesPage]:
        return self._list_activities

    def create_activity(self) -> Mutation[CreateActivityInput, ActivitySummary]:
        return self._create_activity

    def update_activity(self) -> Mutation[UpdateActivityInput, ActivityWriteOutput]:
        return self._update_activity

    def delete_activity(self) -> Mutation[DeleteActivityInput, ActivityWriteOutput]:
        return self._delete_activity

    def get_contact(self) -> Query[GetContactInput, ContactSummary]:
        return self._get_contact

    def list_contacts(self) -> Query[ListContactsInput, ContactsPage]:
        return self._list_contacts

    def create_contact(self) -> Mutation[CreateContactInput, ContactSummary]:
        return self._create_contact

    def update_contact(self) -> Mutation[UpdateContactInput, ContactWriteOutput]:
        return self._update_contact

    def delete_contact(self) -> Mutation[DeleteContactInput, ContactWriteOutput]:
        return self._delete_contact

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "creatio.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Creatio connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.creatio.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Creatio client is required")
    return Connection(reference, client.get_lead(), client.list_leads(), client.create_lead(), client.update_lead(), client.delete_lead(), client.get_account(), client.list_accounts(), client.create_account(), client.update_account(), client.delete_account(), client.get_opportunity(), client.list_opportunities(), client.create_opportunity(), client.update_opportunity(), client.delete_opportunity(), client.get_activity(), client.list_activities(), client.create_activity(), client.update_activity(), client.delete_activity(), client.get_contact(), client.list_contacts(), client.create_contact(), client.update_contact(), client.delete_contact(), client)

setattr(new_connection, '__module__', 'dex_connectors.creatio.connection')


def new_connection_with_operations(
    get_lead: Query[GetLeadInput, LeadSummary],
    list_leads: Query[ListLeadsInput, LeadsPage],
    create_lead: Mutation[CreateLeadInput, LeadSummary],
    update_lead: Mutation[UpdateLeadInput, LeadWriteOutput],
    delete_lead: Mutation[DeleteLeadInput, LeadWriteOutput],
    get_account: Query[GetAccountInput, AccountSummary],
    list_accounts: Query[ListAccountsInput, AccountsPage],
    create_account: Mutation[CreateAccountInput, AccountSummary],
    update_account: Mutation[UpdateAccountInput, AccountWriteOutput],
    delete_account: Mutation[DeleteAccountInput, AccountWriteOutput],
    get_opportunity: Query[GetOpportunityInput, OpportunitySummary],
    list_opportunities: Query[ListOpportunitiesInput, OpportunitiesPage],
    create_opportunity: Mutation[CreateOpportunityInput, OpportunitySummary],
    update_opportunity: Mutation[UpdateOpportunityInput, OpportunityWriteOutput],
    delete_opportunity: Mutation[DeleteOpportunityInput, OpportunityWriteOutput],
    get_activity: Query[GetActivityInput, ActivitySummary],
    list_activities: Query[ListActivitiesInput, ActivitiesPage],
    create_activity: Mutation[CreateActivityInput, ActivitySummary],
    update_activity: Mutation[UpdateActivityInput, ActivityWriteOutput],
    delete_activity: Mutation[DeleteActivityInput, ActivityWriteOutput],
    get_contact: Query[GetContactInput, ContactSummary],
    list_contacts: Query[ListContactsInput, ContactsPage],
    create_contact: Mutation[CreateContactInput, ContactSummary],
    update_contact: Mutation[UpdateContactInput, ContactWriteOutput],
    delete_contact: Mutation[DeleteContactInput, ContactWriteOutput],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_lead, list_leads, create_lead, update_lead, delete_lead, get_account, list_accounts, create_account, update_account, delete_account, get_opportunity, list_opportunities, create_opportunity, update_opportunity, delete_opportunity, get_activity, list_activities, create_activity, update_activity, delete_activity, get_contact, list_contacts, create_contact, update_contact, delete_contact)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.creatio.connection')


class CredentialMaterialError(ValueError):
    "Stored Creatio credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Creatio stored credential does not match the connector credential fields")
    if set(material) - set(('client_id', 'client_secret', 'access_token')):
        raise CredentialMaterialError("Creatio stored credential does not match the connector credential fields")
    is_shared = shared
    client_id = material.get("client_id")
    if client_id is not None and not (isinstance(client_id, str)):
        raise CredentialMaterialError("Creatio credential client_id has an invalid type")
    client_secret = material.get("client_secret")
    if client_secret is not None and not (isinstance(client_secret, str)):
        raise CredentialMaterialError("Creatio credential client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Creatio credential access_token has an invalid type")
    if not client_id:
        raise CredentialMaterialError("Creatio credential client_id is required")
    if not client_secret and not is_shared:
        raise CredentialMaterialError("Creatio credential client_secret is required")
    if not access_token and is_shared:
        raise CredentialMaterialError("Creatio credential access_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Creatio", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Creatio connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Creatio project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Creatio project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.creatio.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "tokenEndpoint", "timeout", "maxResponseBytes"}:
        raise ValueError("Creatio configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str) and bool(base_url)):
            raise ValueError("Creatio configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    else:
        raise ValueError("Creatio configuration baseUrl is required")
    if "tokenEndpoint" in value:
        token_endpoint = value["tokenEndpoint"]
        if not (isinstance(token_endpoint, str) and bool(token_endpoint)):
            raise ValueError("Creatio configuration tokenEndpoint has an invalid type")
        config_arguments['token_endpoint'] = token_endpoint
    else:
        raise ValueError("Creatio configuration tokenEndpoint is required")
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Creatio configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Creatio configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
