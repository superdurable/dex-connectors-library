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


# GetCustomersByEmailInput identifies an exact non-secret customer email address.
@dataclass(frozen=True, slots=True)
class GetCustomersByEmailInput:
    # Email is the complete email address shown on the Customer.io People page.
    email: str = ''


setattr(GetCustomersByEmailInput, '__module__', 'dex_connectors.customerio.models')


# CustomerLookupPage contains Customer.io profile IDs matching an email.
@dataclass(frozen=True, slots=True)
class CustomerLookupPage:
    # Email is the address supplied to Customer.io.
    email: str = ''
    # CustomerIDs are the matching cio_id values in provider order.
    customer_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'customerIDs'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'customer_ids', _replace_nil_slices(self.customer_ids, 1))


CustomerLookupPage.__annotations__['customer_ids'] = tuple[str, ...] | None
CustomerLookupPage.__dataclass_fields__['customer_ids'].type = tuple[str, ...] | None
setattr(CustomerLookupPage, '__module__', 'dex_connectors.customerio.models')


# GetCampaignInput identifies an automation by its positive ID.
@dataclass(frozen=True, slots=True)
class GetCampaignInput:
    # CampaignID is the integer shown in the automation URL.
    campaign_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'campaignId'})


setattr(GetCampaignInput, '__module__', 'dex_connectors.customerio.models')


# CampaignSummary contains the stable public identity and status of one automation.
@dataclass(frozen=True, slots=True)
class CampaignSummary:
    # ID is the Customer.io campaign ID.
    id: int = 0
    # Name is the automation name.
    name: str = ''
    # Active indicates that the automation is enabled.
    active: bool = False
    # State is the provider's automation lifecycle state.
    state: str = ''


setattr(CampaignSummary, '__module__', 'dex_connectors.customerio.models')


# ListCampaignsInput requests the workspace's automations.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    pass


setattr(ListCampaignsInput, '__module__', 'dex_connectors.customerio.models')


# CampaignsPage contains all automations returned by the App API.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    # Campaigns are the returned automations in provider order.
    campaigns: tuple[CampaignSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[CampaignSummary, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[CampaignSummary, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.customerio.models')


# GetCampaignMetricsInput selects a UTC metrics window and increment.
@dataclass(frozen=True, slots=True)
class GetCampaignMetricsInput:
    # CampaignID is the positive automation ID.
    campaign_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'campaignId'})
    # StartUnix is the inclusive UTC start time in Unix seconds.
    start_unix: int = _dataclass_field(default=0, metadata={'dex_json_name': 'startUnix'})
    # EndUnix is the UTC end time in Unix seconds.
    end_unix: int = _dataclass_field(default=0, metadata={'dex_json_name': 'endUnix'})
    # Resolution is hours, days, weeks, or months.
    resolution: str = ''


setattr(GetCampaignMetricsInput, '__module__', 'dex_connectors.customerio.models')


# CampaignMetrics contains the provider's numeric series for one campaign.
@dataclass(frozen=True, slots=True)
class CampaignMetrics:
    # CampaignID identifies the requested automation.
    campaign_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'campaignId'})
    # Series maps provider metric names to counts in the requested increments.
    series: dict[str, tuple[int, ...]] | None = None


setattr(CampaignMetrics, '__module__', 'dex_connectors.customerio.models')
