# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from dataclasses import dataclass, field as _dataclass_field

# SetUserPropertiesInput identifies one user and a bounded set of non-secret string properties.
@dataclass(frozen=True, slots=True)
class SetUserPropertiesInput:
    # Identity is a stable, unique identity already used by Heap; it is case-sensitive.
    identity: str = ''
    # Properties are absolute replacement values. Do not pass secrets.
    properties: dict[str, str] | None = None


setattr(SetUserPropertiesInput, '__module__', 'dex_connectors.heap.models')


# UserPropertiesResult confirms Heap accepted the requested property values.
@dataclass(frozen=True, slots=True)
class UserPropertiesResult:
    # Accepted is true only after Heap returns HTTP 200.
    accepted: bool = False


setattr(UserPropertiesResult, '__module__', 'dex_connectors.heap.models')


# SetAccountPropertiesInput overwrites selected properties for an account.
@dataclass(frozen=True, slots=True)
class SetAccountPropertiesInput:
    # AccountID is the stable account identity configured in Heap.
    account_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'accountId'})
    # Properties are non-secret absolute replacement values.
    properties: dict[str, str] | None = None


setattr(SetAccountPropertiesInput, '__module__', 'dex_connectors.heap.models')


# AccountPropertiesResult confirms Heap accepted account properties.
@dataclass(frozen=True, slots=True)
class AccountPropertiesResult:
    # Accepted is true after Heap returns HTTP 200.
    accepted: bool = False


setattr(AccountPropertiesResult, '__module__', 'dex_connectors.heap.models')


# TrackEventInput records one event for a stable Heap identity.
@dataclass(frozen=True, slots=True)
class TrackEventInput:
    # Identity is a permanent, case-sensitive identity already used by Heap.
    identity: str = ''
    # Event is the custom event name, up to 1024 bytes.
    event: str = ''
    # Timestamp optionally specifies an RFC3339 event time; blank uses ingestion time.
    timestamp: str = _dataclass_field(default='', metadata={'dex_json_omit_default': True})
    # Properties are non-secret event properties; reserved Heap keys are forbidden.
    properties: dict[str, str] = _dataclass_field(default_factory=dict, metadata={'dex_json_omit_default': True})


setattr(TrackEventInput, '__module__', 'dex_connectors.heap.models')


# EventTracked confirms Heap accepted an event for ingestion.
@dataclass(frozen=True, slots=True)
class EventTracked:
    # Accepted is true after Heap returns HTTP 200.
    accepted: bool = False


setattr(EventTracked, '__module__', 'dex_connectors.heap.models')
