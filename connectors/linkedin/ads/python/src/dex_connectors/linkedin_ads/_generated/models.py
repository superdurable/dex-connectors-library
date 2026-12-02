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


# ListAdAccountsInput selects a cursor-based page of LinkedIn ad accounts.
@dataclass(frozen=True, slots=True)
class ListAdAccountsInput:
    # PageSize accepts 1 through 1000 accounts; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # PageToken is the opaque cursor from a previous page; blank starts at the beginning.
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListAdAccountsInput, '__module__', 'dex_connectors.linkedin_ads.models')


# AdAccount contains a stable LinkedIn ad account identifier and name.
@dataclass(frozen=True, slots=True)
class AdAccount:
    # ID is the decimal account ID returned by LinkedIn.
    id: str = ''
    # Name is the account's display name.
    name: str = ''


setattr(AdAccount, '__module__', 'dex_connectors.linkedin_ads.models')


# AdAccountsPage contains one bounded page and its next cursor.
@dataclass(frozen=True, slots=True)
class AdAccountsPage:
    # Accounts are the visible account identities.
    accounts: tuple[AdAccount, ...] = ()
    # NextPageToken is blank when LinkedIn reported no further page.
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AdAccountsPage.__annotations__['accounts'] = tuple[AdAccount, ...] | None
AdAccountsPage.__dataclass_fields__['accounts'].type = tuple[AdAccount, ...] | None
setattr(AdAccountsPage, '__module__', 'dex_connectors.linkedin_ads.models')


# ListCampaignGroupsInput selects campaign groups in one account and status.
@dataclass(frozen=True, slots=True)
class ListCampaignGroupsInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    status: str = ''
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListCampaignGroupsInput, '__module__', 'dex_connectors.linkedin_ads.models')


# CampaignGroup identifies a LinkedIn campaign group and its current status.
@dataclass(frozen=True, slots=True)
class CampaignGroup:
    id: str = ''
    name: str = ''
    status: str = ''


setattr(CampaignGroup, '__module__', 'dex_connectors.linkedin_ads.models')


# CampaignGroupsPage contains one matching group page and continuation cursor.
@dataclass(frozen=True, slots=True)
class CampaignGroupsPage:
    groups: tuple[CampaignGroup, ...] = ()
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'groups', _replace_nil_slices(self.groups, 1))


CampaignGroupsPage.__annotations__['groups'] = tuple[CampaignGroup, ...] | None
CampaignGroupsPage.__dataclass_fields__['groups'].type = tuple[CampaignGroup, ...] | None
setattr(CampaignGroupsPage, '__module__', 'dex_connectors.linkedin_ads.models')


# ListCampaignsInput selects campaigns in one account and status.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    status: str = ''
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.linkedin_ads.models')


# Campaign identifies a LinkedIn campaign and its current status.
@dataclass(frozen=True, slots=True)
class Campaign:
    id: str = ''
    name: str = ''
    status: str = ''


setattr(Campaign, '__module__', 'dex_connectors.linkedin_ads.models')


# CampaignsPage contains one matching campaign page and continuation cursor.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    campaigns: tuple[Campaign, ...] = ()
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[Campaign, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[Campaign, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.linkedin_ads.models')


# ListCreativesInput selects creatives for one campaign in an account.
@dataclass(frozen=True, slots=True)
class ListCreativesInput:
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'pageToken', 'dex_json_omit_default': True})


setattr(ListCreativesInput, '__module__', 'dex_connectors.linkedin_ads.models')


# Creative identifies a LinkedIn creative and its campaign and status.
@dataclass(frozen=True, slots=True)
class Creative:
    id: str = ''
    campaign: str = ''
    intended_status: str = _dataclass_field(default='', metadata={'dex_json_name': 'intendedStatus'})


setattr(Creative, '__module__', 'dex_connectors.linkedin_ads.models')


# CreativesPage contains one matching creative page and continuation cursor.
@dataclass(frozen=True, slots=True)
class CreativesPage:
    creatives: tuple[Creative, ...] = ()
    next_page_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextPageToken'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'creatives', _replace_nil_slices(self.creatives, 1))


CreativesPage.__annotations__['creatives'] = tuple[Creative, ...] | None
CreativesPage.__dataclass_fields__['creatives'].type = tuple[Creative, ...] | None
setattr(CreativesPage, '__module__', 'dex_connectors.linkedin_ads.models')


# GetAdAccountInput identifies one Advertising account.
@dataclass(frozen=True, slots=True)
class GetAdAccountInput:
    # ID is the decimal account ID from listAdAccounts.
    id: str = ''


setattr(GetAdAccountInput, '__module__', 'dex_connectors.linkedin_ads.models')


# GetCampaignGroupInput identifies one campaign group in an account.
@dataclass(frozen=True, slots=True)
class GetCampaignGroupInput:
    # AccountID is the decimal Advertising account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # GroupID is the decimal campaign group ID.
    group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'groupId'})


setattr(GetCampaignGroupInput, '__module__', 'dex_connectors.linkedin_ads.models')


# GetCampaignInput identifies one campaign in an account.
@dataclass(frozen=True, slots=True)
class GetCampaignInput:
    # AccountID is the decimal Advertising account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the decimal campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(GetCampaignInput, '__module__', 'dex_connectors.linkedin_ads.models')


# GetCreativeInput identifies one creative in an account.
@dataclass(frozen=True, slots=True)
class GetCreativeInput:
    # AccountID is the decimal Advertising account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CreativeURN is the full sponsoredCreative URN from listCreatives.
    creative_urn: str = _dataclass_field(default='', metadata={'dex_json_name': 'creativeUrn'})


setattr(GetCreativeInput, '__module__', 'dex_connectors.linkedin_ads.models')
