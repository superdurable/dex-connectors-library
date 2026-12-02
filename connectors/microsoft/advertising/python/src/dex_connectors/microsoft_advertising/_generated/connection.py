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
from .definitions import CONNECTOR_ID, CREATE_AD_GROUP_DEFINITION, CREATE_CAMPAIGN_DEFINITION, CREATE_KEYWORD_DEFINITION, CREATE_RESPONSIVE_SEARCH_AD_DEFINITION, DELETE_AD_DEFINITION, DELETE_AD_GROUP_DEFINITION, DELETE_CAMPAIGN_DEFINITION, DELETE_KEYWORD_DEFINITION, GET_AD_DEFINITION, GET_AD_GROUP_DEFINITION, GET_CAMPAIGN_DEFINITION, GET_KEYWORD_DEFINITION, LIST_ADS_DEFINITION, LIST_AD_GROUPS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_KEYWORDS_DEFINITION, UPDATE_AD_DEFINITION, UPDATE_AD_GROUP_DEFINITION, UPDATE_CAMPAIGN_DEFINITION, UPDATE_KEYWORD_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import AdGroupMutationResult, AdGroupSummary, AdGroupsPage, AdMutationResult, AdSummary, AdsPage, CampaignMutationResult, CampaignSummary, CampaignsPage, CreateAdGroupInput, CreateCampaignInput, CreateKeywordInput, CreateResponsiveSearchAdInput, DeleteAdGroupInput, DeleteAdInput, DeleteCampaignInput, DeleteKeywordInput, GetAdGroupInput, GetAdInput, GetCampaignInput, GetKeywordInput, KeywordMutationResult, KeywordSummary, KeywordsPage, ListAdGroupsInput, ListAdsInput, ListCampaignsInput, ListKeywordsInput, UpdateAdGroupInput, UpdateAdInput, UpdateCampaignInput, UpdateKeywordInput

