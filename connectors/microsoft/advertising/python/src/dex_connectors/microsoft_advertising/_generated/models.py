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


# ListAdsInput identifies the owning ad group.
@dataclass(frozen=True, slots=True)
class ListAdsInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})


setattr(ListAdsInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdSummary identifies one responsive search ad.
@dataclass(frozen=True, slots=True)
class AdSummary:
    # ID is the numeric provider ad ID.
    id: str = ''
    # Status is the provider serving status.
    status: str = ''
    # FinalURL is the first landing page URL.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})


setattr(AdSummary, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdsPage contains the responsive search ads in one ad group.
@dataclass(frozen=True, slots=True)
class AdsPage:
    # Ads are the ads returned by the provider.
    ads: tuple[AdSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ads', _replace_nil_slices(self.ads, 1))


AdsPage.__annotations__['ads'] = tuple[AdSummary, ...] | None
AdsPage.__dataclass_fields__['ads'].type = tuple[AdSummary, ...] | None
setattr(AdsPage, '__module__', 'dex_connectors.microsoft_advertising.models')


# GetAdInput identifies one ad in an ad group.
@dataclass(frozen=True, slots=True)
class GetAdInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # AdID is the numeric provider ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})


setattr(GetAdInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CreateResponsiveSearchAdInput contains the copy for one paused search ad.
@dataclass(frozen=True, slots=True)
class CreateResponsiveSearchAdInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # FinalURL is an HTTP or HTTPS landing page URL.
    final_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'finalUrl'})
    # Headlines contains 3 to 15 distinct headline texts.
    headlines: tuple[str, ...] = ()
    # Descriptions contains 2 to 4 distinct description texts.
    descriptions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'headlines', _replace_nil_slices(self.headlines, 1))
        object.__setattr__(self, 'descriptions', _replace_nil_slices(self.descriptions, 1))


CreateResponsiveSearchAdInput.__annotations__['headlines'] = tuple[str, ...] | None
CreateResponsiveSearchAdInput.__dataclass_fields__['headlines'].type = tuple[str, ...] | None
CreateResponsiveSearchAdInput.__annotations__['descriptions'] = tuple[str, ...] | None
CreateResponsiveSearchAdInput.__dataclass_fields__['descriptions'].type = tuple[str, ...] | None
setattr(CreateResponsiveSearchAdInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdMutationResult identifies the affected ad.
@dataclass(frozen=True, slots=True)
class AdMutationResult:
    # AdID is the numeric provider ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})


setattr(AdMutationResult, '__module__', 'dex_connectors.microsoft_advertising.models')


# UpdateAdInput replaces an ad's serving status.
@dataclass(frozen=True, slots=True)
class UpdateAdInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # AdID is the numeric provider ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})
    # Status is Active or Paused.
    status: str = ''


setattr(UpdateAdInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# DeleteAdInput identifies one ad to remove.
@dataclass(frozen=True, slots=True)
class DeleteAdInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # AdID is the numeric provider ad ID.
    ad_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adId'})


setattr(DeleteAdInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# ListKeywordsInput identifies the owning ad group.
@dataclass(frozen=True, slots=True)
class ListKeywordsInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})


setattr(ListKeywordsInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# KeywordSummary contains fields used to identify one search keyword.
@dataclass(frozen=True, slots=True)
class KeywordSummary:
    # ID is the numeric keyword ID.
    id: str = ''
    # Text is the search phrase.
    text: str = ''
    # MatchType is Broad, Phrase, or Exact.
    match_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'matchType'})
    # Status is Active or Paused.
    status: str = ''


setattr(KeywordSummary, '__module__', 'dex_connectors.microsoft_advertising.models')


# KeywordsPage contains the keywords in one ad group.
@dataclass(frozen=True, slots=True)
class KeywordsPage:
    # Keywords are the returned IDs, phrases, match types, and statuses.
    keywords: tuple[KeywordSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'keywords', _replace_nil_slices(self.keywords, 1))


KeywordsPage.__annotations__['keywords'] = tuple[KeywordSummary, ...] | None
KeywordsPage.__dataclass_fields__['keywords'].type = tuple[KeywordSummary, ...] | None
setattr(KeywordsPage, '__module__', 'dex_connectors.microsoft_advertising.models')


# GetKeywordInput identifies one keyword in an ad group.
@dataclass(frozen=True, slots=True)
class GetKeywordInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # KeywordID is the numeric keyword ID.
    keyword_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'keywordId'})


setattr(GetKeywordInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CreateKeywordInput defines a paused search keyword.
@dataclass(frozen=True, slots=True)
class CreateKeywordInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # Text is the phrase with at most 100 characters.
    text: str = ''
    # MatchType is Broad, Phrase, or Exact.
    match_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'matchType'})
    # Bid optionally overrides the inherited CPC bid in account currency.
    bid: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(CreateKeywordInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# KeywordMutationResult identifies the keyword affected by a write.
@dataclass(frozen=True, slots=True)
class KeywordMutationResult:
    # KeywordID is the numeric provider keyword ID.
    keyword_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'keywordId'})


setattr(KeywordMutationResult, '__module__', 'dex_connectors.microsoft_advertising.models')


# UpdateKeywordInput changes a keyword's status or CPC bid.
@dataclass(frozen=True, slots=True)
class UpdateKeywordInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # KeywordID is the numeric keyword ID.
    keyword_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'keywordId'})
    # Status changes serving to Active or Paused when nonblank.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Bid replaces the CPC bid in account currency when supplied.
    bid: float | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateKeywordInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# DeleteKeywordInput identifies a keyword to remove.
@dataclass(frozen=True, slots=True)
class DeleteKeywordInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # KeywordID is the numeric keyword ID.
    keyword_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'keywordId'})


