# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Mutation, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, CREATE_ADGROUP_DEFINITION, CREATE_AD_DEFINITION, CREATE_CAMPAIGN_DEFINITION, LIST_ADGROUPS_DEFINITION, LIST_ADS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, UPDATE_ADGROUP_DEFINITION, UPDATE_ADGROUP_STATUS_DEFINITION, UPDATE_AD_DEFINITION, UPDATE_AD_STATUS_DEFINITION, UPDATE_CAMPAIGN_DEFINITION, UPDATE_CAMPAIGN_STATUS_DEFINITION
from ..models import AdWriteResult, AdgroupWriteResult, AdgroupsPage, AdsPage, AdvertisingStatusResult, CampaignWriteResult, CampaignsPage, CreateAdInput, CreateAdgroupInput, CreateCampaignInput, ListAdgroupsInput, ListAdsInput, ListCampaignsInput, UpdateAdInput, UpdateAdStatusInput, UpdateAdgroupInput, UpdateAdgroupStatusInput, UpdateCampaignInput, UpdateCampaignStatusInput

class Connection:

    __slots__ = ('_list_campaigns', '_create_ad', '_update_ad', '_create_adgroup', '_update_adgroup', '_create_campaign', '_update_campaign', '_update_campaign_status', '_update_adgroup_status', '_update_ad_status', '_list_adgroups', '_list_ads', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        create_ad: Mutation[CreateAdInput, AdWriteResult],
        update_ad: Mutation[UpdateAdInput, AdWriteResult],
        create_adgroup: Mutation[CreateAdgroupInput, AdgroupWriteResult],
        update_adgroup: Mutation[UpdateAdgroupInput, AdgroupWriteResult],
        create_campaign: Mutation[CreateCampaignInput, CampaignWriteResult],
        update_campaign: Mutation[UpdateCampaignInput, CampaignWriteResult],
        update_campaign_status: Mutation[UpdateCampaignStatusInput, AdvertisingStatusResult],
        update_adgroup_status: Mutation[UpdateAdgroupStatusInput, AdvertisingStatusResult],
        update_ad_status: Mutation[UpdateAdStatusInput, AdvertisingStatusResult],
        list_adgroups: Query[ListAdgroupsInput, AdgroupsPage],
        list_ads: Query[ListAdsInput, AdsPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_campaigns is None or create_ad is None or update_ad is None or create_adgroup is None or update_adgroup is None or create_campaign is None or update_campaign is None or update_campaign_status is None or update_adgroup_status is None or update_ad_status is None or list_adgroups is None or list_ads is None:
            raise ValueError("TikTok for Business connection provider and operations are required")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if create_ad.definition().operation != CREATE_AD_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_ad.definition().operation != UPDATE_AD_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if create_adgroup.definition().operation != CREATE_ADGROUP_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_adgroup.definition().operation != UPDATE_ADGROUP_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if create_campaign.definition().operation != CREATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_campaign.definition().operation != UPDATE_CAMPAIGN_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_campaign_status.definition().operation != UPDATE_CAMPAIGN_STATUS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_adgroup_status.definition().operation != UPDATE_ADGROUP_STATUS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if update_ad_status.definition().operation != UPDATE_AD_STATUS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if list_adgroups.definition().operation != LIST_ADGROUPS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        if list_ads.definition().operation != LIST_ADS_DEFINITION.operation:
            raise ValueError("TikTok for Business connection operation identity differs")
        self.reference = reference
        self._list_campaigns = list_campaigns
        self._create_ad = create_ad
        self._update_ad = update_ad
        self._create_adgroup = create_adgroup
        self._update_adgroup = update_adgroup
        self._create_campaign = create_campaign
        self._update_campaign = update_campaign
        self._update_campaign_status = update_campaign_status
        self._update_adgroup_status = update_adgroup_status
        self._update_ad_status = update_ad_status
        self._list_adgroups = list_adgroups
        self._list_ads = list_ads
        self._client = client

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    def create_ad(self) -> Mutation[CreateAdInput, AdWriteResult]:
        return self._create_ad

    def update_ad(self) -> Mutation[UpdateAdInput, AdWriteResult]:
        return self._update_ad

    def create_adgroup(self) -> Mutation[CreateAdgroupInput, AdgroupWriteResult]:
        return self._create_adgroup

    def update_adgroup(self) -> Mutation[UpdateAdgroupInput, AdgroupWriteResult]:
        return self._update_adgroup

    def create_campaign(self) -> Mutation[CreateCampaignInput, CampaignWriteResult]:
        return self._create_campaign

    def update_campaign(self) -> Mutation[UpdateCampaignInput, CampaignWriteResult]:
        return self._update_campaign

    def update_campaign_status(self) -> Mutation[UpdateCampaignStatusInput, AdvertisingStatusResult]:
        return self._update_campaign_status

    def update_adgroup_status(self) -> Mutation[UpdateAdgroupStatusInput, AdvertisingStatusResult]:
        return self._update_adgroup_status

    def update_ad_status(self) -> Mutation[UpdateAdStatusInput, AdvertisingStatusResult]:
        return self._update_ad_status

    def list_adgroups(self) -> Query[ListAdgroupsInput, AdgroupsPage]:
        return self._list_adgroups

    def list_ads(self) -> Query[ListAdsInput, AdsPage]:
        return self._list_ads

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "tiktok.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("TikTok for Business connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.tiktok.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("TikTok for Business client is required")
    return Connection(reference, client.list_campaigns(), client.create_ad(), client.update_ad(), client.create_adgroup(), client.update_adgroup(), client.create_campaign(), client.update_campaign(), client.update_campaign_status(), client.update_adgroup_status(), client.update_ad_status(), client.list_adgroups(), client.list_ads(), client)

setattr(new_connection, '__module__', 'dex_connectors.tiktok.connection')


def new_connection_with_operations(
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    create_ad: Mutation[CreateAdInput, AdWriteResult],
    update_ad: Mutation[UpdateAdInput, AdWriteResult],
    create_adgroup: Mutation[CreateAdgroupInput, AdgroupWriteResult],
    update_adgroup: Mutation[UpdateAdgroupInput, AdgroupWriteResult],
    create_campaign: Mutation[CreateCampaignInput, CampaignWriteResult],
    update_campaign: Mutation[UpdateCampaignInput, CampaignWriteResult],
    update_campaign_status: Mutation[UpdateCampaignStatusInput, AdvertisingStatusResult],
    update_adgroup_status: Mutation[UpdateAdgroupStatusInput, AdvertisingStatusResult],
    update_ad_status: Mutation[UpdateAdStatusInput, AdvertisingStatusResult],
    list_adgroups: Query[ListAdgroupsInput, AdgroupsPage],
    list_ads: Query[ListAdsInput, AdsPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_campaigns, create_ad, update_ad, create_adgroup, update_adgroup, create_campaign, update_campaign, update_campaign_status, update_adgroup_status, update_ad_status, list_adgroups, list_ads)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.tiktok.connection')


class CredentialMaterialError(ValueError):
    "Stored TikTok for Business credential material fails the connector credential checks, so no retry can succeed."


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


class _ProjectCredentialSource:

    def __init__(self, project: LoadedProject, key: ConnectionKey) -> None:
        self.project = project
        self.key = key

    async def resolve(self, call: Call) -> Credentials:
        material = await self.project.resolve_credential(self.key, str(call.id))
        if not isinstance(material, dict):
            raise CredentialMaterialError("TikTok for Business stored credential does not match the connector credential fields")
        if set(material) - set(('access_token',)):
            raise CredentialMaterialError("TikTok for Business stored credential does not match the connector credential fields")
        access_token = material.get("access_token")
        if access_token is not None and not (isinstance(access_token, str)):
            raise CredentialMaterialError("TikTok for Business credential access_token has an invalid type")
        if not access_token:
            raise CredentialMaterialError("TikTok for Business credential access_token is required")
        return Credentials(SecretString(access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("TikTok for Business connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("TikTok for Business project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("TikTok for Business project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.tiktok.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("TikTok for Business configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("TikTok for Business configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("TikTok for Business configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("TikTok for Business configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
