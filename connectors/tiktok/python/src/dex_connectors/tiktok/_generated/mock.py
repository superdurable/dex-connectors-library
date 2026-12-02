# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AdWriteResult, AdgroupWriteResult, AdgroupsPage, AdsPage, AdvertisingResourceMetadata, AdvertisingStatusResult, CampaignMetadata, CampaignWriteResult, CampaignsPage, CreateAdInput, CreateAdgroupInput, CreateCampaignInput, ListAdgroupsInput, ListAdsInput, ListCampaignsInput, UpdateAdInput, UpdateAdStatusInput, UpdateAdgroupInput, UpdateAdgroupStatusInput, UpdateCampaignInput, UpdateCampaignStatusInput
from .definitions import CONNECTOR_ID, CREATED, CREATE_ADGROUP_DEFINITION, CREATE_AD_DEFINITION, CREATE_CAMPAIGN_DEFINITION, DEFECT, INVALID_RESPONSE, LISTED, LIST_ADGROUPS_DEFINITION, LIST_ADS_DEFINITION, LIST_CAMPAIGNS_DEFINITION, PROVIDER_REJECTED, UNCERTAIN, UPDATED, UPDATE_ADGROUP_DEFINITION, UPDATE_ADGROUP_STATUS_DEFINITION, UPDATE_AD_DEFINITION, UPDATE_AD_STATUS_DEFINITION, UPDATE_CAMPAIGN_DEFINITION, UPDATE_CAMPAIGN_STATUS_DEFINITION

