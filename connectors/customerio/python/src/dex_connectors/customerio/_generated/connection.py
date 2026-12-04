# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_CAMPAIGN_DEFINITION, GET_CAMPAIGN_METRICS_DEFINITION, GET_CUSTOMERS_BY_EMAIL_DEFINITION, LIST_CAMPAIGNS_DEFINITION
from ..models import CampaignMetrics, CampaignSummary, CampaignsPage, CustomerLookupPage, GetCampaignInput, GetCampaignMetricsInput, GetCustomersByEmailInput, ListCampaignsInput

class Connection:

    __slots__ = ('_get_customers_by_email', '_get_campaign', '_list_campaigns', '_get_campaign_metrics', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_customers_by_email: Query[GetCustomersByEmailInput, CustomerLookupPage],
        get_campaign: Query[GetCampaignInput, CampaignSummary],
        list_campaigns: Query[ListCampaignsInput, CampaignsPage],
        get_campaign_metrics: Query[GetCampaignMetricsInput, CampaignMetrics],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_customers_by_email is None or get_campaign is None or list_campaigns is None or get_campaign_metrics is None:
            raise ValueError("Customer.io connection provider and operations are required")
        if get_customers_by_email.definition().operation != GET_CUSTOMERS_BY_EMAIL_DEFINITION.operation:
            raise ValueError("Customer.io connection operation identity differs")
        if get_campaign.definition().operation != GET_CAMPAIGN_DEFINITION.operation:
            raise ValueError("Customer.io connection operation identity differs")
        if list_campaigns.definition().operation != LIST_CAMPAIGNS_DEFINITION.operation:
            raise ValueError("Customer.io connection operation identity differs")
        if get_campaign_metrics.definition().operation != GET_CAMPAIGN_METRICS_DEFINITION.operation:
            raise ValueError("Customer.io connection operation identity differs")
        self.reference = reference
        self._get_customers_by_email = get_customers_by_email
        self._get_campaign = get_campaign
        self._list_campaigns = list_campaigns
        self._get_campaign_metrics = get_campaign_metrics
        self._client = client

    def get_customers_by_email(self) -> Query[GetCustomersByEmailInput, CustomerLookupPage]:
        return self._get_customers_by_email

    def get_campaign(self) -> Query[GetCampaignInput, CampaignSummary]:
        return self._get_campaign

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        return self._list_campaigns

    def get_campaign_metrics(self) -> Query[GetCampaignMetricsInput, CampaignMetrics]:
        return self._get_campaign_metrics

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "customerio.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Customer.io connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.customerio.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Customer.io client is required")
    return Connection(reference, client.get_customers_by_email(), client.get_campaign(), client.list_campaigns(), client.get_campaign_metrics(), client)

setattr(new_connection, '__module__', 'dex_connectors.customerio.connection')


def new_connection_with_operations(
    get_customers_by_email: Query[GetCustomersByEmailInput, CustomerLookupPage],
    get_campaign: Query[GetCampaignInput, CampaignSummary],
    list_campaigns: Query[ListCampaignsInput, CampaignsPage],
    get_campaign_metrics: Query[GetCampaignMetricsInput, CampaignMetrics],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_customers_by_email, get_campaign, list_campaigns, get_campaign_metrics)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.customerio.connection')


class CredentialMaterialError(ValueError):
    "Stored Customer.io credential material fails the connector credential checks, so no retry can succeed."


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
            raise CredentialMaterialError("Customer.io stored credential does not match the connector credential fields")
        if set(material) - set(('privateKey',)):
            raise CredentialMaterialError("Customer.io stored credential does not match the connector credential fields")
        private_key = material.get("privateKey")
        if private_key is not None and not (isinstance(private_key, str)):
            raise CredentialMaterialError("Customer.io credential privateKey has an invalid type")
        if not private_key:
            raise CredentialMaterialError("Customer.io credential privateKey is required")
        return Credentials(SecretString(private_key))


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Customer.io connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Customer.io project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Customer.io project connection provider differs")
    config = _decode_config(matching[0].configuration)
    client = Client(config, _ProjectCredentialSource(project, key), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.customerio.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "timeout", "maxResponseBytes"}:
        raise ValueError("Customer.io configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Customer.io configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Customer.io configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Customer.io configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
