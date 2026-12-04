# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field
from typing import Any

# GetUserInput selects a user by a non-secret email address.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # Email is the user's email in an Iterable email-based or hybrid project.
    email: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.iterable.models')


# UserIdentity excludes arbitrary profile data fields.
@dataclass(frozen=True, slots=True)
class UserIdentity:
    # Email is the selected user's email address.
    email: str = ''
    # UserID is Iterable's optional stable user identifier.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})


setattr(UserIdentity, '__module__', 'dex_connectors.iterable.models')


# GetUserByIDInput selects a user by their stable Iterable user ID.
@dataclass(frozen=True, slots=True)
class GetUserByIDInput:
    # UserID is the ID shown on the user's Iterable profile.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId'})


setattr(GetUserByIDInput, '__module__', 'dex_connectors.iterable.models')


# TrackEventInput identifies a user and supplies one custom event with non-secret data.
@dataclass(frozen=True, slots=True)
class TrackEventInput:
    # EventName is the non-empty event name configured in Iterable.
    event_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'eventName'})
    # Email identifies an email-based or hybrid project user.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UserID identifies a user ID-based or hybrid project user.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId', 'dex_json_omit_default': True})
    # DataFields contains non-secret event properties.
    data_fields: dict[str, Any] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'dataFields', 'dex_json_omit_default': True})
    # CreatedAt is an optional Unix timestamp in seconds.
    created_at: int = _dataclass_field(default=0, metadata={'dex_json_name': 'createdAt', 'dex_json_omit_default': True})
    # CampaignID is an optional positive campaign ID for attribution.
    campaign_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'campaignId', 'dex_json_omit_default': True})


setattr(TrackEventInput, '__module__', 'dex_connectors.iterable.models')


# UserWriteResult records Iterable's acceptance without exposing profile data.
@dataclass(frozen=True, slots=True)
class UserWriteResult:
    # Accepted is true when Iterable accepted the write.
    accepted: bool = False


setattr(UserWriteResult, '__module__', 'dex_connectors.iterable.models')


# SubscribeUserToListInput selects a static list and one user.
@dataclass(frozen=True, slots=True)
class SubscribeUserToListInput:
    # ListID is the positive numeric ID shown under Audience > Lists.
    list_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'listId'})
    # Email identifies an email-based or hybrid project user.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UserID identifies a user ID-based or hybrid project user.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId', 'dex_json_omit_default': True})


setattr(SubscribeUserToListInput, '__module__', 'dex_connectors.iterable.models')


# UnsubscribeUserFromListInput selects a static list and one user.
@dataclass(frozen=True, slots=True)
class UnsubscribeUserFromListInput:
    # ListID is the positive numeric ID shown under Audience > Lists.
    list_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'listId'})
    # Email identifies an email-based or hybrid project user.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UserID identifies a user ID-based or hybrid project user.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId', 'dex_json_omit_default': True})
    # CampaignID optionally attributes the unsubscribe to a positive campaign ID.
    campaign_id: int = _dataclass_field(default=0, metadata={'dex_json_name': 'campaignId', 'dex_json_omit_default': True})
    # ChannelUnsubscribe also removes channel-level consent when true.
    channel_unsubscribe: bool = _dataclass_field(default=False, metadata={'dex_json_name': 'channelUnsubscribe', 'dex_json_omit_default': True})


setattr(UnsubscribeUserFromListInput, '__module__', 'dex_connectors.iterable.models')


# UpsertUserInput identifies an Iterable user and supplies non-secret profile fields.
@dataclass(frozen=True, slots=True)
class UpsertUserInput:
    # Email identifies an email-based or hybrid project user; use either Email or UserID.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UserID identifies a user ID-based project user; use either Email or UserID.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId', 'dex_json_omit_default': True})
    # DataFields contains non-secret profile properties to create or update.
    data_fields: dict[str, Any] = _dataclass_field(default_factory=dict, metadata={'dex_json_name': 'dataFields', 'dex_json_omit_default': True})


setattr(UpsertUserInput, '__module__', 'dex_connectors.iterable.models')


# DeleteUserInput identifies a user by exactly one of email or user ID.
@dataclass(frozen=True, slots=True)
class DeleteUserInput:
    # Email is the email of a user in an email-based or hybrid project.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # UserID is the stable ID of a user in a user ID-based or hybrid project.
    user_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'userId', 'dex_json_omit_default': True})


setattr(DeleteUserInput, '__module__', 'dex_connectors.iterable.models')
