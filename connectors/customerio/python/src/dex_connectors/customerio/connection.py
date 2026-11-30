# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Customerio connection and project credential binding."""

import httpx
from dex_connectors.sdk import ConnectionRef, Query
from dex_connectors.sdk.projectconfig import LoadedProject

from ._generated import definitions
from ._generated.connection import Connection as _Connection
from ._generated.connection import new_project_connection as _load
from .client import Client
from .models import (
    CampaignMetrics,
    CampaignsPage,
    CampaignSummary,
    CustomerLookupPage,
    GetCampaignInput,
    GetCampaignMetricsInput,
    GetCustomersByEmailInput,
    ListCampaignsInput,
)


class Connection(_Connection):
    """Bind the email lookup and any campaign queries provided by this application."""

    __slots__ = ()

    def __init__(
        self,
        reference: ConnectionRef,
        get_customers_by_email: Query[GetCustomersByEmailInput, CustomerLookupPage],
        client: Client | None = None,
        *,
        get_campaign: Query[GetCampaignInput, CampaignSummary] | None = None,
        list_campaigns: Query[ListCampaignsInput, CampaignsPage] | None = None,
        get_campaign_metrics: Query[GetCampaignMetricsInput, CampaignMetrics] | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != definitions.CONNECTOR_ID or get_customers_by_email is None:
            raise ValueError("Customer.io connection and email query required")
        if (
            get_customers_by_email.definition().operation
            != definitions.GET_CUSTOMERS_BY_EMAIL_DEFINITION.operation
        ):
            raise ValueError("Customer.io email query operation differs")
        self.reference = reference
        self._client = client
        self._get_customers_by_email = get_customers_by_email
        if get_campaign is not None:
            if get_campaign.definition().operation != definitions.GET_CAMPAIGN_DEFINITION.operation:
                raise ValueError("Customer.io connection requires getCampaign")
            self._get_campaign = get_campaign
        if list_campaigns is not None:
            if list_campaigns.definition().operation != definitions.LIST_CAMPAIGNS_DEFINITION.operation:
                raise ValueError("Customer.io connection requires listCampaigns")
            self._list_campaigns = list_campaigns
        if get_campaign_metrics is not None:
            if (
                get_campaign_metrics.definition().operation
                != definitions.GET_CAMPAIGN_METRICS_DEFINITION.operation
            ):
                raise ValueError("Customer.io connection requires getCampaignMetrics")
            self._get_campaign_metrics = get_campaign_metrics

    def get_campaign(self) -> Query[GetCampaignInput, CampaignSummary]:
        """Return the bound GetCampaign query or raise ValueError when it was omitted."""
        if not hasattr(self, "_get_campaign"):
            raise ValueError("Customer.io GetCampaign query is unbound")
        return self._get_campaign

    def list_campaigns(self) -> Query[ListCampaignsInput, CampaignsPage]:
        """Return the bound ListCampaigns query or raise ValueError when it was omitted."""
        if not hasattr(self, "_list_campaigns"):
            raise ValueError("Customer.io ListCampaigns query is unbound")
        return self._list_campaigns

    def get_campaign_metrics(self) -> Query[GetCampaignMetricsInput, CampaignMetrics]:
        """Return the bound GetCampaignMetrics query or raise ValueError when it was omitted."""
        if not hasattr(self, "_get_campaign_metrics"):
            raise ValueError("Customer.io GetCampaignMetrics query is unbound")
        return self._get_campaign_metrics


def new_connection_with_operations(
    get_customers_by_email: Query[GetCustomersByEmailInput, CustomerLookupPage],
    reference: ConnectionRef,
    *,
    get_campaign: Query[GetCampaignInput, CampaignSummary] | None = None,
    list_campaigns: Query[ListCampaignsInput, CampaignsPage] | None = None,
    get_campaign_metrics: Query[GetCampaignMetricsInput, CampaignMetrics] | None = None,
) -> Connection:
    """Bind scripted queries, preserving the positional email lookup and reference."""
    return Connection(
        reference,
        get_customers_by_email,
        get_campaign=get_campaign,
        list_campaigns=list_campaigns,
        get_campaign_metrics=get_campaign_metrics,
    )


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    """Bind all four read operations and close the client with the connection."""
    if client is None:
        raise ValueError("Customer.io client is required")
    return Connection(
        reference,
        client.get_customers_by_email(),
        client,
        get_campaign=client.get_campaign(),
        list_campaigns=client.list_campaigns(),
        get_campaign_metrics=client.get_campaign_metrics(),
    )


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    """Bind a project snapshot and resolve its credentials on each read."""
    bound = _load(project, connection_name, http_client)
    return Connection(
        bound.reference,
        bound.get_customers_by_email(),
        bound._client,
        get_campaign=bound.get_campaign(),
        list_campaigns=bound.list_campaigns(),
        get_campaign_metrics=bound.get_campaign_metrics(),
    )
