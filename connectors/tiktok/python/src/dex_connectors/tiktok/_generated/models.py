# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

def _replace_nil_slices(value: Any, depth: int) -> Any:
    if value is None:
        return ()
    if depth == 1:
        return tuple(value)
    return tuple(_replace_nil_slices(item, depth - 1) for item in value)


# ListCampaignsInput selects one advertiser campaign page.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # AdvertiserID is the decimal ad account ID from TikTok Ads Manager.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # Page starts at one; zero uses one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize accepts 1 through 1000 campaigns; zero uses ten.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.tiktok.models')


# CampaignMetadata contains a stable campaign ID and display name.
@dataclass(frozen=True, slots=True)
class CampaignMetadata:
    # ID is the decimal campaign ID returned by TikTok.
    id: str = ''
    # Name is the campaign's display name.
    name: str = ''


setattr(CampaignMetadata, '__module__', 'dex_connectors.tiktok.models')


# CampaignsPage contains one bounded campaign page and pagination metadata.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    # Campaigns are the campaign identities on this page.
    campaigns: tuple[CampaignMetadata, ...] = ()
    # Page is the one-based page number returned by TikTok.
    page: int = 0
    # TotalPages is zero when no campaign pages exist.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[CampaignMetadata, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[CampaignMetadata, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.tiktok.models')


# CreateAdInput creates one regular single-video ad.
@dataclass(frozen=True, slots=True)
class CreateAdInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # AdgroupID is the parent ad group ID.
    adgroup_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adgroupId'})
    # Name is the ad display name.
    name: str = ''
    # Text is the visible ad copy.
    text: str = ''
    # VideoID identifies a video uploaded to TikTok's creative library.
    video_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'videoId'})
    # ImageID identifies the video's cover image.
    image_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'imageId'})
    # IdentityID is the authorized TikTok identity.
    identity_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'identityId'})
    # IdentityType is the provider identity type, such as CUSTOMIZED_USER.
    identity_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'identityType'})
    # CallToAction is a provider CTA such as LEARN_MORE.
    call_to_action: str = _dataclass_field(default='', metadata={'dex_json_name': 'callToAction'})
    # LandingPageURL is the public HTTPS destination without credentials.
    landing_page_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'landingPageUrl'})


setattr(CreateAdInput, '__module__', 'dex_connectors.tiktok.models')


# AdWriteResult identifies a confirmed ad write.
@dataclass(frozen=True, slots=True)
class AdWriteResult:
    # ID is the created or updated ad ID.
    id: str = ''


setattr(AdWriteResult, '__module__', 'dex_connectors.tiktok.models')


# UpdateAdInput patches one regular ad's name or text.
@dataclass(frozen=True, slots=True)
class UpdateAdInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # AdgroupID is the parent ad group ID.
    adgroup_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adgroupId'})
    # AdID is the selected ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})
    # Name is an optional replacement display name.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Text is optional replacement ad copy.
    text: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateAdInput, '__module__', 'dex_connectors.tiktok.models')


# CreateAdgroupInput creates one regular ad group.
@dataclass(frozen=True, slots=True)
class CreateAdgroupInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # CampaignID is the parent campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Name is the ad group display name.
    name: str = ''
    # BillingEvent is TikTok's billing event.
    billing_event: str = _dataclass_field(default='', metadata={'dex_json_name': 'billingEvent'})
    # Budget is the ad group budget in advertiser currency.
    budget: float = 0.0
    # BudgetMode is the TikTok budget mode.
    budget_mode: str = _dataclass_field(default='', metadata={'dex_json_name': 'budgetMode'})
    # OptimizationGoal is TikTok's optimization goal.
    optimization_goal: str = _dataclass_field(default='', metadata={'dex_json_name': 'optimizationGoal'})
    # Pacing is TikTok's delivery pacing mode.
    pacing: str = ''
    # ScheduleStartTime is the provider-formatted start time.
    schedule_start_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleStartTime'})
    # ScheduleEndTime is the optional provider-formatted end time.
    schedule_end_time: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleEndTime', 'dex_json_omit_default': True})
    # ScheduleType is TikTok's delivery schedule type.
    schedule_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'scheduleType'})
    # LocationIDs are optional TikTok target region IDs.
    location_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'locationIds', 'dex_json_omit_default': True})


setattr(CreateAdgroupInput, '__module__', 'dex_connectors.tiktok.models')


# AdgroupWriteResult identifies a confirmed ad group write.
@dataclass(frozen=True, slots=True)
class AdgroupWriteResult:
    # ID is the created or updated ad group ID.
    id: str = ''


setattr(AdgroupWriteResult, '__module__', 'dex_connectors.tiktok.models')


# UpdateAdgroupInput replaces selected ad group settings.
@dataclass(frozen=True, slots=True)
class UpdateAdgroupInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # AdgroupID is the decimal ad group ID.
    adgroup_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adgroupId'})
    # Name is an optional replacement display name; nil leaves it unchanged.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Budget is an optional replacement amount in advertiser currency; nil leaves it unchanged.
    budget: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateAdgroupInput, '__module__', 'dex_connectors.tiktok.models')


