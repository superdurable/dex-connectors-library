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


# ListCampaignsInput selects a page and optional status or sort order.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # AccountID is a numeric ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # Status is draft, active, paused, or blank for all.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Sort is created_at or name; blank uses Drip's default.
    sort: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Direction is asc or desc; blank uses Drip's default.
    direction: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.drip.models')


# CampaignMetadata contains a campaign's stable identity and lifecycle state.
@dataclass(frozen=True, slots=True)
class CampaignMetadata:
    # ID is Drip's campaign ID.
    id: str = ''
    # Name is the campaign's private display name.
    name: str = ''
    # Status is draft, active, or paused.
    status: str = ''


setattr(CampaignMetadata, '__module__', 'dex_connectors.drip.models')


# CampaignsPage is one page of email series campaigns.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    # Campaigns contains the page's metadata.
    campaigns: tuple[CampaignMetadata, ...] = ()
    # Page is the one-based returned page number.
    page: int = 0
    # TotalPages is the available number of pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the total number of campaigns.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[CampaignMetadata, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[CampaignMetadata, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.drip.models')


# CampaignIdentityInput identifies one email series campaign.
@dataclass(frozen=True, slots=True)
class CampaignIdentityInput:
    # AccountID is a numeric ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is the numeric ID returned by ListCampaigns.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(CampaignIdentityInput, '__module__', 'dex_connectors.drip.models')


# CampaignState confirms an absolute lifecycle state.
@dataclass(frozen=True, slots=True)
class CampaignState:
    # ID is the campaign ID.
    id: str = ''
    # Status is active or paused.
    status: str = ''


setattr(CampaignState, '__module__', 'dex_connectors.drip.models')


# ListCampaignSubscribersInput selects a campaign subscriber page.
@dataclass(frozen=True, slots=True)
class ListCampaignSubscribersInput:
    # AccountID is a numeric Drip account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is a numeric email series campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Status is active, unsubscribed, or removed; blank selects active.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Page is one-based; zero selects page one.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is 1–1000; zero selects Drip's default.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # Direction is asc or desc by creation time; blank uses Drip's default.
    direction: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListCampaignSubscribersInput, '__module__', 'dex_connectors.drip.models')


# SubscriberMetadata contains subscriber identity and status without custom fields.
@dataclass(frozen=True, slots=True)
class SubscriberMetadata:
    # ID is the stable Drip subscriber identifier.
    id: str = ''
    # Email is the subscriber email address.
    email: str = ''
    # FirstName is the given name when present.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName'})
    # LastName is the surname when present.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName'})
    # Status is the current subscriber status.
    status: str = ''


setattr(SubscriberMetadata, '__module__', 'dex_connectors.drip.models')


# SubscribersPage contains only identity and status from a Drip subscriber page.
@dataclass(frozen=True, slots=True)
class SubscribersPage:
    # Subscribers contains the page's subscriber metadata.
    subscribers: tuple[SubscriberMetadata, ...] = ()
    # Page is the one-based page returned by Drip.
    page: int = 0
    # TotalPages is the total number of pages reported by Drip.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the number of subscribers matching the filter.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscribers', _replace_nil_slices(self.subscribers, 1))


SubscribersPage.__annotations__['subscribers'] = tuple[SubscriberMetadata, ...] | None
SubscribersPage.__dataclass_fields__['subscribers'].type = tuple[SubscriberMetadata, ...] | None
setattr(SubscribersPage, '__module__', 'dex_connectors.drip.models')


# SubscriberIdentityInput selects one subscriber by ID or email.
@dataclass(frozen=True, slots=True)
class SubscriberIdentityInput:
    # AccountID is a numeric Drip account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # SubscriberIDOrEmail is the stable Drip ID or email address.
    subscriber_id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriberIdOrEmail'})


setattr(SubscriberIdentityInput, '__module__', 'dex_connectors.drip.models')


# CampaignSubscription reports one email series campaign membership.
@dataclass(frozen=True, slots=True)
class CampaignSubscription:
    # ID is the subscription ID.
    id: str = ''
    # CampaignID is the email series campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Status is active, unsubscribed, or removed.
    status: str = ''


setattr(CampaignSubscription, '__module__', 'dex_connectors.drip.models')


# CampaignSubscriptionsPage is one subscriber's campaign memberships.
@dataclass(frozen=True, slots=True)
class CampaignSubscriptionsPage:
    # Subscriptions contains the memberships returned by Drip.
    subscriptions: tuple[CampaignSubscription, ...] = ()
    # Page is the one-based returned page number.
    page: int = 0
    # TotalPages is the number of available pages.
    total_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalPages'})
    # TotalCount is the number of memberships.
    total_count: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalCount'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscriptions', _replace_nil_slices(self.subscriptions, 1))


