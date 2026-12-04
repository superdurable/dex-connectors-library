# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""MicrosoftAdvertising operations for Dex Python Flows."""

from .client import Client, Config, Credentials
from .connection import Connection, new_connection, new_connection_with_operations, new_project_connection
from .models import AdGroupMutationResult as AdGroupMutationResult
from .models import AdGroupsPage as AdGroupsPage
from .models import AdGroupSummary as AdGroupSummary
from .models import AdMutationResult as AdMutationResult
from .models import AdsPage as AdsPage
from .models import AdSummary as AdSummary
from .models import CampaignMutationResult as CampaignMutationResult
from .models import CampaignsPage, CampaignSummary, ListCampaignsInput
from .models import CreateAdGroupInput as CreateAdGroupInput
from .models import CreateCampaignInput as CreateCampaignInput
from .models import CreateKeywordInput as CreateKeywordInput
from .models import CreateResponsiveSearchAdInput as CreateResponsiveSearchAdInput
from .models import DeleteAdGroupInput as DeleteAdGroupInput
from .models import DeleteAdInput as DeleteAdInput
from .models import DeleteCampaignInput as DeleteCampaignInput
from .models import DeleteKeywordInput as DeleteKeywordInput
from .models import GetAdGroupInput as GetAdGroupInput
from .models import GetAdInput as GetAdInput
from .models import GetCampaignInput as GetCampaignInput
from .models import GetKeywordInput as GetKeywordInput
from .models import KeywordMutationResult as KeywordMutationResult
from .models import KeywordsPage as KeywordsPage
from .models import KeywordSummary as KeywordSummary
from .models import ListAdGroupsInput as ListAdGroupsInput
from .models import ListAdsInput as ListAdsInput
from .models import ListKeywordsInput as ListKeywordsInput
from .models import UpdateAdGroupInput as UpdateAdGroupInput
from .models import UpdateAdInput as UpdateAdInput
from .models import UpdateCampaignInput as UpdateCampaignInput
from .models import UpdateKeywordInput as UpdateKeywordInput
from .operations import ListCampaignsOperation
from .steps import new_create_ad_group_step as new_create_ad_group_step
from .steps import new_create_campaign_step as new_create_campaign_step
from .steps import new_create_keyword_step as new_create_keyword_step
from .steps import new_create_responsive_search_ad_step as new_create_responsive_search_ad_step
from .steps import new_delete_ad_group_step as new_delete_ad_group_step
from .steps import new_delete_ad_step as new_delete_ad_step
from .steps import new_delete_campaign_step as new_delete_campaign_step
from .steps import new_delete_keyword_step as new_delete_keyword_step
from .steps import new_get_ad_group_step as new_get_ad_group_step
from .steps import new_get_ad_step as new_get_ad_step
from .steps import new_get_campaign_step as new_get_campaign_step
from .steps import new_get_keyword_step as new_get_keyword_step
from .steps import new_list_ad_groups_step as new_list_ad_groups_step
from .steps import new_list_ads_step as new_list_ads_step
from .steps import new_list_campaigns_step
from .steps import new_list_keywords_step as new_list_keywords_step
from .steps import new_update_ad_group_step as new_update_ad_group_step
from .steps import new_update_ad_step as new_update_ad_step
from .steps import new_update_campaign_step as new_update_campaign_step
from .steps import new_update_keyword_step as new_update_keyword_step

__all__ = [
    "Client",
    "Config",
    "Connection",
    "Credentials",
    "CampaignSummary",
    "ListCampaignsInput",
    "ListCampaignsOperation",
    "CampaignsPage",
    "new_connection",
    "new_connection_with_operations",
    "new_list_campaigns_step",
    "new_project_connection",
    "AdGroupMutationResult",
    "AdGroupSummary",
    "AdGroupsPage",
    "AdMutationResult",
    "AdSummary",
    "AdsPage",
    "CampaignMutationResult",
    "CreateAdGroupInput",
    "CreateCampaignInput",
    "CreateKeywordInput",
    "CreateResponsiveSearchAdInput",
    "DeleteAdGroupInput",
    "DeleteAdInput",
    "DeleteCampaignInput",
    "DeleteKeywordInput",
    "GetAdGroupInput",
    "GetAdInput",
    "GetCampaignInput",
    "GetKeywordInput",
    "KeywordMutationResult",
    "KeywordSummary",
    "KeywordsPage",
    "ListAdGroupsInput",
    "ListAdsInput",
    "ListKeywordsInput",
    "UpdateAdGroupInput",
    "UpdateAdInput",
    "UpdateCampaignInput",
    "UpdateKeywordInput",
    "new_list_ads_step",
    "new_get_ad_step",
    "new_create_responsive_search_ad_step",
    "new_update_ad_step",
    "new_delete_ad_step",
    "new_list_keywords_step",
    "new_get_keyword_step",
    "new_create_keyword_step",
    "new_update_keyword_step",
    "new_delete_keyword_step",
    "new_list_ad_groups_step",
    "new_get_ad_group_step",
    "new_create_ad_group_step",
    "new_update_ad_group_step",
    "new_delete_ad_group_step",
    "new_get_campaign_step",
    "new_create_campaign_step",
    "new_update_campaign_step",
    "new_delete_campaign_step",
]