class Connection:

    __slots__ = ('_list_ads', '_get_ad', '_create_responsive_search_ad', '_update_ad', '_delete_ad', '_list_keywords', '_get_keyword', '_create_keyword', '_update_keyword', '_delete_keyword', '_list_ad_groups', '_get_ad_group', '_create_ad_group', '_update_ad_group', '_delete_ad_group', '_get_campaign', '_create_campaign', '_update_campaign', '_delete_campaign', '_list_campaigns', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_ads: Query[ListAdsInput, AdsPage],
        get_ad: Query[GetAdInput, AdSummary],
        create_responsive_search_ad: Mutation[CreateResponsiveSearchAdInput, AdMutationResult],
        update_ad: Mutation[UpdateAdInput, AdMutationResult],
        delete_ad: Mutation[DeleteAdInput, AdMutationResult],
        list_keywords: Query[ListKeywordsInput, KeywordsPage],
        get_keyword: Query[GetKeywordInput, KeywordSummary],
        create_keyword: Mutation[CreateKeywordInput, KeywordMutationResult],
        update_keyword: Mutation[UpdateKeywordInput, KeywordMutationResult],
        delete_keyword: Mutation[DeleteKeywordInput, KeywordMutationResult],
        list_ad_groups: Query[ListAdGroupsInput, AdGroupsPage],
        get_ad_group: Query[GetAdGroupInput, AdGroupSummary],
        create_ad_group: Mutation[CreateAdGroupInput, AdGroupMutationResult],
        update_ad_group: Mutation[UpdateAdGroupInput, AdGroupMutationResult],
        delete_ad_group: Mutation[DeleteAdGroupInput, AdGroupMutationResult],
        get_campaign: Query[GetCampaignInput, CampaignSummary],
        create_campaign: Mutation[CreateCampaignInput, CampaignMutationResult],
        update_campaign: Mutation[UpdateCampaignInput, CampaignMutationResult],
        delete_campaign: Mutation[DeleteCampaignInput, CampaignMutationResult],
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_ads is None or get_ad is None or create_responsive_search_ad is None or update_ad is None or delete_ad is None or list_keywords is None or get_keyword is None or create_keyword is None or update_keyword is None or delete_keyword is None or list_ad_groups is None or get_ad_group is None or create_ad_group is None or update_ad_group is None or delete_ad_group is None or get_campaign is None or create_campaign is None or update_campaign is None or delete_campaign is None or list_campaigns is None:
            raise ValueError("Microsoft Advertising connection provider and operations are required")
        if list_ads.definition().operation != LIST_ADS_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if get_ad.definition().operation != GET_AD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if create_responsive_search_ad.definition().operation != CREATE_RESPONSIVE_SEARCH_AD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if update_ad.definition().operation != UPDATE_AD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if delete_ad.definition().operation != DELETE_AD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if list_keywords.definition().operation != LIST_KEYWORDS_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if get_keyword.definition().operation != GET_KEYWORD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if create_keyword.definition().operation != CREATE_KEYWORD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if update_keyword.definition().operation != UPDATE_KEYWORD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if delete_keyword.definition().operation != DELETE_KEYWORD_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if list_ad_groups.definition().operation != LIST_AD_GROUPS_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if get_ad_group.definition().operation != GET_AD_GROUP_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if create_ad_group.definition().operation != CREATE_AD_GROUP_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if update_ad_group.definition().operation != UPDATE_AD_GROUP_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if delete_ad_group.definition().operation != DELETE_AD_GROUP_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if get_campaign.definition().operation != GET_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if create_campaign.definition().operation != CREATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if update_campaign.definition().operation != UPDATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if delete_campaign.definition().operation != DELETE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Microsoft Advertising connection operation identity differs")
        self.reference = reference
        self._list_ads = list_ads
        self._get_ad = get_ad
        self._create_responsive_search_ad = create_responsive_search_ad
        self._update_ad = update_ad
        self._delete_ad = delete_ad
        self._list_keywords = list_keywords
        self._get_keyword = get_keyword
        self._create_keyword = create_keyword
        self._update_keyword = update_keyword
        self._delete_keyword = delete_keyword
        self._list_ad_groups = list_ad_groups
        self._get_ad_group = get_ad_group
        self._create_ad_group = create_ad_group
        self._update_ad_group = update_ad_group
        self._delete_ad_group = delete_ad_group
        self._get_campaign = get_campaign
        self._create_campaign = create_campaign
        self._update_campaign = update_campaign
        self._delete_campaign = delete_campaign
        self._list_campaigns = list_campaigns
        self._client = client

    def list_ads(self) -> Query[ListAdsInput, AdsPage]:
        return self._list_ads

    def get_ad(self) -> Query[GetAdInput, AdSummary]:
        return self._get_ad

    def create_responsive_search_ad(self) -> Mutation[CreateResponsiveSearchAdInput, AdMutationResult]:
        return self._create_responsive_search_ad

    def update_ad(self) -> Mutation[UpdateAdInput, AdMutationResult]:
        return self._update_ad

    def delete_ad(self) -> Mutation[DeleteAdInput, AdMutationResult]:
        return self._delete_ad

    def list_keywords(self) -> Query[ListKeywordsInput, KeywordsPage]:
        return self._list_keywords

    def get_keyword(self) -> Query[GetKeywordInput, KeywordSummary]:
        return self._get_keyword

    def create_keyword(self) -> Mutation[CreateKeywordInput, KeywordMutationResult]:
        return self._create_keyword

    def update_keyword(self) -> Mutation[UpdateKeywordInput, KeywordMutationResult]:
        return self._update_keyword

    def delete_keyword(self) -> Mutation[DeleteKeywordInput, KeywordMutationResult]:
        return self._delete_keyword

    def list_ad_groups(self) -> Query[ListAdGroupsInput, AdGroupsPage]:
        return self._list_ad_groups

    def get_ad_group(self) -> Query[GetAdGroupInput, AdGroupSummary]:
        return self._get_ad_group

    def create_ad_group(self) -> Mutation[CreateAdGroupInput, AdGroupMutationResult]:
        return self._create_ad_group

    def update_ad_group(self) -> Mutation[UpdateAdGroupInput, AdGroupMutationResult]:
        return self._update_ad_group

    def delete_ad_group(self) -> Mutation[DeleteAdGroupInput, AdGroupMutationResult]:
        return self._delete_ad_group

    def get_campaign(self) -> Query[GetCampaignInput, CampaignSummary]:
        return self._get_campaign

    def create_campaign(self) -> Mutation[CreateCampaignInput, CampaignMutationResult]:
        return self._create_campaign

    def update_campaign(self) -> Mutation[UpdateCampaignInput, CampaignMutationResult]:
        return self._update_campaign

    def delete_campaign(self) -> Mutation[DeleteCampaignInput, CampaignMutationResult]:
        return self._delete_campaign

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "microsoft_advertising.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Microsoft Advertising connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.microsoft_advertising.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Microsoft Advertising client is required")
    return Connection(reference, client.list_ads(), client.get_ad(), client.create_responsive_search_ad(), client.update_ad(), client.delete_ad(), client.list_keywords(), client.get_keyword(), client.create_keyword(), client.update_keyword(), client.delete_keyword(), client.list_ad_groups(), client.get_ad_group(), client.create_ad_group(), client.update_ad_group(), client.delete_ad_group(), client.get_campaign(), client.create_campaign(), client.update_campaign(), client.delete_campaign(), client.list_campaigns(), client)

