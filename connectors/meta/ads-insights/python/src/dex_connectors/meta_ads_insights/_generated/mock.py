# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AdMetadata, GetAdInput, GetInsightsInput, InsightMetrics, InsightsPage, ListMarketingObjectsInput, MarketingObjectsPage
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_AD_DEFINITION, GET_INSIGHTS_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ADS_DEFINITION, LIST_AD_SETS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def list_ads_listed(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ads_listed, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_not_found(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_ads_not_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_provider_rejected(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ads_provider_rejected, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_invalid_response(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ads_invalid_response, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_defect(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ads_defect, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingObjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ads_retry, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ads_listed_default() -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, MarketingObjectsPage(objects=(AdMetadata(id='123456789012345', name='Spring campaign image', status='ACTIVE', effective_status='ACTIVE'),), next_cursor=''))

setattr(list_ads_listed_default, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_listed(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ad_sets_listed, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_not_found(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_ad_sets_not_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_provider_rejected(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ad_sets_provider_rejected, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_invalid_response(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ad_sets_invalid_response, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_defect(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ad_sets_defect, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingObjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ad_sets_retry, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_ad_sets_listed_default() -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, MarketingObjectsPage(objects=(AdMetadata(id='223456789012345', name='Spring audience', status='ACTIVE', effective_status='ACTIVE'),), next_cursor=''))

setattr(list_ad_sets_listed_default, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_listed(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_not_found(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(list_campaigns_not_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_provider_rejected(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_invalid_response(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_defect(value: MarketingObjectsPage, failure: Failure | None = None) -> Case[MarketingObjectsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[MarketingObjectsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def list_campaigns_listed_default() -> Case[MarketingObjectsPage]:
    return Case.branch_result(LISTED, MarketingObjectsPage(objects=(AdMetadata(id='323456789012345', name='Spring campaign', status='ACTIVE', effective_status='ACTIVE'),), next_cursor=''))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_listed(value: InsightsPage, failure: Failure | None = None) -> Case[InsightsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(get_insights_listed, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_not_found(value: InsightsPage, failure: Failure | None = None) -> Case[InsightsPage]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_insights_not_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_provider_rejected(value: InsightsPage, failure: Failure | None = None) -> Case[InsightsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_insights_provider_rejected, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_invalid_response(value: InsightsPage, failure: Failure | None = None) -> Case[InsightsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_insights_invalid_response, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_defect(value: InsightsPage, failure: Failure | None = None) -> Case[InsightsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_insights_defect, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_retry(failure: Failure, after_seconds: float = 0) -> Case[InsightsPage]:
    return Case.retry(failure, after_seconds)

setattr(get_insights_retry, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_insights_listed_default() -> Case[InsightsPage]:
    return Case.branch_result(LISTED, InsightsPage(rows=(InsightMetrics(account_id='123456789012345', campaign_id='987654321012345', date_start='2026-11-01', date_stop='2026-11-07', impressions='361324', clicks='7346', spend='5339.5'),), next_cursor=''))

setattr(get_insights_listed_default, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_found(value: AdMetadata, failure: Failure | None = None) -> Case[AdMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_ad_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_not_found(value: AdMetadata, failure: Failure | None = None) -> Case[AdMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_ad_not_found, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_provider_rejected(value: AdMetadata, failure: Failure | None = None) -> Case[AdMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_ad_provider_rejected, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_invalid_response(value: AdMetadata, failure: Failure | None = None) -> Case[AdMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_ad_invalid_response, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_defect(value: AdMetadata, failure: Failure | None = None) -> Case[AdMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_ad_defect, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_ad_retry, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

def get_ad_found_default() -> Case[AdMetadata]:
    return Case.branch_result(FOUND, AdMetadata(id='123456789012345', name='Spring campaign image', status='ACTIVE', effective_status='ACTIVE'))

setattr(get_ad_found_default, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")


class Mock:

    def __init__(self, connection_name: str = "meta-ads-insights") -> None:
        self.list_ads_script: Query[ListMarketingObjectsInput, MarketingObjectsPage] = Query(LIST_ADS_DEFINITION)
        self.list_ads_script.default(list_ads_listed_default())
        self.list_ad_sets_script: Query[ListMarketingObjectsInput, MarketingObjectsPage] = Query(LIST_AD_SETS_DEFINITION)
        self.list_ad_sets_script.default(list_ad_sets_listed_default())
        self.list_campaigns_script: Query[ListMarketingObjectsInput, MarketingObjectsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.get_insights_script: Query[GetInsightsInput, InsightsPage] = Query(GET_INSIGHTS_DEFINITION)
        self.get_insights_script.default(get_insights_listed_default())
        self.get_ad_script: Query[GetAdInput, AdMetadata] = Query(GET_AD_DEFINITION)
        self.get_ad_script.default(get_ad_found_default())
        self._connection = new_connection_with_operations(
            list_ads=self.list_ads_script,
            list_ad_sets=self.list_ad_sets_script,
            list_campaigns=self.list_campaigns_script,
            get_insights=self.get_insights_script,
            get_ad=self.get_ad_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.meta_ads_insights.metaadsinsightsmock")

__all__ = [
    "Mock",
    "list_ads_listed",
    "list_ads_not_found",
    "list_ads_provider_rejected",
    "list_ads_invalid_response",
    "list_ads_defect",
    "list_ads_retry",
    "list_ads_listed_default",
    "list_ad_sets_listed",
    "list_ad_sets_not_found",
    "list_ad_sets_provider_rejected",
    "list_ad_sets_invalid_response",
    "list_ad_sets_defect",
    "list_ad_sets_retry",
    "list_ad_sets_listed_default",
    "list_campaigns_listed",
    "list_campaigns_not_found",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "get_insights_listed",
    "get_insights_not_found",
    "get_insights_provider_rejected",
    "get_insights_invalid_response",
    "get_insights_defect",
    "get_insights_retry",
    "get_insights_listed_default",
    "get_ad_found",
    "get_ad_not_found",
    "get_ad_provider_rejected",
    "get_ad_invalid_response",
    "get_ad_defect",
    "get_ad_retry",
    "get_ad_found_default",
]
