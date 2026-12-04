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


# ListCampaignsInput selects draft, scheduled, or sent campaigns for a client.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # ClientID is returned by ListClients.
    client_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'clientId'})
    # Status is draft, scheduled, or sent; blank uses draft.
    status: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageNumber is one-based for sent campaigns; zero uses the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 to 1000 for sent campaigns; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListCampaignsInput, '__module__', 'dex_connectors.campaignmonitor.models')


# CampaignProfile identifies a campaign without sender addresses or content.
@dataclass(frozen=True, slots=True)
class CampaignProfile:
    # ID is the opaque campaign ID.
    id: str = ''
    # Name is the campaign's internal name.
    name: str = ''
    # Subject is the email subject.
    subject: str = ''
    # Status is draft, scheduled, or sent.
    status: str = ''


setattr(CampaignProfile, '__module__', 'dex_connectors.campaignmonitor.models')


# CampaignsPage contains campaigns and pagination counts.
@dataclass(frozen=True, slots=True)
class CampaignsPage:
    # Campaigns are the selected campaign identities.
    campaigns: tuple[CampaignProfile, ...] = ()
    # PageNumber is the returned page number.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    # PageSize is the returned page size.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize'})
    # TotalRecords is the count across all pages.
    total_records: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalRecords'})
    # NumberOfPages is the available page count.
    number_of_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'numberOfPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsPage.__annotations__['campaigns'] = tuple[CampaignProfile, ...] | None
CampaignsPage.__dataclass_fields__['campaigns'].type = tuple[CampaignProfile, ...] | None
setattr(CampaignsPage, '__module__', 'dex_connectors.campaignmonitor.models')


# GetCampaignSummaryInput selects one sent campaign.
@dataclass(frozen=True, slots=True)
class GetCampaignSummaryInput:
    # CampaignID is returned by ListCampaigns or CreateDraftCampaign.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(GetCampaignSummaryInput, '__module__', 'dex_connectors.campaignmonitor.models')


# CampaignSummary contains aggregate sent campaign metrics.
@dataclass(frozen=True, slots=True)
class CampaignSummary:
    # Name is the campaign's internal name.
    name: str = ''
    # Recipients is the provider recipient count.
    recipients: int = 0
    # TotalOpened is the total opens reported by the provider.
    total_opened: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalOpened'})
    # Clicks is the total clicks reported by the provider.
    clicks: int = 0
    # Unsubscribed is the number of unsubscribes.
    unsubscribed: int = 0


setattr(CampaignSummary, '__module__', 'dex_connectors.campaignmonitor.models')


# CreateDraftCampaignInput creates a draft from hosted HTML content.
@dataclass(frozen=True, slots=True)
class CreateDraftCampaignInput:
    # ClientID is returned by ListClients.
    client_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'clientId'})
    # Name is unique among the client's campaigns.
    name: str = ''
    # Subject is the nonempty email subject.
    subject: str = ''
    # FromName is the sender's display name.
    from_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromName'})
    # FromEmail is a complete sender email address.
    from_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'fromEmail'})
    # ReplyTo is a complete reply-to email address.
    reply_to: str = _dataclass_field(default='', metadata={'dex_json_name': 'replyTo'})
    # HTMLURL is an HTTPS URL for Campaign Monitor to import email HTML.
    html_url: str = _dataclass_field(default='', metadata={'dex_json_name': 'htmlUrl'})
    # ListIDs are recipient list IDs.
    list_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'listIds', 'dex_json_omit_default': True})
    # SegmentIDs are recipient segment IDs.
    segment_ids: tuple[str, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'segmentIds', 'dex_json_omit_default': True})
    # InlineCSS overrides the provider's default when nonnil.
    inline_css: bool | None = _dataclass_field(default=None, metadata={'dex_json_name': 'inlineCss', 'dex_json_omit_default': True})


setattr(CreateDraftCampaignInput, '__module__', 'dex_connectors.campaignmonitor.models')


# CampaignIdentity identifies the campaign changed by a Mutation.
@dataclass(frozen=True, slots=True)
class CampaignIdentity:
    # ID is the opaque campaign ID.
    id: str = ''
    # Name is known for draft creation; blank for send or deletion.
    name: str = ''