setattr(DeleteKeywordInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# ListAdGroupsInput identifies one campaign.
@dataclass(frozen=True, slots=True)
class ListAdGroupsInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the owning campaign's numeric ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(ListAdGroupsInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdGroupSummary contains the ad group fields used by Flows.
@dataclass(frozen=True, slots=True)
class AdGroupSummary:
    # ID is the provider's numeric ad group identifier.
    id: str = ''
    # Name is the display name within the campaign.
    name: str = ''
    # Status is Active or Paused.
    status: str = ''


setattr(AdGroupSummary, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdGroupsPage contains the ad groups in one campaign.
@dataclass(frozen=True, slots=True)
class AdGroupsPage:
    # AdGroups are the returned identities and statuses.
    ad_groups: tuple[AdGroupSummary, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'adGroups'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'ad_groups', _replace_nil_slices(self.ad_groups, 1))


AdGroupsPage.__annotations__['ad_groups'] = tuple[AdGroupSummary, ...] | None
AdGroupsPage.__dataclass_fields__['ad_groups'].type = tuple[AdGroupSummary, ...] | None
setattr(AdGroupsPage, '__module__', 'dex_connectors.microsoft_advertising.models')


# GetAdGroupInput identifies one ad group in a campaign.
@dataclass(frozen=True, slots=True)
class GetAdGroupInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the owning campaign's numeric ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})


setattr(GetAdGroupInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CreateAdGroupInput names one paused ad group.
@dataclass(frozen=True, slots=True)
class CreateAdGroupInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the owning campaign's numeric ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Name is unique within the campaign and at most 256 characters.
    name: str = ''


setattr(CreateAdGroupInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# AdGroupMutationResult identifies the affected ad group.
@dataclass(frozen=True, slots=True)
class AdGroupMutationResult:
    # AdGroupID is the provider's numeric ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})


setattr(AdGroupMutationResult, '__module__', 'dex_connectors.microsoft_advertising.models')


# UpdateAdGroupInput replaces the supplied ad group fields.
@dataclass(frozen=True, slots=True)
class UpdateAdGroupInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the owning campaign's numeric ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})
    # Name replaces the name when nonblank.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status replaces the status when Active or Paused.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UpdateAdGroupInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# DeleteAdGroupInput identifies an ad group to remove.
@dataclass(frozen=True, slots=True)
class DeleteAdGroupInput:
    # AccountID is the numeric aid in Microsoft Advertising.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the owning campaign's numeric ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # AdGroupID is the numeric ad group ID.
    ad_group_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'adGroupId'})


setattr(DeleteAdGroupInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# GetCampaignInput identifies one campaign in an advertising account.
@dataclass(frozen=True, slots=True)
class GetCampaignInput:
    # AccountID is the numeric aid in the signed-in Campaigns URL.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the numeric campaign ID shown in Microsoft Advertising.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(GetCampaignInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CampaignSummary contains public campaign fields selected for a Flow.
@dataclass(frozen=True, slots=True)
class CampaignSummary:
    # ID is the stable Microsoft Advertising campaign ID.
    id: str = ''
    # Name is the campaign's display name.
    name: str = ''
    # CampaignType is the provider campaign type.
    campaign_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignType'})
    # Status is the campaign's provider status.
    status: str = ''


setattr(CampaignSummary, '__module__', 'dex_connectors.microsoft_advertising.models')


# CreateCampaignInput supplies the required settings for a paused search campaign.
@dataclass(frozen=True, slots=True)
class CreateCampaignInput:
    # AccountID is the numeric aid in the signed-in Campaigns URL.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Name is unique among active and paused campaigns and has at most 128 characters.
    name: str = ''
    # DailyBudget is the positive amount in the account's billing currency.
    daily_budget: float = _dataclass_field(default=0.0, metadata={'dex_json_name': 'dailyBudget'})
    # TimeZone is a Microsoft Advertising time-zone value for the account's market.
    time_zone: str = _dataclass_field(default='', metadata={'dex_json_name': 'timeZone'})


setattr(CreateCampaignInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CampaignMutationResult identifies the campaign affected by a write.
@dataclass(frozen=True, slots=True)
class CampaignMutationResult:
    # CampaignID is the numeric Microsoft Advertising campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(CampaignMutationResult, '__module__', 'dex_connectors.microsoft_advertising.models')


# UpdateCampaignInput sets specified mutable campaign fields.
@dataclass(frozen=True, slots=True)
class UpdateCampaignInput:
    # AccountID is the numeric aid in the signed-in Campaigns URL.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the numeric campaign ID shown in Microsoft Advertising.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Name replaces the campaign name when nonempty.
    name: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Status replaces the status when Active or Paused; blank leaves it unchanged.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # DailyBudget replaces the positive amount in account currency when set.
    daily_budget: float | None = _dataclass_field(default=None, metadata={'dex_json_name': 'dailyBudget', 'dex_json_omit_default': True})


setattr(UpdateCampaignInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# DeleteCampaignInput identifies the campaign to delete.
@dataclass(frozen=True, slots=True)
class DeleteCampaignInput:
    # AccountID is the numeric aid in the signed-in Campaigns URL.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the numeric campaign ID shown in Microsoft Advertising.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(DeleteCampaignInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# ListCampaignsInput identifies the Microsoft Advertising account to query.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # AccountID is the numeric aid in the signed-in Campaigns URL.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.microsoft_advertising.models')


# CampaignsPage is the bounded campaign list returned for one account.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    # Campaigns contains the returned campaigns, which may be empty.
    campaigns: tuple[CampaignSummary, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[CampaignSummary, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[CampaignSummary, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.microsoft_advertising.models')