def list_campaigns_listed(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_campaigns_listed, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_campaigns_provider_rejected(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_campaigns_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_campaigns_invalid_response(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_campaigns_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_campaigns_defect(value: CampaignsPage, failure: Failure | None = None) -> Case[CampaignsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_campaigns_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_campaigns_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_campaigns_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_campaigns_listed_default() -> Case[CampaignsPage]:
    return Case.branch_result(LISTED, CampaignsPage(campaigns=(CampaignMetadata(id='1845123456789012345', name='Example Campaign'),), page=1, total_pages=1))

setattr(list_campaigns_listed_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_created(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_ad_created, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_provider_rejected(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_ad_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_uncertain(value: AdWriteResult, failure: Failure) -> Case[AdWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_ad_uncertain, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_defect(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_ad_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_ad_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_ad_created_default() -> Case[AdWriteResult]:
    return Case.branch_result(CREATED, AdWriteResult(id='1845123456789012347'))

setattr(create_ad_created_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_updated(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ad_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_provider_rejected(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ad_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_invalid_response(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ad_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_defect(value: AdWriteResult, failure: Failure | None = None) -> Case[AdWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ad_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_retry(failure: Failure, after_seconds: float = 0) -> Case[AdWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_ad_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_updated_default() -> Case[AdWriteResult]:
    return Case.branch_result(UPDATED, AdWriteResult(id='1845123456789012347'))

setattr(update_ad_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_created(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_adgroup_created, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_provider_rejected(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_adgroup_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_uncertain(value: AdgroupWriteResult, failure: Failure) -> Case[AdgroupWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_adgroup_uncertain, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_defect(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_adgroup_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_retry(failure: Failure, after_seconds: float = 0) -> Case[AdgroupWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_adgroup_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_adgroup_created_default() -> Case[AdgroupWriteResult]:
    return Case.branch_result(CREATED, AdgroupWriteResult(id='1845123456789012346'))

setattr(create_adgroup_created_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_updated(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_adgroup_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_provider_rejected(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_adgroup_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_invalid_response(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_adgroup_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_defect(value: AdgroupWriteResult, failure: Failure | None = None) -> Case[AdgroupWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_adgroup_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_retry(failure: Failure, after_seconds: float = 0) -> Case[AdgroupWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_adgroup_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_updated_default() -> Case[AdgroupWriteResult]:
    return Case.branch_result(UPDATED, AdgroupWriteResult(id='1845123456789012346'))

setattr(update_adgroup_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_created(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_campaign_created, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_provider_rejected(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_campaign_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_uncertain(value: CampaignWriteResult, failure: Failure) -> Case[CampaignWriteResult]:
    return Case.uncertain(value, failure)

setattr(create_campaign_uncertain, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_defect(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_campaign_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(create_campaign_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def create_campaign_created_default() -> Case[CampaignWriteResult]:
    return Case.branch_result(CREATED, CampaignWriteResult(id='1845123456789012345'))

setattr(create_campaign_created_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_updated(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_campaign_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_provider_rejected(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_campaign_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_invalid_response(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_campaign_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_defect(value: CampaignWriteResult, failure: Failure | None = None) -> Case[CampaignWriteResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_campaign_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_retry(failure: Failure, after_seconds: float = 0) -> Case[CampaignWriteResult]:
    return Case.retry(failure, after_seconds)

setattr(update_campaign_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_updated_default() -> Case[CampaignWriteResult]:
    return Case.branch_result(UPDATED, CampaignWriteResult(id='1845123456789012345'))

setattr(update_campaign_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_updated(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_campaign_status_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_provider_rejected(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_campaign_status_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_invalid_response(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_campaign_status_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_defect(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_campaign_status_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_retry(failure: Failure, after_seconds: float = 0) -> Case[AdvertisingStatusResult]:
    return Case.retry(failure, after_seconds)

setattr(update_campaign_status_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_campaign_status_updated_default() -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, AdvertisingStatusResult(resource_id='1845123456789012345', operation_status='DISABLE'))

setattr(update_campaign_status_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_updated(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_adgroup_status_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_provider_rejected(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_adgroup_status_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_invalid_response(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_adgroup_status_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_defect(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_adgroup_status_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_retry(failure: Failure, after_seconds: float = 0) -> Case[AdvertisingStatusResult]:
    return Case.retry(failure, after_seconds)

setattr(update_adgroup_status_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_adgroup_status_updated_default() -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, AdvertisingStatusResult(resource_id='1845123456789012345', operation_status='DISABLE'))

setattr(update_adgroup_status_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_updated(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, value, failure)

setattr(update_ad_status_updated, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_provider_rejected(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_ad_status_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_invalid_response(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(update_ad_status_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_defect(value: AdvertisingStatusResult, failure: Failure | None = None) -> Case[AdvertisingStatusResult]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_ad_status_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_retry(failure: Failure, after_seconds: float = 0) -> Case[AdvertisingStatusResult]:
    return Case.retry(failure, after_seconds)

setattr(update_ad_status_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def update_ad_status_updated_default() -> Case[AdvertisingStatusResult]:
    return Case.branch_result(UPDATED, AdvertisingStatusResult(resource_id='1845123456789012345', operation_status='DISABLE'))

setattr(update_ad_status_updated_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_listed(value: AdgroupsPage, failure: Failure | None = None) -> Case[AdgroupsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_adgroups_listed, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_provider_rejected(value: AdgroupsPage, failure: Failure | None = None) -> Case[AdgroupsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_adgroups_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_invalid_response(value: AdgroupsPage, failure: Failure | None = None) -> Case[AdgroupsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_adgroups_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_defect(value: AdgroupsPage, failure: Failure | None = None) -> Case[AdgroupsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_adgroups_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_retry(failure: Failure, after_seconds: float = 0) -> Case[AdgroupsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_adgroups_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_adgroups_listed_default() -> Case[AdgroupsPage]:
    return Case.branch_result(LISTED, AdgroupsPage(adgroups=(AdvertisingResourceMetadata(id='1845123456789012346', name='Example Ad Group'),), page=1, total_pages=1))

setattr(list_adgroups_listed_default, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_listed(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_ads_listed, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_provider_rejected(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_ads_provider_rejected, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_invalid_response(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_ads_invalid_response, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_defect(value: AdsPage, failure: Failure | None = None) -> Case[AdsPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_ads_defect, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_retry(failure: Failure, after_seconds: float = 0) -> Case[AdsPage]:
    return Case.retry(failure, after_seconds)

setattr(list_ads_retry, '__module__', "dex_connectors.tiktok.tiktokmock")

def list_ads_listed_default() -> Case[AdsPage]:
    return Case.branch_result(LISTED, AdsPage(ads=(AdvertisingResourceMetadata(id='1845123456789012347', name='Example Ad'),), page=1, total_pages=1))

setattr(list_ads_listed_default, '__module__', "dex_connectors.tiktok.tiktokmock")


class Mock:

    def __init__(self, connection_name: str = "tiktok-business") -> None:
        self.list_campaigns_script: Query[ListCampaignsInput, CampaignsPage] = Query(LIST_CAMPAIGNS_DEFINITION)
        self.list_campaigns_script.default(list_campaigns_listed_default())
        self.create_ad_script: Mutation[CreateAdInput, AdWriteResult] = Mutation(CREATE_AD_DEFINITION)
        self.create_ad_script.default(create_ad_created_default())
        self.update_ad_script: Mutation[UpdateAdInput, AdWriteResult] = Mutation(UPDATE_AD_DEFINITION)
        self.update_ad_script.default(update_ad_updated_default())
        self.create_adgroup_script: Mutation[CreateAdgroupInput, AdgroupWriteResult] = Mutation(CREATE_ADGROUP_DEFINITION)
        self.create_adgroup_script.default(create_adgroup_created_default())
        self.update_adgroup_script: Mutation[UpdateAdgroupInput, AdgroupWriteResult] = Mutation(UPDATE_ADGROUP_DEFINITION)
        self.update_adgroup_script.default(update_adgroup_updated_default())
        self.create_campaign_script: Mutation[CreateCampaignInput, CampaignWriteResult] = Mutation(CREATE_CAMPAIGN_DEFINITION)
        self.create_campaign_script.default(create_campaign_created_default())
        self.update_campaign_script: Mutation[UpdateCampaignInput, CampaignWriteResult] = Mutation(UPDATE_CAMPAIGN_DEFINITION)
        self.update_campaign_script.default(update_campaign_updated_default())
        self.update_campaign_status_script: Mutation[UpdateCampaignStatusInput, AdvertisingStatusResult] = Mutation(UPDATE_CAMPAIGN_STATUS_DEFINITION)
        self.update_campaign_status_script.default(update_campaign_status_updated_default())
        self.update_adgroup_status_script: Mutation[UpdateAdgroupStatusInput, AdvertisingStatusResult] = Mutation(UPDATE_ADGROUP_STATUS_DEFINITION)
        self.update_adgroup_status_script.default(update_adgroup_status_updated_default())
        self.update_ad_status_script: Mutation[UpdateAdStatusInput, AdvertisingStatusResult] = Mutation(UPDATE_AD_STATUS_DEFINITION)
        self.update_ad_status_script.default(update_ad_status_updated_default())
        self.list_adgroups_script: Query[ListAdgroupsInput, AdgroupsPage] = Query(LIST_ADGROUPS_DEFINITION)
        self.list_adgroups_script.default(list_adgroups_listed_default())
        self.list_ads_script: Query[ListAdsInput, AdsPage] = Query(LIST_ADS_DEFINITION)
        self.list_ads_script.default(list_ads_listed_default())
        self._connection = new_connection_with_operations(
            list_campaigns=self.list_campaigns_script,
            create_ad=self.create_ad_script,
            update_ad=self.update_ad_script,
            create_adgroup=self.create_adgroup_script,
            update_adgroup=self.update_adgroup_script,
            create_campaign=self.create_campaign_script,
            update_campaign=self.update_campaign_script,
            update_campaign_status=self.update_campaign_status_script,
            update_adgroup_status=self.update_adgroup_status_script,
            update_ad_status=self.update_ad_status_script,
            list_adgroups=self.list_adgroups_script,
            list_ads=self.list_ads_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.tiktok.tiktokmock")

__all__ = [
    "Mock",
    "list_campaigns_listed",
    "list_campaigns_provider_rejected",
    "list_campaigns_invalid_response",
    "list_campaigns_defect",
    "list_campaigns_retry",
    "list_campaigns_listed_default",
    "create_ad_created",
    "create_ad_provider_rejected",
    "create_ad_uncertain",
    "create_ad_defect",
    "create_ad_retry",
    "create_ad_created_default",
    "update_ad_updated",
    "update_ad_provider_rejected",
    "update_ad_invalid_response",
    "update_ad_defect",
    "update_ad_retry",
    "update_ad_updated_default",
    "create_adgroup_created",
    "create_adgroup_provider_rejected",
    "create_adgroup_uncertain",
    "create_adgroup_defect",
    "create_adgroup_retry",
    "create_adgroup_created_default",
    "update_adgroup_updated",
    "update_adgroup_provider_rejected",
    "update_adgroup_invalid_response",
    "update_adgroup_defect",
    "update_adgroup_retry",
    "update_adgroup_updated_default",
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
    "update_campaign_status_updated",
    "update_campaign_status_provider_rejected",
    "update_campaign_status_invalid_response",
    "update_campaign_status_defect",
    "update_campaign_status_retry",
    "update_campaign_status_updated_default",
    "update_adgroup_status_updated",
    "update_adgroup_status_provider_rejected",
    "update_adgroup_status_invalid_response",
    "update_adgroup_status_defect",
    "update_adgroup_status_retry",
    "update_adgroup_status_updated_default",
    "update_ad_status_updated",
    "update_ad_status_provider_rejected",
    "update_ad_status_invalid_response",
    "update_ad_status_defect",
    "update_ad_status_retry",
    "update_ad_status_updated_default",
    "list_adgroups_listed",
    "list_adgroups_provider_rejected",
    "list_adgroups_invalid_response",
    "list_adgroups_defect",
    "list_adgroups_retry",
    "list_adgroups_listed_default",
    "list_ads_listed",
    "list_ads_provider_rejected",
    "list_ads_invalid_response",
    "list_ads_defect",
    "list_ads_retry",
    "list_ads_listed_default",
]
