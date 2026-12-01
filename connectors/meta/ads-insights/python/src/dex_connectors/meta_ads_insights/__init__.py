# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Meta Ads Insights ad Queries for Dex Flows."""

from .client import (
    Client,
    Config,
    Credentials,
    GetAdOperation,
    GetInsightsOperation,
    ListAdSetsOperation,
    ListAdsOperation,
    ListCampaignsOperation,
)
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import (
    AdMetadata,
    GetAdInput,
    GetInsightsInput,
    InsightMetrics,
    InsightsPage,
    ListMarketingObjectsInput,
    MarketingObjectsPage,
)
from .steps import (
    new_get_ad_step,
    new_get_insights_step,
    new_list_ad_sets_step,
    new_list_ads_step,
    new_list_campaigns_step,
)

__all__ = [
    "AdMetadata",
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "GetAdInput",
    "GetAdOperation",
    "GetInsightsInput",
    "GetInsightsOperation",
    "InsightMetrics",
    "InsightsPage",
    "ListAdSetsOperation",
    "ListAdsOperation",
    "ListCampaignsOperation",
    "ListMarketingObjectsInput",
    "MarketingObjectsPage",
    "new_connection",
    "new_connection_with_operations",
    "new_get_ad_step",
    "new_get_insights_step",
    "new_list_ad_sets_step",
    "new_list_ads_step",
    "new_list_campaigns_step",
    "new_project_connection",
]
