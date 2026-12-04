# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AdAccount, AdAccountsPage, Campaign, CampaignGroup, CampaignGroupsPage, CampaignsPage, Creative, CreativesPage, GetAdAccountInput, GetCampaignGroupInput, GetCampaignInput, GetCreativeInput, ListAdAccountsInput, ListCampaignGroupsInput, ListCampaignsInput, ListCreativesInput
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_AD_ACCOUNT_DEFINITION, GET_CAMPAIGN_DEFINITION, GET_CAMPAIGN_GROUP_DEFINITION, GET_CREATIVE_DEFINITION, INVALID_RESPONSE, LISTED, LIST_AD_ACCOUNTS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_CAMPAIGN_GROUPS_DEFINITION, LIST_CREATIVES_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_ad_accounts_listed(value: AdAccountsPage, failure: Failure | None = None) -> Case[AdAccountsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ad_accounts_listed, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_ad_accounts_provider_rejected(value: AdAccountsPage, failure: Failure | None = None) -> Case[AdAccountsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ad_accounts_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_ad_accounts_invalid_response(value: AdAccountsPage, failure: Failure | None = None) -> Case[AdAccountsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ad_accounts_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_ad_accounts_defect(value: AdAccountsPage, failure: Failure | None = None) -> Case[AdAccountsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ad_accounts_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_ad_accounts_retry(failure: Failure, after_seconds: float = 0) -> Case[AdAccountsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ad_accounts_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_ad_accounts_listed_default() -> Case[AdAccountsPage]:
    return Case.branch_result(LISTED, AdAccountsPage(accounts=(AdAccount(id='507404993', name='Example Account'),), next_page_token=''))

setattr(list_ad_accounts_listed_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_listed(value: CampaignGroupsPage, failure: Failure | None = None) -> Case[CampaignGroupsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaign_groups_listed, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_provider_rejected(value: CampaignGroupsPage, failure: Failure | None = None) -> Case[CampaignGroupsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaign_groups_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_invalid_response(value: CampaignGroupsPage, failure: Failure | None = None) -> Case[CampaignGroupsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaign_groups_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_defect(value: CampaignGroupsPage, failure: Failure | None = None) -> Case[CampaignGroupsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaign_groups_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignGroupsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaign_groups_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaign_groups_listed_default() -> Case[CampaignGroupsPage]:
    return Case.branch_result(LISTED, CampaignGroupsPage(groups=(CampaignGroup(id='603407684', name='Example Group', status='ACTIVE'),), next_page_token=''))

setattr(list_campaign_groups_listed_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_campaigns_listed_default() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(Campaign(id='360035215', name='Example Campaign', status='ACTIVE'),), next_page_token=''))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_listed(value: CreativesPage, failure: Failure | None = None) -> Case[CreativesPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_creatives_listed, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_provider_rejected(value: CreativesPage, failure: Failure | None = None) -> Case[CreativesPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_creatives_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_invalid_response(value: CreativesPage, failure: Failure | None = None) -> Case[CreativesPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_creatives_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_defect(value: CreativesPage, failure: Failure | None = None) -> Case[CreativesPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_creatives_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_retry(failure: Failure, after_seconds: float = 0) -> Case[CreativesPage]:
    return Case.retry(failure, after_seconds)

setattr(list_creatives_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def list_creatives_listed_default() -> Case[CreativesPage]:
    return Case.branch_result(LISTED, CreativesPage(creatives=(Creative(id='urn:li:sponsoredCreative:119962155', campaign='urn:li:sponsoredCampaign:360035215', intended_status='DRAFT'),), next_page_token=''))

setattr(list_creatives_listed_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_found(value: AdAccount, failure: Failure | None = None) -> Case[AdAccount]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ad_account_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_not_found(value: AdAccount, failure: Failure | None = None) -> Case[AdAccount]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ad_account_not_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_provider_rejected(value: AdAccount, failure: Failure | None = None) -> Case[AdAccount]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ad_account_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_invalid_response(value: AdAccount, failure: Failure | None = None) -> Case[AdAccount]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ad_account_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_defect(value: AdAccount, failure: Failure | None = None) -> Case[AdAccount]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ad_account_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_retry(failure: Failure, after_seconds: float = 0) -> Case[AdAccount]:
    return Case.retry(failure, after_seconds)

setattr(get_ad_account_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_ad_account_found_default() -> Case[AdAccount]:
    return Case.branch_result(FOUND, AdAccount(id='507404993', name='Example Account'))

setattr(get_ad_account_found_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_found(value: CampaignGroup, failure: Failure | None = None) -> Case[CampaignGroup]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_group_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_not_found(value: CampaignGroup, failure: Failure | None = None) -> Case[CampaignGroup]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_group_not_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_provider_rejected(value: CampaignGroup, failure: Failure | None = None) -> Case[CampaignGroup]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_group_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_invalid_response(value: CampaignGroup, failure: Failure | None = None) -> Case[CampaignGroup]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_group_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_defect(value: CampaignGroup, failure: Failure | None = None) -> Case[CampaignGroup]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_group_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignGroup]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_group_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_group_found_default() -> Case[CampaignGroup]:
    return Case.branch_result(FOUND, CampaignGroup(id='603407684', name='Example Group', status='ACTIVE'))

setattr(get_campaign_group_found_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_found(value: Campaign, failure: Failure | None = None) -> Case[Campaign]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_not_found(value: Campaign, failure: Failure | None = None) -> Case[Campaign]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_not_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_provider_rejected(value: Campaign, failure: Failure | None = None) -> Case[Campaign]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_invalid_response(value: Campaign, failure: Failure | None = None) -> Case[Campaign]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_defect(value: Campaign, failure: Failure | None = None) -> Case[Campaign]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[Campaign]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_campaign_found_default() -> Case[Campaign]:
    return Case.branch_result(FOUND, Campaign(id='360035215', name='Example Campaign', status='ACTIVE'))

setattr(get_campaign_found_default, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_found(value: Creative, failure: Failure | None = None) -> Case[Creative]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_creative_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_not_found(value: Creative, failure: Failure | None = None) -> Case[Creative]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_creative_not_found, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_provider_rejected(value: Creative, failure: Failure | None = None) -> Case[Creative]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_creative_provider_rejected, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_invalid_response(value: Creative, failure: Failure | None = None) -> Case[Creative]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_creative_invalid_response, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_defect(value: Creative, failure: Failure | None = None) -> Case[Creative]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_creative_defect, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_retry(failure: Failure, after_seconds: float = 0) -> Case[Creative]:
    return Case.retry(failure, after_seconds)

setattr(get_creative_retry, '__module__', "dex_connectors.linkedin_ads.adsmock")

def get_creative_found_default() -> Case[Creative]:
    return Case.branch_result(FOUND, Creative(id='urn:li:sponsoredCreative:119962155', campaign='urn:li:sponsoredCampaign:360035215', intended_status='DRAFT'))

setattr(get_creative_found_default, '__module__', "dex_connectors.linkedin_ads.adsmock")


class Mock:

    def __init__(self, connection_name: str = "linkedin-ads") -> None:
        self.list_ad_accounts_script: Query[ListAdAccountsInput, AdAccountsPage] = Query(LIST_AD_ACCOUNTS_DEFINITION)
        self.list_ad_accounts_script.default(list_ad_accounts_listed_default())
        self.list_campaign_groups_script: Query[ListCampaignGroupsInput, CampaignGroupsPage] = Query(LIST_CAMPAIGN_GROUPS_DEFINITION)
        self.list_campaign_groups_script.default(list_campaign_groups_listed_default())
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.list_creatives_script: Query[ListCreativesInput, CreativesPage] = Query(LIST_CREATIVES_DEFINITION)
        self.list_creatives_script.default(list_creatives_listed_default())
        self.get_ad_account_script: Query[GetAdAccountInput, AdAccount] = Query(GET_AD_ACCOUNT_DEFINITION)
        self.get_ad_account_script.default(get_ad_account_found_default())
        self.get_campaign_group_script: Query[GetCampaignGroupInput, CampaignGroup] = Query(GET_CAMPAIGN_GROUP_DEFINITION)
        self.get_campaign_group_script.default(get_campaign_group_found_default())
        self.get_campaign_script: Query[GetCampaignInput, Campaign] = Query(GET_CAMPAIGN_DEFINITION)
        self.get_campaign_script.default(get_campaign_found_default())
        self.get_creative_script: Query[GetCreativeInput, Creative] = Query(GET_CREATIVE_DEFINITION)
        self.get_creative_script.default(get_creative_found_default())
        self._connection = new_connection_with_operations(
            list_ad_accounts=self.list_ad_accounts_script,
            list_campaign_groups=self.list_campaign_groups_script,
            list_campaigns=self.list_campaigns_script,
            list_creatives=self.list_creatives_script,
            get_ad_account=self.get_ad_account_script,
            get_campaign_group=self.get_campaign_group_script,
            get_campaign=self.get_campaign_script,
            get_creative=self.get_creative_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.linkedin_ads.adsmock")

__all__ = [
    "Mock",
    "list_ad_accounts_listed",
    "list_ad_accounts_provider_rejected",
    "list_ad_accounts_invalid_response",
    "list_ad_accounts_defect",
    "list_ad_accounts_retry",
    "list_ad_accounts_listed_default",
    "list_campaign_groups_listed",
    "list_campaign_groups_provider_rejected",
    "list_campaign_groups_invalid_response",
    "list_campaign_groups_defect",
    "list_campaign_groups_retry",
    "list_campaign_groups_listed_default",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "list_creatives_listed",
    "list_creatives_provider_rejected",
    "list_creatives_invalid_response",
    "list_creatives_defect",
    "list_creatives_retry",
    "list_creatives_listed_default",
    "get_ad_account_found",
    "get_ad_account_not_found",
    "get_ad_account_provider_rejected",
    "get_ad_account_invalid_response",
    "get_ad_account_defect",
    "get_ad_account_retry",
    "get_ad_account_found_default",
    "get_campaign_group_found",
    "get_campaign_group_not_found",
    "get_campaign_group_provider_rejected",
    "get_campaign_group_invalid_response",
    "get_campaign_group_defect",
    "get_campaign_group_retry",
    "get_campaign_group_found_default",
    "get_campaign_found",
    "get_campaign_not_found",
    "get_campaign_provider_rejected",
    "get_campaign_invalid_response",
    "get_campaign_defect",
    "get_campaign_retry",
    "get_campaign_found_default",
    "get_creative_found",
    "get_creative_not_found",
    "get_creative_provider_rejected",
    "get_creative_invalid_response",
    "get_creative_defect",
    "get_creative_retry",
    "get_creative_found_default",
]