setattr(CampaignIdentity, '__module__', 'dex_connectors.campaignmonitor.models')


# SendCampaignInput sends one draft campaign immediately.
@dataclass(frozen=True, slots=True)
class SendCampaignInput:
    # ClientID owns the campaign and enables read-back after an unknown send.
    client_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'clientId'})
    # CampaignID is returned by CreateDraftCampaign or ListCampaigns.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # ConfirmationEmail receives the provider's send confirmation.
    confirmation_email: str = _dataclass_field(default='', metadata={'dex_json_name': 'confirmationEmail'})
    # SendDate is YYYY-MM-DD HH:MM in the client's timezone; blank sends immediately.
    send_date: str = _dataclass_field(default='', metadata={'dex_json_name': 'sendDate', 'dex_json_omit_default': True})


setattr(SendCampaignInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SendCampaignPreviewInput sends a draft preview to up to five addresses.
@dataclass(frozen=True, slots=True)
class SendCampaignPreviewInput:
    # CampaignID is returned by CreateDraftCampaign or ListCampaigns.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # Recipients are one to five complete email addresses.
    recipients: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'recipients', _replace_nil_slices(self.recipients, 1))


SendCampaignPreviewInput.__annotations__['recipients'] = tuple[str, ...] | None
SendCampaignPreviewInput.__dataclass_fields__['recipients'].type = tuple[str, ...] | None
setattr(SendCampaignPreviewInput, '__module__', 'dex_connectors.campaignmonitor.models')


# UnscheduleCampaignInput selects a scheduled campaign to move to drafts.
@dataclass(frozen=True, slots=True)
class UnscheduleCampaignInput:
    # CampaignID is returned by ListCampaigns.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(UnscheduleCampaignInput, '__module__', 'dex_connectors.campaignmonitor.models')


# DeleteCampaignInput selects one campaign for deletion.
@dataclass(frozen=True, slots=True)
class DeleteCampaignInput:
    # CampaignID is returned by ListCampaigns.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})


