# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Customerio customer Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetCampaignMetricsOperation,
    GetCampaignOperation,
    GetCustomersByEmailOperation,
    ListCampaignsOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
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
from .steps import (
    new_get_campaign_metrics_step,
    new_get_campaign_step,
    new_get_customers_by_email_step,
    new_list_campaigns_step,
)

__all__ = [
    "GetCampaignOperation",
    "ListCampaignsOperation",
    "GetCampaignMetricsOperation",
    "CampaignSummary",
    "CampaignsPage",
    "CampaignMetrics",
    "GetCampaignInput",
    "ListCampaignsInput",
    "GetCampaignMetricsInput",
    "new_get_campaign_step",
    "new_list_campaigns_step",
    "new_get_campaign_metrics_step",
    "CustomerLookupPage",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetCustomersByEmailInput",
    "GetCustomersByEmailOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_get_customers_by_email_step",
    "new_project_connection",
]
