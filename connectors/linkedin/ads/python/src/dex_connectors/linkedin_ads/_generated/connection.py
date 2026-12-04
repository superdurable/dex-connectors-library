# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_AD_ACCOUNT_DEFINITION, GET_CAMPAIGN_DEFINITION, GET_CAMPAIGN_GROUP_DEFINITION, GET_CREATIVE_DEFINITION, LIST_AD_ACCOUNTS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CAMPAIGN_GROUPS_DEFINITION, LIST_CREATIVES_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AdAccount, AdAccountsPage, Campaign, CampaignGroup, CampaignGroupsPage, CampaignsPage, Creative, CreativesPage, GetAdAccountInput, GetCampaignGroupInput, GetCampaignInput, GetCreativeInput, ListAdAccountsInput, ListCampaignGroupsInput, ListCampaignsInput, ListCreativesInput

class Connection:

    __slots__ = ('_list_ad_accounts', '_list_campaign_groups', '_list_campaigns', '_list_creatives', '_get_ad_account', '_get_campaign_group', '_get_campaign', '_get_creative', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_ad_accounts: Query[ListAdAccountsInput, AdAccountsPage],
        list_campaign_groups: Query[ListCampaignGroupsInput, CampaignGroupsPage],
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        list_creatives: Query[ListCreativesInput, CreativesPage],
        get_ad_account: Query[GetAdAccountInput, AdAccount],
        get_campaign_group: Query[GetCampaignGroupInput, CampaignGroup],
        get_campaign: Query[GetCampaignInput, Campaign],
        get_creative: Query[GetCreativeInput, Creative],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_ad_accounts is None or list_campaign_groups is None or list_campaigns is None or list_creatives is None or get_ad_account is None or get_campaign_group is None or get_campaign is None or get_creative is None:
            raise ValueError("LinkedIn Ads connection provider and operations are required")
        if list_ad_accounts.definition().operation != LIST_AD_ACCOUNTS_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if list_campaign_groups.definition().operation != LIST_CAMPAIGN_GROUPS_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if list_creatives.definition().operation != LIST_CREATIVES_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if get_ad_account.definition().operation != GET_AD_ACCOUNT_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if get_campaign_group.definition().operation != GET_CAMPAIGN_GROUP_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if get_campaign.definition().operation != GET_CAMPAIGN_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        if get_creative.definition().operation != GET_CREATIVE_DEFINITION.operation:
            raise ValueError("LinkedIn Ads connection operation identity differs")
        self.reference = reference
        self._list_ad_accounts = list_ad_accounts
        self._list_campaign_groups = list_campaign_groups
        self._list_campaigns = list_campaigns
        self._list_creatives = list_creatives
        self._get_ad_account = get_ad_account
        self._get_campaign_group = get_campaign_group
        self._get_campaign = get_campaign
        self._get_creative = get_creative
        self._client = client

    def list_ad_accounts(self) -> Query[ListAdAccountsInput, AdAccountsPage]:
        return self._list_ad_accounts

    def list_campaign_groups(self) -> Query[ListCampaignGroupsInput, CampaignGroupsPage]:
        return self._list_campaign_groups

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    def list_creatives(self) -> Query[ListCreativesInput, CreativesPage]:
        return self._list_creatives

    def get_ad_account(self) -> Query[GetAdAccountInput, AdAccount]:
        return self._get_ad_account

    def get_campaign_group(self) -> Query[GetCampaignGroupInput, CampaignGroup]:
        return self._get_campaign_group

    def get_campaign(self) -> Query[GetCampaignInput, Campaign]:
        return self._get_campaign

    def get_creative(self) -> Query[GetCreativeInput, Creative]:
        return self._get_creative

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "linkedin_ads.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("LinkedIn Ads connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.linkedin_ads.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("LinkedIn Ads client is required")
    return Connection(reference, client.list_ad_accounts(), client.list_campaign_groups(), client.list_campaigns(), client.list_creatives(), client.get_ad_account(), client.get_campaign_group(), client.get_campaign(), client.get_creative(), client)

setattr(new_connection, '__module__', 'dex_connectors.linkedin_ads.connection')


def new_connection_with_operations(
    list_ad_accounts: Query[ListAdAccountsInput, AdAccountsPage],
    list_campaign_groups: Query[ListCampaignGroupsInput, CampaignGroupsPage],
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    list_creatives: Query[ListCreativesInput, CreativesPage],
    get_ad_account: Query[GetAdAccountInput, AdAccount],
    get_campaign_group: Query[GetCampaignGroupInput, CampaignGroup],
    get_campaign: Query[GetCampaignInput, Campaign],
    get_creative: Query[GetCreativeInput, Creative],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_ad_accounts, list_campaign_groups, list_campaigns, list_creatives, get_ad_account, get_campaign_group, get_campaign, get_creative)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.linkedin_ads.connection')


class CredentialMaterialError(ValueError):
    "Stored LinkedIn Ads credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("LinkedIn Ads stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("LinkedIn Ads stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("LinkedIn Ads credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("LinkedIn Ads credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("LinkedIn Ads credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("LinkedIn Ads credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("LinkedIn Ads credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("LinkedIn Ads credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("LinkedIn Ads credential access_token is required")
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("LinkedIn Ads", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("LinkedIn Ads connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("LinkedIn Ads project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("LinkedIn Ads project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.linkedin_ads.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "marketingVersion", "timeout", "maxResponseBytes"}:
        raise ValueError("LinkedIn Ads configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value and value["baseUrl"] != '':
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("LinkedIn Ads configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "marketingVersion" in value and value["marketingVersion"] != '':
        marketing_version = value["marketingVersion"]
        if not (isinstance(marketing_version, str)):
            raise ValueError("LinkedIn Ads configuration marketingVersion has an invalid type")
        config_arguments['marketing_version'] = marketing_version
    if "timeout" in value and value["timeout"] != '':
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("LinkedIn Ads configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value and value["maxResponseBytes"] != '':
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("LinkedIn Ads configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
