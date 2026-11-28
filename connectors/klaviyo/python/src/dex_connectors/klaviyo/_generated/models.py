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


# CreateEventInput associates one event with a profile email and metric.
@dataclass(frozen=True, slots=True)
class CreateEventInput:
    # Email identifies the profile. Klaviyo silently drops some test-domain events after accepting them.
    email: str = ''
    # MetricName names the event metric.
    metric_name: str = _dataclass_field(default='', metadata={'dex_json_name': 'metricName'})
    # Properties contains optional non-secret string event properties.
    properties: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(CreateEventInput, '__module__', 'dex_connectors.klaviyo.models')


# EventAcceptance confirms submission, not completion of asynchronous processing.
@dataclass(frozen=True, slots=True)
class EventAcceptance:
    # Accepted means Klaviyo returned HTTP 202.
    accepted: bool = False


setattr(EventAcceptance, '__module__', 'dex_connectors.klaviyo.models')


# GetProfileInput identifies a Klaviyo profile.
@dataclass(frozen=True, slots=True)
class GetProfileInput:
    # ID is Klaviyo's opaque profile ID.
    id: str = ''


setattr(GetProfileInput, '__module__', 'dex_connectors.klaviyo.models')


# Profile contains the identity fields returned for a Klaviyo profile.
@dataclass(frozen=True, slots=True)
class Profile:
    # ID is Klaviyo's opaque profile ID.
    id: str = ''
    # Email is the profile's email address, when present.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(Profile, '__module__', 'dex_connectors.klaviyo.models')


# ListProfilesInput selects one page and optionally an exact email address.
@dataclass(frozen=True, slots=True)
class ListProfilesInput:
    # PageSize is 1–100; zero uses 20.
    page_size: int = _dataclass_field(default=0, metadata={'dex_json_name': 'pageSize', 'dex_json_omit_default': True})
    # Cursor is the opaque cursor from the prior page.
    cursor: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Email filters by exact address; blank lists every visible profile.
    email: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})


setattr(ListProfilesInput, '__module__', 'dex_connectors.klaviyo.models')


# ProfilesPage contains profile identities and a possible continuation cursor.
@dataclass(frozen=True, slots=True)
class ProfilesPage:
    # Profiles are the returned profile IDs and email addresses.
    profiles: tuple[Profile, ...] = ()
    # NextCursor selects the following page when nonempty.
    next_cursor: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextCursor'})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'profiles', _replace_nil_slices(self.profiles, 1))


ProfilesPage.__annotations__['profiles'] = tuple[Profile, ...] | None
ProfilesPage.__dataclass_fields__['profiles'].type = tuple[Profile, ...] | None
setattr(ProfilesPage, '__module__', 'dex_connectors.klaviyo.models')
