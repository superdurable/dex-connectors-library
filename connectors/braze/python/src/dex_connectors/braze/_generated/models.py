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


# GetUserProfileInput selects a Braze user by the application's external ID.
@dataclass(frozen=True, slots=True)
class GetUserProfileInput:
    # ExternalID is a non-secret stable application user ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})


setattr(GetUserProfileInput, '__module__', 'dex_connectors.braze.models')


# UserProfile contains only the selected profile fields, excluding custom attributes.
@dataclass(frozen=True, slots=True)
class UserProfile:
    # ExternalID is the application-supplied user ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # BrazeID is Braze's internal user ID.
    braze_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'brazeId', 'dex_json_omit_default': True})
    # FirstName is the optional given name.
    first_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName is the optional family name.
    last_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # Email is the optional email address.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(UserProfile, '__module__', 'dex_connectors.braze.models')


# UpdateUserProfileInput sets only supplied absolute attributes on one external user.
@dataclass(frozen=True, slots=True)
class UpdateUserProfileInput:
    # ExternalID identifies the profile and may create it when absent.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # FirstName replaces the given name when supplied.
    first_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'firstName', 'dex_json_omit_default': True})
    # LastName replaces the family name when supplied.
    last_name: str | None = _dataclass_field(default=None, metadata={'dex_json_name': 'lastName', 'dex_json_omit_default': True})
    # Email replaces the contact email when supplied.
    email: str | None = _dataclass_field(default=None, metadata={'dex_json_omit_default': True})


setattr(UpdateUserProfileInput, '__module__', 'dex_connectors.braze.models')


# UserWriteResult identifies the profile whose update Braze accepted for processing.
@dataclass(frozen=True, slots=True)
class UserWriteResult:
    # ExternalID is the submitted application user ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})


setattr(UserWriteResult, '__module__', 'dex_connectors.braze.models')


# DeleteUserProfileInput selects one user profile for permanent deletion.
@dataclass(frozen=True, slots=True)
class DeleteUserProfileInput:
    # ExternalID is the application's user ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})


setattr(DeleteUserProfileInput, '__module__', 'dex_connectors.braze.models')


# UserDeleteResult reports how many user profiles Braze queued for deletion.
@dataclass(frozen=True, slots=True)
class UserDeleteResult:
    # ExternalID is the submitted application user ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})
    # Deleted is the number of matched profiles.
    deleted: int = 0


setattr(UserDeleteResult, '__module__', 'dex_connectors.braze.models')


# ListCampaignsInput selects one page of up to 100 campaigns, beginning at zero.
@dataclass(frozen=True, slots=True)
class ListCampaignsInput:
    # Page is a non-negative zero-based page number.
    page: int = 0


setattr(ListCampaignsInput, '__module__', 'dex_connectors.braze.models')


# CampaignIdentity contains the public identity of a campaign.
@dataclass(frozen=True, slots=True)
class CampaignIdentity:
    # ID is the campaign API identifier.
    id: str = ''
    # Name is the campaign display name.
    name: str = ''


setattr(CampaignIdentity, '__module__', 'dex_connectors.braze.models')


# CampaignsList contains one campaign page.
@dataclass(frozen=True, slots=True)
class CampaignsList:
    # Campaigns is the page of campaign identities.
    campaigns: tuple[CampaignIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'campaigns', _replace_nil_slices(self.campaigns, 1))


CampaignsList.__annotations__['campaigns'] = tuple[CampaignIdentity, ...] | None
CampaignsList.__dataclass_fields__['campaigns'].type = tuple[CampaignIdentity, ...] | None
setattr(CampaignsList, '__module__', 'dex_connectors.braze.models')


# ListCanvasesInput selects one page of up to 100 Canvases, beginning at zero.
@dataclass(frozen=True, slots=True)
class ListCanvasesInput:
    # Page is a non-negative zero-based page number.
    page: int = 0


setattr(ListCanvasesInput, '__module__', 'dex_connectors.braze.models')


# CanvasIdentity contains the public identity of a Canvas.
@dataclass(frozen=True, slots=True)
class CanvasIdentity:
    # ID is the Canvas API identifier.
    id: str = ''
    # Name is the Canvas display name.
    name: str = ''


setattr(CanvasIdentity, '__module__', 'dex_connectors.braze.models')


# CanvasesList contains one Canvas page.
@dataclass(frozen=True, slots=True)
class CanvasesList:
    # Canvases is the page of Canvas identities.
    canvases: tuple[CanvasIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'canvases', _replace_nil_slices(self.canvases, 1))


CanvasesList.__annotations__['canvases'] = tuple[CanvasIdentity, ...] | None
CanvasesList.__dataclass_fields__['canvases'].type = tuple[CanvasIdentity, ...] | None
setattr(CanvasesList, '__module__', 'dex_connectors.braze.models')


# ListSegmentsInput selects one page of up to 100 segments, beginning at zero.
@dataclass(frozen=True, slots=True)
class ListSegmentsInput:
    # Page is a non-negative zero-based page number.
    page: int = 0


setattr(ListSegmentsInput, '__module__', 'dex_connectors.braze.models')


# SegmentIdentity contains the public identity and tracking setting of a segment.
@dataclass(frozen=True, slots=True)
class SegmentIdentity:
    # ID is the segment API identifier.
    id: str = ''
    # Name is the segment display name.
    name: str = ''
    # AnalyticsTrackingEnabled reports whether Braze tracks segment analytics.
    analytics_tracking_enabled: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'analyticsTrackingEnabled'})


setattr(SegmentIdentity, '__module__', 'dex_connectors.braze.models')


# SegmentsList contains one segment page.
@dataclass(frozen=True, slots=True)
class SegmentsList:
    # Segments is the page of segment identities.
    segments: tuple[SegmentIdentity, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'segments', _replace_nil_slices(self.segments, 1))


SegmentsList.__annotations__['segments'] = tuple[SegmentIdentity, ...] | None
SegmentsList.__dataclass_fields__['segments'].type = tuple[SegmentIdentity, ...] | None
setattr(SegmentsList, '__module__', 'dex_connectors.braze.models')


# TriggerCampaignSendInput targets one existing user in an API-triggered campaign.
@dataclass(frozen=True, slots=True)
class TriggerCampaignSendInput:
    # CampaignID comes from a campaign configured for API-triggered delivery.
    campaign_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'campaignId'})
    # ExternalID is the existing user's external ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})


setattr(TriggerCampaignSendInput, '__module__', 'dex_connectors.braze.models')


# TargetedSendResult contains the Braze dispatch identifier.
@dataclass(frozen=True, slots=True)
class TargetedSendResult:
    # DispatchID identifies Braze's accepted transmission.
    dispatch_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'dispatchId'})


setattr(TargetedSendResult, '__module__', 'dex_connectors.braze.models')


# TriggerCanvasSendInput targets one existing user in an API-triggered Canvas.
@dataclass(frozen=True, slots=True)
class TriggerCanvasSendInput:
    # CanvasID comes from a Canvas configured for API-triggered delivery.
    canvas_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'canvasId'})
    # ExternalID is the existing user's external ID.
    external_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'externalId'})


setattr(TriggerCanvasSendInput, '__module__', 'dex_connectors.braze.models')