setattr(new_connection, '__module__', 'dex_connectors.microsoft_advertising.connection')


def new_connection_with_operations(
    list_ads: Query[ListAdsInput, AdsPage],
    get_ad: Query[GetAdInput, AdSummary],
    create_responsive_search_ad: Mutation[CreateResponsiveSearchAdInput, AdMutationResult],
    update_ad: Mutation[UpdateAdInput, AdMutationResult],
    delete_ad: Mutation[DeleteAdInput, AdMutationResult],
    list_keywords: Query[ListKeywordsInput, KeywordsPage],
    get_keyword: Query[GetKeywordInput, KeywordSummary],
    create_keyword: Mutation[CreateKeywordInput, KeywordMutationResult],
    update_keyword: Mutation[UpdateKeywordInput, KeywordMutationResult],
    delete_keyword: Mutation[DeleteKeywordInput, KeywordMutationResult],
    list_ad_groups: Query[ListAdGroupsInput, AdGroupsPage],
    get_ad_group: Query[GetAdGroupInput, AdGroupSummary],
    create_ad_group: Mutation[CreateAdGroupInput, AdGroupMutationResult],
    update_ad_group: Mutation[UpdateAdGroupInput, AdGroupMutationResult],
    delete_ad_group: Mutation[DeleteAdGroupInput, AdGroupMutationResult],
    get_campaign: Query[GetCampaignInput, CampaignSummary],
    create_campaign: Mutation[CreateCampaignInput, CampaignMutationResult],
    update_campaign: Mutation[UpdateCampaignInput, CampaignMutationResult],
    delete_campaign: Mutation[DeleteCampaignInput, CampaignMutationResult],
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_ads, get_ad, create_responsive_search_ad, update_ad, delete_ad, list_keywords, get_keyword, create_keyword, update_keyword, delete_keyword, list_ad_groups, get_ad_group, create_ad_group, update_ad_group, delete_ad_group, get_campaign, create_campaign, update_campaign, delete_campaign, list_campaigns)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.microsoft_advertising.connection')


class CredentialMaterialError(ValueError):
    "Stored Microsoft Advertising credential material fails the connector credential checks, so no retry can succeed."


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
        raise CredentialMaterialError("Microsoft Advertising stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'developer_token', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Microsoft Advertising stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Microsoft Advertising credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Microsoft Advertising credential oauth_client_secret has an invalid type")
    developer_token = material.get("developer_token")
    if developer_token is not None and not (isinstance(developer_token, str)):
        raise CredentialMaterialError("Microsoft Advertising credential developer_token has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Microsoft Advertising credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Microsoft Advertising credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Microsoft Advertising credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Microsoft Advertising credential oauth_client_secret is required")
    if not developer_token:
        raise CredentialMaterialError("Microsoft Advertising credential developer_token is required")
    if not access_token:
        raise CredentialMaterialError("Microsoft Advertising credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Microsoft Advertising credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(developer_token), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.developer_token.reveal():
        material["developer_token"] = credentials.developer_token.reveal()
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
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Microsoft Advertising", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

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
        raise ValueError("Microsoft Advertising connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Microsoft Advertising project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Microsoft Advertising project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.microsoft_advertising.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "customerId", "timeout", "maxResponseBytes"}:
        raise ValueError("Microsoft Advertising configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Microsoft Advertising configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "customerId" in value:
        customer_id = value["customerId"]
        if not (isinstance(customer_id, str)):
            raise ValueError("Microsoft Advertising configuration customerId has an invalid type")
        config_arguments['customer_id'] = customer_id
    else:
        raise ValueError("Microsoft Advertising configuration customerId is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Microsoft Advertising configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Microsoft Advertising configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
