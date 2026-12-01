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


# ListMarketingObjectsInput selects one ad account collection and cursor page.
@dataclass(frozen=True, slots=True)
class ListMarketingObjectsInput:
    # AccountID is the numeric ad account ID from Meta Ads Manager, without act_.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Limit is the maximum objects in one page, from 1 to 500; zero uses Meta's default.
    limit: int = 0
    # After is the opaque cursor from a prior page; blank starts at the first page.
    after: str = ''


setattr(ListMarketingObjectsInput, '__module__', 'dex_connectors.meta_ads_insights.models')


# AdMetadata contains selected ad identity and delivery status fields.
@dataclass(frozen=True, slots=True)
class AdMetadata:
    # ID is the stable numeric Meta ad ID.
    id: str = ''
    # Name is the ad name displayed in Ads Manager.
    name: str = ''
    # Status is the configured ad status.
    status: str = ''
    # EffectiveStatus is the actual delivery status after parent and review effects.
    effective_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'effectiveStatus'})


setattr(AdMetadata, '__module__', 'dex_connectors.meta_ads_insights.models')


# MarketingObjectsPage contains one collection page and its next cursor.
@dataclass(frozen=True, slots=True)
class MarketingObjectsPage:
    # Objects are the ad, ad set, or campaign metadata in provider order.
    objects: tuple[AdMetadata, ...] = ()
    # NextCursor is blank when there is no next page.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'objects', _replace_nil_slices(self.objects, 1))


MarketingObjectsPage.__annotations__['objects'] = tuple[AdMetadata, ...] | None
MarketingObjectsPage.__dataclass_fields__['objects'].type = tuple[AdMetadata, ...] | None
setattr(MarketingObjectsPage, '__module__', 'dex_connectors.meta_ads_insights.models')


# GetInsightsInput selects one ad object's performance page.
@dataclass(frozen=True, slots=True)
class GetInsightsInput:
    # ObjectID is an ad account ID with act_ prefix, or a numeric campaign, ad set, or ad ID.
    object_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'objectId'})
    # DatePreset is a Meta date preset such as last_7d; blank uses the provider's reporting window.
    date_preset: str = _dataclass_field(default='', metadata={'dex_json_name': 'datePreset'})
    # Limit is the maximum rows in one page, from 1 to 500; zero uses Meta's default.
    limit: int = 0
    # After is a cursor from a prior InsightsPage; blank starts at the first page.
    after: str = ''


setattr(GetInsightsInput, '__module__', 'dex_connectors.meta_ads_insights.models')


# InsightMetrics contains the basic metrics and IDs in one Meta insights row.
@dataclass(frozen=True, slots=True)
class InsightMetrics:
    # AccountID is the advertising account's numeric ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is present for campaign and lower-level rows.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # AdSetID is present for ad set and ad rows.
    ad_set_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adSetId'})
    # AdID is present for ad rows.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})
    # DateStart is the reporting period's first date in YYYY-MM-DD format.
    date_start: str = _dataclass_field(default='', metadata={'dex_json_name': 'dateStart'})
    # DateStop is the reporting period's last date in YYYY-MM-DD format.
    date_stop: str = _dataclass_field(default='', metadata={'dex_json_name': 'dateStop'})
    # Impressions is Meta's decimal text count.
    impressions: str = ''
    # Clicks is Meta's decimal text count.
    clicks: str = ''
    # Spend is Meta's decimal text amount in the ad account currency.
    spend: str = ''


setattr(InsightMetrics, '__module__', 'dex_connectors.meta_ads_insights.models')


# InsightsPage holds one ordered page and a cursor for a following page.
@dataclass(frozen=True, slots=True)
class InsightsPage:
    # Rows are the metrics returned by Meta.
    rows: tuple[InsightMetrics, ...] = ()
    # NextCursor is blank when Meta returned no next-page link.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


InsightsPage.__annotations__['rows'] = tuple[InsightMetrics, ...] | None
InsightsPage.__dataclass_fields__['rows'].type = tuple[InsightMetrics, ...] | None
setattr(InsightsPage, '__module__', 'dex_connectors.meta_ads_insights.models')


# GetAdInput identifies one Meta Marketing API ad.
@dataclass(frozen=True, slots=True)
class GetAdInput:
    # AdID is the numeric ad ID from Ads Manager.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})


setattr(GetAdInput, '__module__', 'dex_connectors.meta_ads_insights.models')