setattr(DeleteCampaignInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ListSegmentsInput selects one list's segments.
@dataclass(frozen=True, slots=True)
class ListSegmentsInput:
    # ListID is returned by ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(ListSegmentsInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SegmentIdentity identifies one segment and its owning list when known.
@dataclass(frozen=True, slots=True)
class SegmentIdentity:
    # ID is the opaque segment ID.
    id: str = ''
    # ListID is the owning list ID when known.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Title is the segment title when known.
    title: str = ''


setattr(SegmentIdentity, '__module__', 'dex_connectors.campaignmonitor.models')


# SegmentsList contains segment identities for one list.
@dataclass(frozen=True, slots=True)
class SegmentsList:
    # Segments are the visible segments in the list.
    segments: tuple[SegmentIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'segments', _replace_nil_slices(self.segments, 1))


SegmentsList.__annotations__['segments'] = tuple[SegmentIdentity, ...] | None
SegmentsList.__dataclass_fields__['segments'].type = tuple[SegmentIdentity, ...] | None
setattr(SegmentsList, '__module__', 'dex_connectors.campaignmonitor.models')


# GetSegmentInput selects one segment by ID.
@dataclass(frozen=True, slots=True)
class GetSegmentInput:
    # SegmentID is returned by ListSegments.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})


setattr(GetSegmentInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SegmentRule selects subscribers using a provider rule type and clause.
@dataclass(frozen=True, slots=True)
class SegmentRule:
    # RuleType is a provider-supported field such as EmailAddress.
    rule_type: str = _dataclass_field(default='', metadata={'dex_json_name': 'ruleType'})
    # Clause is a provider expression such as CONTAINS @example.com.
    clause: str = ''


setattr(SegmentRule, '__module__', 'dex_connectors.campaignmonitor.models')


# SegmentRuleGroup combines its rules according to Campaign Monitor semantics.
@dataclass(frozen=True, slots=True)
class SegmentRuleGroup:
    # Rules are nonempty provider rule expressions.
    rules: tuple[SegmentRule, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rules', _replace_nil_slices(self.rules, 1))


SegmentRuleGroup.__annotations__['rules'] = tuple[SegmentRule, ...] | None
SegmentRuleGroup.__dataclass_fields__['rules'].type = tuple[SegmentRule, ...] | None
setattr(SegmentRuleGroup, '__module__', 'dex_connectors.campaignmonitor.models')


# SegmentProfile contains a segment's identity, active count, and rules.
@dataclass(frozen=True, slots=True)
class SegmentProfile:
    # ID is the opaque segment ID.
    id: str = ''
    # ListID is the owning list ID.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Title is the segment name.
    title: str = ''
    # ActiveSubscribers is the current provider count.
    active_subscribers: int = _dataclass_field(default=0, metadata={'dex_json_name': 'activeSubscribers'})
    # RuleGroups are the provider's current rules.
    rule_groups: tuple[SegmentRuleGroup, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'ruleGroups'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'rule_groups', _replace_nil_slices(self.rule_groups, 1))


SegmentProfile.__annotations__['rule_groups'] = tuple[SegmentRuleGroup, ...] | None
SegmentProfile.__dataclass_fields__['rule_groups'].type = tuple[SegmentRuleGroup, ...] | None
setattr(SegmentProfile, '__module__', 'dex_connectors.campaignmonitor.models')


# CreateSegmentInput creates a segment on a subscriber list.
@dataclass(frozen=True, slots=True)
class CreateSegmentInput:
    # ListID is returned by ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Title is the nonempty segment title.
    title: str = ''
    # RuleGroups optionally constrain subscribers; nil creates a segment without rules.
    rule_groups: tuple[SegmentRuleGroup, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'ruleGroups', 'dex_json_omit_default': True})


setattr(CreateSegmentInput, '__module__', 'dex_connectors.campaignmonitor.models')


# UpdateSegmentInput replaces the title and optionally all rules.
@dataclass(frozen=True, slots=True)
class UpdateSegmentInput:
    # SegmentID is returned by ListSegments.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})
    # Title is the replacement segment title.
    title: str = ''
    # RuleGroups replaces all rules when nonnil; nil preserves existing rules.
    rule_groups: tuple[SegmentRuleGroup, ...] = _dataclass_field(default=(), metadata={'dex_json_name': 'ruleGroups', 'dex_json_omit_default': True})


setattr(UpdateSegmentInput, '__module__', 'dex_connectors.campaignmonitor.models')


# DeleteSegmentInput selects a segment for deletion.
@dataclass(frozen=True, slots=True)
class DeleteSegmentInput:
    # SegmentID is returned by ListSegments.
    segment_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'segmentId'})


setattr(DeleteSegmentInput, '__module__', 'dex_connectors.campaignmonitor.models')


# GetListInput selects one subscriber list by ID.
@dataclass(frozen=True, slots=True)
class GetListInput:
    # ListID is returned by ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(GetListInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ListProfile contains one list's basic settings.
@dataclass(frozen=True, slots=True)
class ListProfile:
    # ID is the opaque list ID.
    id: str = ''
    # Title is the list display name.
    title: str = ''
    # UnsubscribeSetting controls list-wide unsubscribe behavior.
    unsubscribe_setting: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribeSetting'})
    # ConfirmedOptIn reports whether subscriber confirmation is required.
    confirmed_opt_in: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'confirmedOptIn'})
    # UnsubscribePage is the configured unsubscribe landing page.
    unsubscribe_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribePage', 'dex_json_omit_default': True})
    # ConfirmationSuccessPage is the configured confirmation landing page.
    confirmation_success_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'confirmationSuccessPage', 'dex_json_omit_default': True})


setattr(ListProfile, '__module__', 'dex_connectors.campaignmonitor.models')