CampaignSubscriptionsPage.__annotations__['subscriptions'] = tuple[CampaignSubscription, ...] | None
CampaignSubscriptionsPage.__dataclass_fields__['subscriptions'].type = tuple[CampaignSubscription, ...] | None
setattr(CampaignSubscriptionsPage, '__module__', 'dex_connectors.drip.models')


# SubscribeToCampaignInput subscribes one email address to an email series campaign.
@dataclass(frozen=True, slots=True)
class SubscribeToCampaignInput:
    # AccountID is a numeric Drip account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # CampaignID is a numeric email series campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Email is the subscriber's email address and read-back identity.
    email: str = ''


setattr(SubscribeToCampaignInput, '__module__', 'dex_connectors.drip.models')


# SubscriberCampaignIdentityInput selects one subscriber and campaign.
@dataclass(frozen=True, slots=True)
class SubscriberCampaignIdentityInput:
    # AccountID is a numeric Drip account ID.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # SubscriberIDOrEmail is the stable Drip ID or email address.
    subscriber_id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriberIdOrEmail'})
    # CampaignID is a numeric email series campaign ID.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(SubscriberCampaignIdentityInput, '__module__', 'dex_connectors.drip.models')


# ListAccountsInput selects accounts accessible to the connected Drip user.
@dataclass(frozen=True, slots=True)
class ListAccountsInput:
    pass


setattr(ListAccountsInput, '__module__', 'dex_connectors.drip.models')


# AccountMetadata identifies one Drip account without private settings.
@dataclass(frozen=True, slots=True)
class AccountMetadata:
    # ID is the stable Drip account identifier.
    id: str = ''
    # Name is the account display name.
    name: str = ''


setattr(AccountMetadata, '__module__', 'dex_connectors.drip.models')


# AccountsList contains accessible account identities.
@dataclass(frozen=True, slots=True)
class AccountsList:
    # Accounts contains only IDs and display names.
    accounts: tuple[AccountMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'accounts', _replace_nil_slices(self.accounts, 1))


AccountsList.__annotations__['accounts'] = tuple[AccountMetadata, ...] | None
AccountsList.__dataclass_fields__['accounts'].type = tuple[AccountMetadata, ...] | None
setattr(AccountsList, '__module__', 'dex_connectors.drip.models')


# GetSubscriberInput selects one subscriber by ID or email in an account.
@dataclass(frozen=True, slots=True)
class GetSubscriberInput:
    # AccountID is a numeric ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # SubscriberIDOrEmail is the Drip subscriber ID or email address.
    subscriber_id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriberIdOrEmail'})


setattr(GetSubscriberInput, '__module__', 'dex_connectors.drip.models')


# ListSubscribersInput selects a bounded Drip subscriber page.
@dataclass(frozen=True, slots=True)
class ListSubscribersInput:
    # AccountID is a numeric account ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Page is one-based; zero selects the first page.
    page: int = _dataclass_field(default=0, metadata={'dex_json_omit_default': True})
    # PerPage is the number of subscribers, from 1 to 1000; zero selects 100.
    per_page: int = _dataclass_field(default=0, metadata={'dex_json_name': 'perPage', 'dex_json_omit_default': True})
    # Status is all, active, unsubscribed, active_or_unsubscribed, or undeliverable; blank selects active.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListSubscribersInput, '__module__', 'dex_connectors.drip.models')


# UpsertSubscriberInput creates or updates a subscriber identified by email.
@dataclass(frozen=True, slots=True)
class UpsertSubscriberInput:
    # AccountID is a numeric account ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Email is the subscriber's email address and stable upsert identity.
    email: str = ''
    # FirstName replaces the first name when nonempty.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the last name when nonempty.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})


setattr(UpsertSubscriberInput, '__module__', 'dex_connectors.drip.models')


# DeleteSubscriberInput selects one subscriber for permanent deletion.
@dataclass(frozen=True, slots=True)
class DeleteSubscriberInput:
    # AccountID is a numeric account ID returned by ListAccounts.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # SubscriberIDOrEmail is the Drip subscriber ID or email address.
    subscriber_id_or_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'subscriberIdOrEmail'})


setattr(DeleteSubscriberInput, '__module__', 'dex_connectors.drip.models')


# DeletedSubscriber confirms that a subscriber is absent.
@dataclass(frozen=True, slots=True)
class DeletedSubscriber:
    # Deleted is true after Drip confirms deletion or absence.
    deleted: bool = False


setattr(DeletedSubscriber, '__module__', 'dex_connectors.drip.models')
