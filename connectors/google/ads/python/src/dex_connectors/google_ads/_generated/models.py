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


# ListAccessibleCustomersInput bounds how many account names enter Flow state.
@dataclass(frozen=True, slots=True)
class ListAccessibleCustomersInput:
    # MaxCustomers accepts 1 through 10000 names; zero uses 1000.
    max_customers: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxCustomers', 'dex_json_omit_default': True})


setattr(ListAccessibleCustomersInput, '__module__', 'dex_connectors.google_ads.models')


# AccessibleCustomers contains the customer resource names returned by Google Ads.
@dataclass(frozen=True, slots=True)
class AccessibleCustomers:
    # ResourceNames contain IDs in the form customers/{customer-id}.
    resource_names: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'resourceNames'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'resource_names', _replace_nil_slices(self.resource_names, 1))


AccessibleCustomers.__annotations__['resource_names'] = tuple[str, ...] | None
AccessibleCustomers.__dataclass_fields__['resource_names'].type = tuple[str, ...] | None
setattr(AccessibleCustomers, '__module__', 'dex_connectors.google_ads.models')


# ListCampaignsInput selects an Ads account and optional filters.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # CustomerID is the unhyphenated numeric client account ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ManagerCustomerID is the unhyphenated manager ID when accessing a client account; blank omits the header.
    manager_customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'managerCustomerId', 'dex_json_omit_default': True})
    # Status optionally limits campaigns to ENABLED, PAUSED, or REMOVED.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DateRange optionally limits metrics to TODAY, YESTERDAY, LAST_7_DAYS, LAST_30_DAYS, THIS_MONTH, or LAST_MONTH.
    date_range: str = _dataclass_field(default='', metadata={'dex_json_name': 'dateRange', 'dex_json_omit_default': True})
    # PageToken is the previous result's nextPageToken; blank starts at the first page.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.google_ads.models')


# Campaign is a Google Ads campaign summary.
@dataclass(frozen=True, slots=True)
class Campaign:
    # ResourceName is customers/{customer}/campaigns/{campaign}.
    resource_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'resourceName'})
    # ID is the provider campaign ID.
    id: str = ''
    # Name is the campaign display name.
    name: str = ''
    # Status is ENABLED, PAUSED, or REMOVED.
    status: str = ''
    # AdvertisingChannelType is the campaign's channel.
    advertising_channel_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'advertisingChannelType', 'dex_json_omit_default': True})
    # CampaignBudget is the associated budget resource name.
    campaign_budget: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignBudget', 'dex_json_omit_default': True})


setattr(Campaign, '__module__', 'dex_connectors.google_ads.models')


# CampaignMetrics contains all-time or selected-period campaign totals.
@dataclass(frozen=True, slots=True)
class CampaignMetrics:
    # Impressions is the number of ad impressions.
    impressions: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Clicks is the number of ad clicks.
    clicks: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # CostMicros is spend in millionths of the account currency.
    cost_micros: str = _dataclass_field(default='', metadata={'dex_json_name': 'costMicros', 'dex_json_omit_default': True})


setattr(CampaignMetrics, '__module__', 'dex_connectors.google_ads.models')


# CampaignRow combines one campaign with performance totals.
@dataclass(frozen=True, slots=True)
class CampaignRow:
    # Campaign is the selected campaign.
    campaign: Campaign = _dataclass_field(default_factory=Campaign)
    # Metrics contains selected totals.
    metrics: CampaignMetrics = _dataclass_field(default_factory=CampaignMetrics)


setattr(CampaignRow, '__module__', 'dex_connectors.google_ads.models')


# CampaignPage contains one page of campaign search results.
@dataclass(frozen=True, slots=True)
class CampaignPage:
    # Rows are returned campaigns.
    rows: tuple[CampaignRow, ...] = ()
    # NextPageToken requests the next page; blank means no more pages.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rows', _replace_nil_slices(self.rows, 1))


CampaignPage.__annotations__['rows'] = tuple[CampaignRow, ...] | None
CampaignPage.__dataclass_fields__['rows'].type = tuple[CampaignRow, ...] | None
setattr(CampaignPage, '__module__', 'dex_connectors.google_ads.models')


# GetCampaignInput selects one campaign by customer and campaign IDs.
@dataclass(frozen=True, slots=True)
class GetCampaignInput:
    # CustomerID is the unhyphenated numeric client account ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ManagerCustomerID is the unhyphenated manager ID when needed; blank omits the header.
    manager_customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'managerCustomerId', 'dex_json_omit_default': True})
    # CampaignID is the numeric campaign ID shown in Google Ads.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(GetCampaignInput, '__module__', 'dex_connectors.google_ads.models')


# CreateCampaignInput creates a paused Search campaign using an existing budget.
@dataclass(frozen=True, slots=True)
class CreateCampaignInput:
    # CustomerID is the unhyphenated numeric client account ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ManagerCustomerID is the unhyphenated manager ID when needed; blank omits the header.
    manager_customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'managerCustomerId', 'dex_json_omit_default': True})
    # Name is a nonblank campaign name, at most 255 characters.
    name: str = ''
    # CampaignBudget is an existing customers/{customer}/campaignBudgets/{budget} resource name.
    campaign_budget: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignBudget'})
    # ContainsEUPoliticalAdvertising is DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING or CONTAINS_EU_POLITICAL_ADVERTISING.
    contains_eu_political_advertising: str = _dataclass_field(default='', metadata={'dex_json_name': 'containsEuPoliticalAdvertising'})


setattr(CreateCampaignInput, '__module__', 'dex_connectors.google_ads.models')


# CampaignMutationResult identifies the campaign changed by a mutate call.
@dataclass(frozen=True, slots=True)
class CampaignMutationResult:
    # ResourceName is customers/{customer}/campaigns/{campaign}.
    resource_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'resourceName'})


setattr(CampaignMutationResult, '__module__', 'dex_connectors.google_ads.models')


# UpdateCampaignStatusInput sets an absolute serving status.
@dataclass(frozen=True, slots=True)
class UpdateCampaignStatusInput:
    # CustomerID is the unhyphenated numeric client account ID.
    customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'customerId'})
    # ManagerCustomerID is the unhyphenated manager ID when needed; blank omits the header.
    manager_customer_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'managerCustomerId', 'dex_json_omit_default': True})
    # CampaignID is the numeric campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Status is ENABLED or PAUSED; ENABLED can begin spending the linked budget.
    status: str = ''


setattr(UpdateCampaignStatusInput, '__module__', 'dex_connectors.google_ads.models')
