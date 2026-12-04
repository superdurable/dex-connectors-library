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
from .definitions import CONNECTOR_ID, CREATE_CAMPAIGN_DEFINITION, GET_CAMPAIGN_DEFINITION, LIST_ACCESSIBLE_CUSTOMERS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, REMOVE_CAMPAIGN_DEFINITION, UPDATE_CAMPAIGN_STATUS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AccessibleCustomers, CampaignMutationResult, CampaignPage, CampaignRow, CreateCampaignInput, GetCampaignInput, ListAccessibleCustomersInput, ListCampaignsInput, UpdateCampaignStatusInput

class Connection:

    __slots__ = ('_list_accessible_customers', '_list_campaigns', '_get_campaign', '_create_campaign', '_update_campaign_status', '_remove_campaign', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_accessible_customers: Query[ListAccessibleCustomersInput, AccessibleCustomers],
        list_campaigns: Query[ListCampaignsInput, CampaignPage],
        get_campaign: Query[GetCampaignInput, CampaignRow],
        create_campaign: Mutation[CreateCampaignInput, CampaignMutationResult],
        update_campaign_status: Mutation[UpdateCampaignStatusInput, CampaignMutationResult],
        remove_campaign: Mutation[GetCampaignInput, CampaignMutationResult],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_accessible_customers is None or list_campaigns is None or get_campaign is None or create_campaign is None or update_campaign_status is None or remove_campaign is None:
            raise ValueError("Google Ads connection provider and operations are required")
        if list_accessible_customers.definition().operation != LIST_ACCESSIBLE_CUSTOMERS_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        if get_campaign.definition().operation != GET_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        if create_campaign.definition().operation != CREATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        if update_campaign_status.definition().operation != UPDATE_CAMPAIGN_STATUS_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        if remove_campaign.definition().operation != REMOVE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Google Ads connection operation identity differs")
        self.reference = reference
        self._list_accessible_customers = list_accessible_customers
        self._list_campaigns = list_campaigns
        self._get_campaign = get_campaign
        self._create_campaign = create_campaign
        self._update_campaign_status = update_campaign_status
        self._remove_campaign = remove_campaign
        self._client = client

    def list_accessible_customers(self) -> Query[ListAccessibleCustomersInput, AccessibleCustomers]:
        return self._list_accessible_customers

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignPage]:
        return self._list_campaigns

    def get_campaign(self) -> Query[GetCampaignInput, CampaignRow]:
        return self._get_campaign

    def create_campaign(self) -> Mutation[CreateCampaignInput, CampaignMutationResult]:
        return self._create_campaign

    def update_campaign_status(self) -> Mutation[UpdateCampaignStatusInput, CampaignMutationResult]:
        return self._update_campaign_status

    def remove_campaign(self) -> Mutation[GetCampaignInput, CampaignMutationResult]:
        return self._remove_campaign

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "google_ads.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Google Ads connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.google_ads.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Google Ads client is required")
    return Connection(reference, client.list_accessible_customers(), client.list_campaigns(), client.get_campaign(), client.create_campaign(), client.update_campaign_status(), client.remove_campaign(), client)

setattr(new_connection, '__module__', 'dex_connectors.google_ads.connection')


def new_connection_with_operations(
    list_accessible_customers: Query[ListAccessibleCustomersInput, AccessibleCustomers],
    list_campaigns: Query[ListCampaignsInput, CampaignPage],
    get_campaign: Query[GetCampaignInput, CampaignRow],
    create_campaign: Mutation[CreateCampaignInput, CampaignMutationResult],
    update_campaign_status: Mutation[UpdateCampaignStatusInput, CampaignMutationResult],
    remove_campaign: Mutation[GetCampaignInput, CampaignMutationResult],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_accessible_customers, list_campaigns, get_campaign, create_campaign, update_campaign_status, remove_campaign)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.google_ads.connection')


class CredentialMaterialError(ValueError):
    "Stored Google Ads credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Google Ads stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Google Ads stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Google Ads credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Google Ads credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Google Ads credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Google Ads credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Google Ads credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Google Ads credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Google Ads credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Google Ads credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Google Ads", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Google Ads connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Google Ads project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Google Ads project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.google_ads.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Google Ads configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Google Ads configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Google Ads configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Google Ads configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
