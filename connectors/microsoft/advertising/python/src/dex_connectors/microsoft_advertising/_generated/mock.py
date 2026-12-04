# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AdGroupMutationResult, AdGroupSummary, AdGroupsPage, AdMutationResult, AdSummary, AdsPage, CampaignMutationResult, CampaignSummary, CampaignsPage, CreateAdGroupInput, CreateCampaignInput, CreateKeywordInput, CreateResponsiveSearchAdInput, DeleteAdGroupInput, DeleteAdInput, DeleteCampaignInput, DeleteKeywordInput, GetAdGroupInput, GetAdInput, GetCampaignInput, GetKeywordInput, KeywordMutationResult, KeywordSummary, KeywordsPage, ListAdGroupsInput, ListAdsInput, ListCampaignsInput, ListKeywordsInput, UpdateAdGroupInput, UpdateAdInput, UpdateCampaignInput, UpdateKeywordInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_AD_GROUP_DEFINITION, CREATE_CAMPAIGN_DEFINITION, CREATE_KEYWORD_DEFINITION, CREATE_RESPONSIVE_SEARCH_AD_DEFINITION, DEFECT, DELETED, DELETE_AD_DEFINITION, DELETE_AD_GROUP_DEFINITION, DELETE_CAMPAIGN_DEFINITION, DELETE_KEYWORD_DEFINITION, FOUND, GET_AD_DEFINITION, GET_AD_GROUP_DEFINITION, GET_CAMPAIGN_DEFINITION, GET_KEYWORD_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ADS_DEFINITION, LIST_AD_GROUPS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, LIST_KEYWORDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_AD_DEFINITION, UPDATE_AD_GROUP_DEFINITION, UPDATE_CAMPAIGN_DEFINITION, UPDATE_KEYWORD_DEFINITION

