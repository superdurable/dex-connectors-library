# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_AD_DEFINITION, GET_INSIGHTS_DEFINITION, LIST_ADS_DEFINITION, LIST_AD_SETS_DEFINITION, LIST_CAMPAIGNS_DEFINITION
from ..models import AdMetadata, GetAdInput, GetInsightsInput, InsightsPage, ListMarketingObjectsInput, MarketingObjectsPage

class Connection:

    __slots__ = ('_list_ads', '_list_ad_sets', '_list_campaigns', '_get_insights', '_get_ad', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        list_ads: Query[ListMarketingObjectsInput, MarketingObjectsPage],
        list_ad_sets: Query[ListMarketingObjectsInput, MarketingObjectsPage],
        list_campaigns: Query[ListMarketingObjectsInput, MarketingObjectsPage],
        get_insights: Query[GetInsightsInput, InsightsPage],
        get_ad: Query[GetAdInput, AdMetadata],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or list_ads is None or list_ad_sets is None or list_campaigns is None or get_insights is None or get_ad is None:
            raise ValueError("Meta Ads Insights connection provider and operations are required")
        if list_ads.definition().operation != LIST_ADS_DEFINITION.operation:
            raise ValueError("Meta Ads Insights connection operation identity differs")
        if list_ad_sets.definition().operation != LIST_AD_SETS_DEFINITION.operation:
            raise ValueError("Meta Ads Insights connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Meta Ads Insights connection operation identity differs")
        if get_insights.definition().operation != GET_INSIGHTS_DEFINITION.operation:
            raise ValueError("Meta Ads Insights connection operation identity differs")
        if get_ad.definition().operation != GET_AD_DEFINITION.operation:
            raise ValueError("Meta Ads Insights connection operation identity differs")
        self.reference = reference
        self._list_ads = list_ads
        self._list_ad_sets = list_ad_sets
        self._list_campaigns = list_campaigns
        self._get_insights = get_insights
        self._get_ad = get_ad
        self._client = client

    def list_ads(self) -> Query[ListMarketingObjectsInput, MarketingObjectsPage]:
        return self._list_ads

    def list_ad_sets(self) -> Query[ListMarketingObjectsInput, MarketingObjectsPage]:
        return self._list_ad_sets

    def list_campaigns(self) -> Query[ListMarketingObjectsInput, MarketingObjectsPage]:
        return self._list_campaigns

    def get_insights(self) -> Query[GetInsightsInput, InsightsPage]:
        return self._get_insights

    def get_ad(self) -> Query[GetAdInput, AdMetadata]:
        return self._get_ad

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "meta_ads_insights.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Meta Ads Insights connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.meta_ads_insights.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Meta Ads Insights client is required")
    return Connection(reference, client.list_ads(), client.list_ad_sets(), client.list_campaigns(), client.get_insights(), client.get_ad(), client)

setattr(new_connection, '__module__', 'dex_connectors.meta_ads_insights.connection')


def new_connection_with_operations(
    list_ads: Query[ListMarketingObjectsInput, MarketingObjectsPage],
    list_ad_sets: Query[ListMarketingObjectsInput, MarketingObjectsPage],
    list_campaigns: Query[ListMarketingObjectsInput, MarketingObjectsPage],
    get_insights: Query[GetInsightsInput, InsightsPage],
    get_ad: Query[GetAdInput, AdMetadata],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, list_ads, list_ad_sets, list_campaigns, get_insights, get_ad)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.meta_ads_insights.connection')


class CredentialMaterialError(ValueError):
    "Stored Meta Ads Insights credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Meta Ads Insights stored credential does not match the connector credential fields")
        if set(material) - set(('user_access_token',)):
            raise CredentialMaterialError("Meta Ads Insights stored credential does not match the connector credential fields")
        user_access_token = material.get("user_access_token")
        if user_access_token is not None and not (isinstance(user_access_token, str)):
            raise CredentialMaterialError("Meta Ads Insights credential user_access_token has an invalid type")
        if not user_access_token:
            raise CredentialMaterialError("Meta Ads Insights credential user_access_token is required")
        return Credentials(SecretString(user_access_token))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Meta Ads Insights connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Meta Ads Insights project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Meta Ads Insights project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.meta_ads_insights.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Meta Ads Insights configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Meta Ads Insights configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Meta Ads Insights configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Meta Ads Insights configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