# CreateCampaignInput creates one regular campaign with the minimum provider fields.
@dataclass(frozen=True, slots=True)
class CreateCampaignInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # Name is the campaign display name.
    name: str = ''
    # ObjectiveType is a TikTok objective such as LEAD_GENERATION.
    objective_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'objectiveType'})
    # BudgetMode is a TikTok mode such as BUDGET_MODE_TOTAL; blank omits campaign-level budgeting.
    budget_mode: str = _dataclass_field(default='', metadata={'dex_json_name': 'budgetMode', 'dex_json_omit_default': True})
    # Budget is the campaign budget in advertiser currency; zero omits it.
    budget: float = _dataclass_field(default=0.0, metadata={'dex_json_omit_default': True})


setattr(CreateCampaignInput, '__module__', 'dex_connectors.tiktok.models')


# CampaignWriteResult identifies a confirmed campaign write without account details.
@dataclass(frozen=True, slots=True)
class CampaignWriteResult:
    # ID is the created or updated campaign ID.
    id: str = ''


setattr(CampaignWriteResult, '__module__', 'dex_connectors.tiktok.models')


# UpdateCampaignInput replaces selected campaign settings.
@dataclass(frozen=True, slots=True)
class UpdateCampaignInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # CampaignID is the decimal campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Name is an optional replacement display name; nil leaves it unchanged.
    name: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})
    # Budget is an optional replacement amount in advertiser currency; nil leaves it unchanged.
    budget: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateCampaignInput, '__module__', 'dex_connectors.tiktok.models')


# UpdateCampaignStatusInput sets one campaign's operation status.
@dataclass(frozen=True, slots=True)
class UpdateCampaignStatusInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # CampaignID is the decimal campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # OperationStatus is ENABLE, DISABLE, or DELETE.
    operation_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'operationStatus'})


setattr(UpdateCampaignStatusInput, '__module__', 'dex_connectors.tiktok.models')


# AdvertisingStatusResult identifies a confirmed status change without account details.
@dataclass(frozen=True, slots=True)
class AdvertisingStatusResult:
    # ResourceID is the selected campaign, ad group, or ad ID.
    resource_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'resourceId'})
    # OperationStatus is the requested final status.
    operation_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'operationStatus'})


setattr(AdvertisingStatusResult, '__module__', 'dex_connectors.tiktok.models')


# UpdateAdgroupStatusInput sets one ad group's operation status.
@dataclass(frozen=True, slots=True)
class UpdateAdgroupStatusInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # AdgroupID is the decimal ad group ID.
    adgroup_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adgroupId'})
    # OperationStatus is ENABLE, DISABLE, or DELETE.
    operation_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'operationStatus'})


setattr(UpdateAdgroupStatusInput, '__module__', 'dex_connectors.tiktok.models')


# UpdateAdStatusInput sets one ad's operation status.
@dataclass(frozen=True, slots=True)
class UpdateAdStatusInput:
    # AdvertiserID is the decimal ad account ID.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # AdID is the decimal ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})
    # OperationStatus is ENABLE, DISABLE, or DELETE.
    operation_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'operationStatus'})


setattr(UpdateAdStatusInput, '__module__', 'dex_connectors.tiktok.models')


# ListAdgroupsInput selects one advertiser ad group page.
@dataclass(frozen=True, slots=True)
class ListAdgroupsInput:
    # AdvertiserID is the decimal ad account ID from TikTok Ads Manager.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # Page starts at one; zero uses one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize accepts 1 through 1000 campaigns; zero uses ten.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListAdgroupsInput, '__module__', 'dex_connectors.tiktok.models')


# AdvertisingResourceMetadata contains one TikTok ad group or ad identity.
@dataclass(frozen=True, slots=True)
class AdvertisingResourceMetadata:
    # ID is the decimal resource ID.
    id: str = ''
    # Name is the provider's display name.
    name: str = ''


setattr(AdvertisingResourceMetadata, '__module__', 'dex_connectors.tiktok.models')


# AdgroupsPage contains one bounded ad group page.
@dataclass(frozen=True, slots=True)
class AdgroupsPage:
    # Adgroups are the identities on this page.
    adgroups: tuple[AdvertisingResourceMetadata, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # TotalPages is zero when no pages exist.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'adgroups', _replace_nil_slices(self.adgroups, 1))


AdgroupsPage.__annotations__['adgroups'] = tuple[AdvertisingResourceMetadata, ...] | None
AdgroupsPage.__dataclass_fields__['adgroups'].type = tuple[AdvertisingResourceMetadata, ...] | None
setattr(AdgroupsPage, '__module__', 'dex_connectors.tiktok.models')


# ListAdsInput selects one advertiser ad page.
@dataclass(frozen=True, slots=True)
class ListAdsInput:
    # AdvertiserID is the decimal ad account ID from TikTok Ads Manager.
    advertiser_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertiserId'})
    # Page starts at one; zero uses one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PageSize accepts 1 through 1000 campaigns; zero uses ten.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListAdsInput, '__module__', 'dex_connectors.tiktok.models')


# AdsPage contains one bounded ad page.
@dataclass(frozen=True, slots=True)
class AdsPage:
    # Ads are the identities on this page.
    ads: tuple[AdvertisingResourceMetadata, ...] = ()
    # Page is the one-based page number.
    page: int = 0
    # TotalPages is zero when no pages exist.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ads', _replace_nil_slices(self.ads, 1))


AdsPage.__annotations__['ads'] = tuple[AdvertisingResourceMetadata, ...] | None
AdsPage.__dataclass_fields__['ads'].type = tuple[AdvertisingResourceMetadata, ...] | None
setattr(AdsPage, '__module__', 'dex_connectors.tiktok.models')
