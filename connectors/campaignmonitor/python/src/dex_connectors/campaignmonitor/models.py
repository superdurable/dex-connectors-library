# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Go-derived Campaign Monitor input and output dataclasses."""

from dataclasses import dataclass, field

from ._generated.models import CampaignIdentity as CampaignIdentity
from ._generated.models import CampaignProfile as CampaignProfile
from ._generated.models import CampaignsPage as CampaignsPage
from ._generated.models import CampaignSummary as CampaignSummary
from ._generated.models import ClientMetadata as ClientMetadata
from ._generated.models import ClientsList as ClientsList
from ._generated.models import CreateListInput as CreateListInput
from ._generated.models import DeleteCampaignInput as DeleteCampaignInput
from ._generated.models import DeleteListInput as DeleteListInput
from ._generated.models import DeleteSegmentInput as DeleteSegmentInput
from ._generated.models import DeleteSubscriberInput as DeleteSubscriberInput
from ._generated.models import GetCampaignSummaryInput as GetCampaignSummaryInput
from ._generated.models import GetListInput as GetListInput
from ._generated.models import GetSegmentInput as GetSegmentInput
from ._generated.models import GetSubscriberInput as GetSubscriberInput
from ._generated.models import ListCampaignsInput as ListCampaignsInput
from ._generated.models import ListClientsInput as ListClientsInput
from ._generated.models import ListIdentity as ListIdentity
from ._generated.models import ListProfile as ListProfile
from ._generated.models import ListSegmentsInput as ListSegmentsInput
from ._generated.models import ListSubscriberListsInput as ListSubscriberListsInput
from ._generated.models import ListSubscribersInput as ListSubscribersInput
from ._generated.models import SegmentIdentity as SegmentIdentity
from ._generated.models import SegmentProfile as SegmentProfile
from ._generated.models import SegmentRule as SegmentRule
from ._generated.models import SegmentRuleGroup as SegmentRuleGroup
from ._generated.models import SegmentsList as SegmentsList
from ._generated.models import SendCampaignInput as SendCampaignInput
from ._generated.models import SendCampaignPreviewInput as SendCampaignPreviewInput
from ._generated.models import SubscriberIdentity as SubscriberIdentity
from ._generated.models import SubscriberListIdentity as SubscriberListIdentity
from ._generated.models import SubscriberLists as SubscriberLists
from ._generated.models import SubscriberProfile as SubscriberProfile
from ._generated.models import SubscribersPage as SubscribersPage
from ._generated.models import UnscheduleCampaignInput as UnscheduleCampaignInput
from ._generated.models import UnsubscribeSubscriberInput as UnsubscribeSubscriberInput
from ._generated.models import UpdateListInput as UpdateListInput
from ._generated.models import UpdateSubscriberInput as UpdateSubscriberInput
from ._generated.models import UpsertSubscriberInput as UpsertSubscriberInput


@dataclass(frozen=True, slots=True)
class CreateDraftCampaignInput:
    """Create a draft for the given lists or segments. None leaves a recipient group unspecified."""

    client_id: str = field(default="", metadata={"dex_json_name": "clientId"})
    name: str = ""
    subject: str = ""
    from_name: str = field(default="", metadata={"dex_json_name": "fromName"})
    from_email: str = field(default="", metadata={"dex_json_name": "fromEmail"})
    reply_to: str = field(default="", metadata={"dex_json_name": "replyTo"})
    html_url: str = field(default="", metadata={"dex_json_name": "htmlUrl"})
    list_ids: tuple[str, ...] | None = field(
        default=None, metadata={"dex_json_name": "listIds", "dex_json_omit_default": True}
    )
    segment_ids: tuple[str, ...] | None = field(
        default=None, metadata={"dex_json_name": "segmentIds", "dex_json_omit_default": True}
    )
    inline_css: bool | None = field(
        default=None, metadata={"dex_json_name": "inlineCss", "dex_json_omit_default": True}
    )


@dataclass(frozen=True, slots=True)
class CreateSegmentInput:
    """Create a segment with optional rule groups. None leaves the provider field absent."""

    list_id: str = field(default="", metadata={"dex_json_name": "listId"})
    title: str = ""
    rule_groups: tuple[SegmentRuleGroup, ...] | None = field(
        default=None, metadata={"dex_json_name": "ruleGroups", "dex_json_omit_default": True}
    )


@dataclass(frozen=True, slots=True)
class UpdateSegmentInput:
    """Replace the segment title. None preserves existing rules, and an empty tuple clears them."""

    segment_id: str = field(default="", metadata={"dex_json_name": "segmentId"})
    title: str = ""
    rule_groups: tuple[SegmentRuleGroup, ...] | None = field(
        default=None, metadata={"dex_json_name": "ruleGroups", "dex_json_omit_default": True}
    )
