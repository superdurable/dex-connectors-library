# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Ads operations for Dex Python Flows."""

from .campaigns import (
    CreateCampaignOperation,
    GetCampaignOperation,
    ListCampaignsOperation,
    RemoveCampaignOperation,
    UpdateCampaignStatusOperation,
)
from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    AccessibleCustomers,
    Campaign,
    CampaignMetrics,
    CampaignMutationResult,
    CampaignPage,
    CampaignRow,
    CreateCampaignInput,
    GetCampaignInput,
    ListAccessibleCustomersInput,
    ListCampaignsInput,
    UpdateCampaignStatusInput,
)
from .operations import ListAccessibleCustomersOperation
from .steps import (
    new_create_campaign_step,
    new_get_campaign_step,
    new_list_accessible_customers_step,
    new_list_campaigns_step,
    new_remove_campaign_step,
    new_update_campaign_status_step,
)

__all__ = [
    "Campaign",
    "CampaignMetrics",
    "CampaignMutationResult",
    "CampaignPage",
    "CampaignRow",
    "CreateCampaignInput",
    "GetCampaignInput",
    "ListCampaignsInput",
    "UpdateCampaignStatusInput",
    "new_create_campaign_step",
    "new_get_campaign_step",
    "new_list_campaigns_step",
    "new_remove_campaign_step",
    "new_update_campaign_status_step",
    "ListCampaignsOperation",
    "GetCampaignOperation",
    "CreateCampaignOperation",
    "UpdateCampaignStatusOperation",
    "RemoveCampaignOperation",
    "AccessibleCustomers",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "ListAccessibleCustomersInput",
    "ListAccessibleCustomersOperation",
    "new_connection",
    "new_connection_with_operations",
    "new_list_accessible_customers_step",
    "new_project_connection",
]