# CreateListInput contains the basic settings of a new list.
@dataclass(frozen=True, slots=True)
class CreateListInput:
    # ClientID is returned by ListClients.
    client_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'clientId'})
    # Title is unique among the client's lists.
    title: str = ''
    # UnsubscribeSetting is AllClientLists or OnlyThisList.
    unsubscribe_setting: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribeSetting'})
    # ConfirmedOptIn enables double opt-in.
    confirmed_opt_in: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'confirmedOptIn'})
    # UnsubscribePage is an optional HTTPS landing page.
    unsubscribe_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribePage', 'dex_json_omit_default': True})
    # ConfirmationSuccessPage is an optional HTTPS confirmation page.
    confirmation_success_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'confirmationSuccessPage', 'dex_json_omit_default': True})


setattr(CreateListInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ListIdentity identifies the list changed by a Mutation.
@dataclass(frozen=True, slots=True)
class ListIdentity:
    # ID is the opaque list ID.
    id: str = ''
    # Title is known for create and update operations; blank for deletion.
    title: str = ''


setattr(ListIdentity, '__module__', 'dex_connectors.campaignmonitor.models')


# UpdateListInput replaces one list's basic settings.
@dataclass(frozen=True, slots=True)
class UpdateListInput:
    # ListID is returned by ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Title is the new nonempty list title.
    title: str = ''
    # UnsubscribeSetting is AllClientLists or OnlyThisList.
    unsubscribe_setting: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribeSetting'})
    # ConfirmedOptIn enables double opt-in.
    confirmed_opt_in: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'confirmedOptIn'})
    # UnsubscribePage is an optional HTTPS landing page.
    unsubscribe_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'unsubscribePage', 'dex_json_omit_default': True})
    # ConfirmationSuccessPage is an optional HTTPS confirmation page.
    confirmation_success_page: str = _dataclass_field(default='', metadata={'dex_json_name': 'confirmationSuccessPage', 'dex_json_omit_default': True})


setattr(UpdateListInput, '__module__', 'dex_connectors.campaignmonitor.models')


# DeleteListInput selects a list for deletion.
@dataclass(frozen=True, slots=True)
class DeleteListInput:
    # ListID is returned by ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})