def list_ads_listed(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ads_listed, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ads_provider_rejected(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ads_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ads_invalid_response(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ads_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ads_defect(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ads_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ads_retry(failure: Failure, after_seconds: float = 0) -> Case[AdsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ads_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ads_listed_default() -> Case[AdsPage]:
    return Case.branch_result(LISTED, AdsPage(ads=(AdSummary(id='55', status='Paused', final_url='https://example.com'),)))

setattr(list_ads_listed_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_found(value: AdSummary, failure: Failure | None = None) -> Case[AdSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ad_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_not_found(value: AdSummary, failure: Failure | None = None) -> Case[AdSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ad_not_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_provider_rejected(value: AdSummary, failure: Failure | None = None) -> Case[AdSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ad_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_invalid_response(value: AdSummary, failure: Failure | None = None) -> Case[AdSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ad_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_defect(value: AdSummary, failure: Failure | None = None) -> Case[AdSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ad_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_ad_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_found_default() -> Case[AdSummary]:
    return Case.branch_result(FOUND, AdSummary(id='55', status='Paused', final_url='https://example.com'))

setattr(get_ad_found_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_created(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_responsive_search_ad_created, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_provider_rejected(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_responsive_search_ad_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_uncertain(value: AdMutationResult, failure: Failure) -> Case[AdMutationResult]:
    return Case.uncertain(value, failure)

setattr(create_responsive_search_ad_uncertain, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_defect(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_responsive_search_ad_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(create_responsive_search_ad_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_responsive_search_ad_created_default() -> Case[AdMutationResult]:
    return Case.branch_result(CREATED, AdMutationResult(ad_id='55'))

setattr(create_responsive_search_ad_created_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_updated(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ad_updated, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_provider_rejected(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ad_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_invalid_response(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ad_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_defect(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ad_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(update_ad_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_updated_default() -> Case[AdMutationResult]:
    return Case.branch_result(UPDATED, AdMutationResult(ad_id='55'))

setattr(update_ad_updated_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_deleted(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_ad_deleted, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_provider_rejected(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_ad_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_invalid_response(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_ad_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_defect(value: AdMutationResult, failure: Failure | None = None) -> Case[AdMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_ad_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_ad_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_deleted_default() -> Case[AdMutationResult]:
    return Case.branch_result(DELETED, AdMutationResult(ad_id='55'))

setattr(delete_ad_deleted_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_listed(value: KeywordsPage, failure: Failure | None = None) -> Case[KeywordsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_keywords_listed, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_provider_rejected(value: KeywordsPage, failure: Failure | None = None) -> Case[KeywordsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_keywords_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_invalid_response(value: KeywordsPage, failure: Failure | None = None) -> Case[KeywordsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_keywords_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_defect(value: KeywordsPage, failure: Failure | None = None) -> Case[KeywordsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_keywords_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_retry(failure: Failure, after_seconds: float = 0) -> Case[KeywordsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_keywords_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_keywords_listed_default() -> Case[KeywordsPage]:
    return Case.branch_result(LISTED, KeywordsPage(keywords=(KeywordSummary(id='44', text='example shoes', match_type='Exact', status='Paused'),)))

setattr(list_keywords_listed_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_found(value: KeywordSummary, failure: Failure | None = None) -> Case[KeywordSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_keyword_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_not_found(value: KeywordSummary, failure: Failure | None = None) -> Case[KeywordSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_keyword_not_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_provider_rejected(value: KeywordSummary, failure: Failure | None = None) -> Case[KeywordSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_keyword_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_invalid_response(value: KeywordSummary, failure: Failure | None = None) -> Case[KeywordSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_keyword_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_defect(value: KeywordSummary, failure: Failure | None = None) -> Case[KeywordSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_keyword_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_retry(failure: Failure, after_seconds: float = 0) -> Case[KeywordSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_keyword_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_keyword_found_default() -> Case[KeywordSummary]:
    return Case.branch_result(FOUND, KeywordSummary(id='44', text='example shoes', match_type='Exact', status='Paused'))

setattr(get_keyword_found_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_created(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_keyword_created, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_provider_rejected(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_keyword_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_uncertain(value: KeywordMutationResult, failure: Failure) -> Case[KeywordMutationResult]:
    return Case.uncertain(value, failure)

setattr(create_keyword_uncertain, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_defect(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_keyword_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_retry(failure: Failure, after_seconds: float = 0) -> Case[KeywordMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(create_keyword_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_keyword_created_default() -> Case[KeywordMutationResult]:
    return Case.branch_result(CREATED, KeywordMutationResult(keyword_id='44'))

setattr(create_keyword_created_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_updated(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_keyword_updated, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_provider_rejected(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_keyword_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_invalid_response(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_keyword_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_defect(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_keyword_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_retry(failure: Failure, after_seconds: float = 0) -> Case[KeywordMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(update_keyword_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_keyword_updated_default() -> Case[KeywordMutationResult]:
    return Case.branch_result(UPDATED, KeywordMutationResult(keyword_id='44'))

setattr(update_keyword_updated_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_deleted(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_keyword_deleted, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_provider_rejected(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_keyword_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_invalid_response(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_keyword_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_defect(value: KeywordMutationResult, failure: Failure | None = None) -> Case[KeywordMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_keyword_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_retry(failure: Failure, after_seconds: float = 0) -> Case[KeywordMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_keyword_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_keyword_deleted_default() -> Case[KeywordMutationResult]:
    return Case.branch_result(DELETED, KeywordMutationResult(keyword_id='44'))

setattr(delete_keyword_deleted_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_listed(value: AdGroupsPage, failure: Failure | None = None) -> Case[AdGroupsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ad_groups_listed, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_provider_rejected(value: AdGroupsPage, failure: Failure | None = None) -> Case[AdGroupsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ad_groups_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_invalid_response(value: AdGroupsPage, failure: Failure | None = None) -> Case[AdGroupsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ad_groups_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_defect(value: AdGroupsPage, failure: Failure | None = None) -> Case[AdGroupsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ad_groups_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_retry(failure: Failure, after_seconds: float = 0) -> Case[AdGroupsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ad_groups_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_ad_groups_listed_default() -> Case[AdGroupsPage]:
    return Case.branch_result(LISTED, AdGroupsPage(ad_groups=(AdGroupSummary(id='33', name='Example', status='Paused'),)))

setattr(list_ad_groups_listed_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_found(value: AdGroupSummary, failure: Failure | None = None) -> Case[AdGroupSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ad_group_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_not_found(value: AdGroupSummary, failure: Failure | None = None) -> Case[AdGroupSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ad_group_not_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_provider_rejected(value: AdGroupSummary, failure: Failure | None = None) -> Case[AdGroupSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ad_group_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_invalid_response(value: AdGroupSummary, failure: Failure | None = None) -> Case[AdGroupSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ad_group_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_defect(value: AdGroupSummary, failure: Failure | None = None) -> Case[AdGroupSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ad_group_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_retry(failure: Failure, after_seconds: float = 0) -> Case[AdGroupSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_ad_group_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_ad_group_found_default() -> Case[AdGroupSummary]:
    return Case.branch_result(FOUND, AdGroupSummary(id='33', name='Example', status='Paused'))

setattr(get_ad_group_found_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_created(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_ad_group_created, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_provider_rejected(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_ad_group_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_uncertain(value: AdGroupMutationResult, failure: Failure) -> Case[AdGroupMutationResult]:
    return Case.uncertain(value, failure)

setattr(create_ad_group_uncertain, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_defect(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_ad_group_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_retry(failure: Failure, after_seconds: float = 0) -> Case[AdGroupMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(create_ad_group_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_ad_group_created_default() -> Case[AdGroupMutationResult]:
    return Case.branch_result(CREATED, AdGroupMutationResult(ad_group_id='33'))

setattr(create_ad_group_created_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_updated(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ad_group_updated, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_provider_rejected(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ad_group_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_invalid_response(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ad_group_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_defect(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ad_group_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_retry(failure: Failure, after_seconds: float = 0) -> Case[AdGroupMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(update_ad_group_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_ad_group_updated_default() -> Case[AdGroupMutationResult]:
    return Case.branch_result(UPDATED, AdGroupMutationResult(ad_group_id='33'))

setattr(update_ad_group_updated_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_deleted(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_ad_group_deleted, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_provider_rejected(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_ad_group_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_invalid_response(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_ad_group_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_defect(value: AdGroupMutationResult, failure: Failure | None = None) -> Case[AdGroupMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_ad_group_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_retry(failure: Failure, after_seconds: float = 0) -> Case[AdGroupMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_ad_group_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_ad_group_deleted_default() -> Case[AdGroupMutationResult]:
    return Case.branch_result(DELETED, AdGroupMutationResult(ad_group_id='33'))

setattr(delete_ad_group_deleted_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_campaign_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_not_found(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_campaign_not_found, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_provider_rejected(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_campaign_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_invalid_response(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_campaign_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_defect(value: CampaignSummary, failure: Failure | None = None) -> Case[CampaignSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_campaign_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_campaign_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def get_campaign_found_default() -> Case[CampaignSummary]:
    return Case.branch_result(FOUND, CampaignSummary(id='98765', name='Sample Search', campaign_type='Search', status='Active'))

setattr(get_campaign_found_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_created(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_campaign_created, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_campaign_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_uncertain(value: CampaignMutationResult, failure: Failure) -> Case[CampaignMutationResult]:
    return Case.uncertain(value, failure)

setattr(create_campaign_uncertain, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_campaign_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(create_campaign_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def create_campaign_created_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(CREATED, CampaignMutationResult(campaign_id='98765'))

setattr(create_campaign_created_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_updated(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_campaign_updated, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_campaign_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_invalid_response(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_campaign_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_campaign_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(update_campaign_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def update_campaign_updated_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(UPDATED, CampaignMutationResult(campaign_id='98765'))

setattr(update_campaign_updated_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_deleted(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DELETED, value, failure)

setattr(delete_campaign_deleted, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_provider_rejected(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(delete_campaign_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_invalid_response(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(delete_campaign_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_defect(value: CampaignMutationResult, failure: Failure | None = None) -> Case[CampaignMutationResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(delete_campaign_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignMutationResult]:
    return Case.retry(failure, after_seconds)

setattr(delete_campaign_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def delete_campaign_deleted_default() -> Case[CampaignMutationResult]:
    return Case.branch_result(DELETED, CampaignMutationResult(campaign_id='98765'))

setattr(delete_campaign_deleted_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

def list_campaigns_listed_default() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(CampaignSummary(id='123456789', name='Sample Search', campaign_type='Search', status='Active'),)))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")


class Mock:

    def __init__(self, connection_name: str = "microsoft-advertising") -> None:
        self.list_ads_script: Query[ListAdsInput, AdsPage] = Query(LIST_ADS_DEFINITION)
        self.list_ads_script.default(list_ads_listed_default())
        self.get_ad_script: Query[GetAdInput, AdSummary] = Query(GET_AD_DEFINITION)
        self.get_ad_script.default(get_ad_found_default())
        self.create_responsive_search_ad_script: Mutation[CreateResponsiveSearchAdInput, AdMutationResult] = Mutation(CREATE_RESPONSIVE_SEARCH_AD_DEFINITION)
        self.create_responsive_search_ad_script.default(create_responsive_search_ad_created_default())
        self.update_ad_script: Mutation[UpdateAdInput, AdMutationResult] = Mutation(UPDATE_AD_DEFINITION)
        self.update_ad_script.default(update_ad_updated_default())
        self.delete_ad_script: Mutation[DeleteAdInput, AdMutationResult] = Mutation(DELETE_AD_DEFINITION)
        self.delete_ad_script.default(delete_ad_deleted_default())
        self.list_keywords_script: Query[ListKeywordsInput, KeywordsPage] = Query(LIST_KEYWORDS_DEFINITION)
        self.list_keywords_script.default(list_keywords_listed_default())
        self.get_keyword_script: Query[GetKeywordInput, KeywordSummary] = Query(GET_KEYWORD_DEFINITION)
        self.get_keyword_script.default(get_keyword_found_default())
        self.create_keyword_script: Mutation[CreateKeywordInput, KeywordMutationResult] = Mutation(CREATE_KEYWORD_DEFINITION)
        self.create_keyword_script.default(create_keyword_created_default())
        self.update_keyword_script: Mutation[UpdateKeywordInput, KeywordMutationResult] = Mutation(UPDATE_KEYWORD_DEFINITION)
        self.update_keyword_script.default(update_keyword_updated_default())
        self.delete_keyword_script: Mutation[DeleteKeywordInput, KeywordMutationResult] = Mutation(DELETE_KEYWORD_DEFINITION)
        self.delete_keyword_script.default(delete_keyword_deleted_default())
        self.list_ad_groups_script: Query[ListAdGroupsInput, AdGroupsPage] = Query(LIST_AD_GROUPS_DEFINITION)
        self.list_ad_groups_script.default(list_ad_groups_listed_default())
        self.get_ad_group_script: Query[GetAdGroupInput, AdGroupSummary] = Query(GET_AD_GROUP_DEFINITION)
        self.get_ad_group_script.default(get_ad_group_found_default())
        self.create_ad_group_script: Mutation[CreateAdGroupInput, AdGroupMutationResult] = Mutation(CREATE_AD_GROUP_DEFINITION)
        self.create_ad_group_script.default(create_ad_group_created_default())
        self.update_ad_group_script: Mutation[UpdateAdGroupInput, AdGroupMutationResult] = Mutation(UPDATE_AD_GROUP_DEFINITION)
        self.update_ad_group_script.default(update_ad_group_updated_default())
        self.delete_ad_group_script: Mutation[DeleteAdGroupInput, AdGroupMutationResult] = Mutation(DELETE_AD_GROUP_DEFINITION)
        self.delete_ad_group_script.default(delete_ad_group_deleted_default())
        self.get_campaign_script: Query[GetCampaignInput, CampaignSummary] = Query(GET_CAMPAIGN_DEFINITION)
        self.get_campaign_script.default(get_campaign_found_default())
        self.create_campaign_script: Mutation[CreateCampaignInput, CampaignMutationResult] = Mutation(CREATE_CAMPAIGN_DEFINITION)
        self.create_campaign_script.default(create_campaign_created_default())
        self.update_campaign_script: Mutation[UpdateCampaignInput, CampaignMutationResult] = Mutation(UPDATE_CAMPAIGN_DEFINITION)
        self.update_campaign_script.default(update_campaign_updated_default())
        self.delete_campaign_script: Mutation[DeleteCampaignInput, CampaignMutationResult] = Mutation(DELETE_CAMPAIGN_DEFINITION)
        self.delete_campaign_script.default(delete_campaign_deleted_default())
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self._connection = new_connection_with_operations(
            list_ads=self.list_ads_script,
            get_ad=self.get_ad_script,
            create_responsive_search_ad=self.create_responsive_search_ad_script,
            update_ad=self.update_ad_script,
            delete_ad=self.delete_ad_script,
            list_keywords=self.list_keywords_script,
            get_keyword=self.get_keyword_script,
            create_keyword=self.create_keyword_script,
            update_keyword=self.update_keyword_script,
            delete_keyword=self.delete_keyword_script,
            list_ad_groups=self.list_ad_groups_script,
            get_ad_group=self.get_ad_group_script,
            create_ad_group=self.create_ad_group_script,
            update_ad_group=self.update_ad_group_script,
            delete_ad_group=self.delete_ad_group_script,
            get_campaign=self.get_campaign_script,
            create_campaign=self.create_campaign_script,
            update_campaign=self.update_campaign_script,
            delete_campaign=self.delete_campaign_script,
            list_campaigns=self.list_campaigns_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.microsoft_advertising.microsoftadvertisingmock")

__all__ = [
    "Mock",
    "list_ads_listed",
    "list_ads_provider_rejected",
    "list_ads_invalid_response",
    "list_ads_defect",
    "list_ads_retry",
    "list_ads_listed_default",
    "get_ad_found",
    "get_ad_not_found",
    "get_ad_provider_rejected",
    "get_ad_invalid_response",
    "get_ad_defect",
    "get_ad_retry",
    "get_ad_found_default",
    "create_responsive_search_ad_created",
    "create_responsive_search_ad_provider_rejected",
    "create_responsive_search_ad_uncertain",
    "create_responsive_search_ad_defect",
    "create_responsive_search_ad_retry",
    "create_responsive_search_ad_created_default",
    "update_ad_updated",
    "update_ad_provider_rejected",
    "update_ad_invalid_response",
    "update_ad_defect",
    "update_ad_retry",
    "update_ad_updated_default",
    "delete_ad_deleted",
    "delete_ad_provider_rejected",
    "delete_ad_invalid_response",
    "delete_ad_defect",
    "delete_ad_retry",
    "delete_ad_deleted_default",
    "list_keywords_listed",
    "list_keywords_provider_rejected",
    "list_keywords_invalid_response",
    "list_keywords_defect",
    "list_keywords_retry",
    "list_keywords_listed_default",
    "get_keyword_found",
    "get_keyword_not_found",
    "get_keyword_provider_rejected",
    "get_keyword_invalid_response",
    "get_keyword_defect",
    "get_keyword_retry",
    "get_keyword_found_default",
    "create_keyword_created",
    "create_keyword_provider_rejected",
    "create_keyword_uncertain",
    "create_keyword_defect",
    "create_keyword_retry",
    "create_keyword_created_default",
    "update_keyword_updated",
    "update_keyword_provider_rejected",
    "update_keyword_invalid_response",
    "update_keyword_defect",
    "update_keyword_retry",
    "update_keyword_updated_default",
    "delete_keyword_deleted",
    "delete_keyword_provider_rejected",
    "delete_keyword_invalid_response",
    "delete_keyword_defect",
    "delete_keyword_retry",
    "delete_keyword_deleted_default",
    "list_ad_groups_listed",
    "list_ad_groups_provider_rejected",
    "list_ad_groups_invalid_response",
    "list_ad_groups_defect",
    "list_ad_groups_retry",
    "list_ad_groups_listed_default",
    "get_ad_group_found",
    "get_ad_group_not_found",
    "get_ad_group_provider_rejected",
    "get_ad_group_invalid_response",
    "get_ad_group_defect",
    "get_ad_group_retry",
    "get_ad_group_found_default",
    "create_ad_group_created",
    "create_ad_group_provider_rejected",
    "create_ad_group_uncertain",
    "create_ad_group_defect",
    "create_ad_group_retry",
    "create_ad_group_created_default",
    "update_ad_group_updated",
    "update_ad_group_provider_rejected",
    "update_ad_group_invalid_response",
    "update_ad_group_defect",
    "update_ad_group_retry",
    "update_ad_group_updated_default",
    "delete_ad_group_deleted",
    "delete_ad_group_provider_rejected",
    "delete_ad_group_invalid_response",
    "delete_ad_group_defect",
    "delete_ad_group_retry",
    "delete_ad_group_deleted_default",
    "get_campaign_found",
    "get_campaign_not_found",
    "get_campaign_provider_rejected",
    "get_campaign_invalid_response",
    "get_campaign_defect",
    "get_campaign_retry",
    "get_campaign_found_default",
    "create_campaign_created",
    "create_campaign_provider_rejected",
    "create_campaign_uncertain",
    "create_campaign_defect",
    "create_campaign_retry",
    "create_campaign_created_default",
    "update_campaign_updated",
    "update_campaign_provider_rejected",
    "update_campaign_invalid_response",
    "update_campaign_defect",
    "update_campaign_retry",
    "update_campaign_updated_default",
    "delete_campaign_deleted",
    "delete_campaign_provider_rejected",
    "delete_campaign_invalid_response",
    "delete_campaign_defect",
    "delete_campaign_retry",
    "delete_campaign_deleted_default",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
]