setattr(DeleteListInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ListSubscribersInput selects a page of subscribers in one list state.
@dataclass(frozen=True, slots=True)
class ListSubscribersInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # State is active, unconfirmed, unsubscribed, bounced, or deleted; blank uses active.
    state: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # PageNumber starts at 1; zero uses the first page.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber', 'dex_json_omit_default': True})
    # PageSize is 1 to 1000; zero uses 100.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})


setattr(ListSubscribersInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SubscriberProfile contains a subscriber's non-secret identity and state.
@dataclass(frozen=True, slots=True)
class SubscriberProfile:
    # Email is the subscriber's email address.
    email: str = ''
    # Name is the subscriber's display name.
    name: str = ''
    # State is the provider state, such as Active or Deleted.
    state: str = ''


setattr(SubscriberProfile, '__module__', 'dex_connectors.campaignmonitor.models')


# SubscribersPage contains one page and its pagination counts.
@dataclass(frozen=True, slots=True)
class SubscribersPage:
    # Subscribers are non-secret subscriber identities in this page.
    subscribers: tuple[SubscriberProfile, ...] = ()
    # PageNumber is the returned one-based page number.
    page_number: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageNumber'})
    # PageSize is the returned requested page size.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize'})
    # TotalRecords is the count across pages.
    total_records: int = _dataclass_field(default=0, metadata={'dex_json_name': 'totalRecords'})
    # NumberOfPages is the available page count.
    number_of_pages: int = _dataclass_field(default=0, metadata={'dex_json_name': 'numberOfPages'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'subscribers', _replace_nil_slices(self.subscribers, 1))


SubscribersPage.__annotations__['subscribers'] = tuple[SubscriberProfile, ...] | None
SubscribersPage.__dataclass_fields__['subscribers'].type = tuple[SubscriberProfile, ...] | None
setattr(SubscribersPage, '__module__', 'dex_connectors.campaignmonitor.models')


# ListSubscriberListsInput selects one client returned by ListClients.
@dataclass(frozen=True, slots=True)
class ListSubscriberListsInput:
    # ClientID is an opaque ID from ListClients; blank is invalid.
    client_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'clientId'})


setattr(ListSubscriberListsInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SubscriberListIdentity contains a list ID and display name.
@dataclass(frozen=True, slots=True)
class SubscriberListIdentity:
    # ID is the opaque list ID for subscriber operations.
    id: str = ''
    # Name is the provider's list name.
    name: str = ''


setattr(SubscriberListIdentity, '__module__', 'dex_connectors.campaignmonitor.models')


# SubscriberLists contains the lists owned by a client.
@dataclass(frozen=True, slots=True)
class SubscriberLists:
    # Lists contains all lists visible for the client.
    lists: tuple[SubscriberListIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'lists', _replace_nil_slices(self.lists, 1))


SubscriberLists.__annotations__['lists'] = tuple[SubscriberListIdentity, ...] | None
SubscriberLists.__dataclass_fields__['lists'].type = tuple[SubscriberListIdentity, ...] | None
setattr(SubscriberLists, '__module__', 'dex_connectors.campaignmonitor.models')


# GetSubscriberInput selects one subscriber in a list.
@dataclass(frozen=True, slots=True)
class GetSubscriberInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Email is the complete subscriber email address.
    email: str = ''


setattr(GetSubscriberInput, '__module__', 'dex_connectors.campaignmonitor.models')


# UpsertSubscriberInput adds or updates one email address on a list.
@dataclass(frozen=True, slots=True)
class UpsertSubscriberInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Email is the complete subscriber email address.
    email: str = ''
    # Name is the nonblank subscriber display name.
    name: str = ''


setattr(UpsertSubscriberInput, '__module__', 'dex_connectors.campaignmonitor.models')


# SubscriberIdentity identifies the email address changed by a Mutation.
@dataclass(frozen=True, slots=True)
class SubscriberIdentity:
    # Email is the subscriber email address used for the write.
    email: str = ''


setattr(SubscriberIdentity, '__module__', 'dex_connectors.campaignmonitor.models')


# UpdateSubscriberInput replaces an existing subscriber's name.
@dataclass(frozen=True, slots=True)
class UpdateSubscriberInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Email is the current complete subscriber email address.
    email: str = ''
    # Name replaces the subscriber's current display name.
    name: str = ''


setattr(UpdateSubscriberInput, '__module__', 'dex_connectors.campaignmonitor.models')


# DeleteSubscriberInput marks a subscriber deleted on one list.
@dataclass(frozen=True, slots=True)
class DeleteSubscriberInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Email is the complete subscriber email address.
    email: str = ''


setattr(DeleteSubscriberInput, '__module__', 'dex_connectors.campaignmonitor.models')


# UnsubscribeSubscriberInput removes one address from campaign delivery.
@dataclass(frozen=True, slots=True)
class UnsubscribeSubscriberInput:
    # ListID is an opaque ID from ListSubscriberLists.
    list_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'listId'})
    # Email is the complete subscriber email address.
    email: str = ''


setattr(UnsubscribeSubscriberInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ListClientsInput selects the account's accessible clients without filters.
@dataclass(frozen=True, slots=True)
class ListClientsInput:
    pass


setattr(ListClientsInput, '__module__', 'dex_connectors.campaignmonitor.models')


# ClientMetadata identifies one Campaign Monitor client without secrets.
@dataclass(frozen=True, slots=True)
class ClientMetadata:
    # ID is the provider's client identifier.
    id: str = ''
    # Name is the client display name.
    name: str = ''


setattr(ClientMetadata, '__module__', 'dex_connectors.campaignmonitor.models')


# ClientsList contains all returned client identities.
@dataclass(frozen=True, slots=True)
class ClientsList:
    # Clients is the account's accessible client list.
    clients: tuple[ClientMetadata, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'clients', _replace_nil_slices(self.clients, 1))


ClientsList.__annotations__['clients'] = tuple[ClientMetadata, ...] | None
ClientsList.__dataclass_fields__['clients'].type = tuple[ClientMetadata, ...] | None
setattr(ClientsList, '__module__', 'dex_connectors.campaignmonitor.models')
