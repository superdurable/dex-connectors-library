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


# GetKeyInput identifies one Redis string key.
@dataclass(frozen=True, slots=True)
class GetKeyInput:
    # Key is the exact case-sensitive Redis key.
    key: str = ''


setattr(GetKeyInput, '__module__', 'dex_connectors.upstash_redis.models')


# KeyLookup contains the requested key and its string value when present.
@dataclass(frozen=True, slots=True)
class KeyLookup:
    # Key is the requested Redis key.
    key: str = ''
    # Value is empty when the key is missing or stores an empty string.
    value: str = ''
    # Exists distinguishes a missing key from an empty string value.
    exists: bool = False


setattr(KeyLookup, '__module__', 'dex_connectors.upstash_redis.models')


# SetKeyInput replaces a Redis string and optionally sets its absolute expiration.
@dataclass(frozen=True, slots=True)
class SetKeyInput:
    # Key is the exact case-sensitive Redis key.
    key: str = ''
    # Value is the complete replacement string, including an empty string.
    value: str = ''
    # ExpireAtUnixSeconds is a positive Unix time in seconds; zero keeps the key indefinitely.
    expire_at_unix_seconds: int = _dataclass_field(default=0, metadata={'dex_json_name': 'expireAtUnixSeconds', 'dex_json_omit_default': True})


setattr(SetKeyInput, '__module__', 'dex_connectors.upstash_redis.models')


# KeyWrite identifies a key whose requested value was accepted.
@dataclass(frozen=True, slots=True)
class KeyWrite:
    # Key is the requested key.
    key: str = ''


setattr(KeyWrite, '__module__', 'dex_connectors.upstash_redis.models')


# DeleteKeyInput identifies one key to remove.
@dataclass(frozen=True, slots=True)
class DeleteKeyInput:
    # Key is the exact case-sensitive Redis key.
    key: str = ''


setattr(DeleteKeyInput, '__module__', 'dex_connectors.upstash_redis.models')


# KeyDeletion reports whether a key existed when the delete ran.
@dataclass(frozen=True, slots=True)
class KeyDeletion:
    # Key is the requested key.
    key: str = ''
    # Existed is true when Redis removed an existing key.
    existed: bool = False


setattr(KeyDeletion, '__module__', 'dex_connectors.upstash_redis.models')


# ListKeysInput supplies a Redis glob pattern.
@dataclass(frozen=True, slots=True)
class ListKeysInput:
    # Pattern is a Redis glob pattern such as orders:*; blank matches all keys.
    pattern: str = ''


setattr(ListKeysInput, '__module__', 'dex_connectors.upstash_redis.models')


# KeyList holds matching key names.
@dataclass(frozen=True, slots=True)
class KeyList:
    # Keys contains Redis key names, without values.
    keys: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, 'keys', _replace_nil_slices(self.keys, 1))


KeyList.__annotations__['keys'] = tuple[str, ...] | None
KeyList.__dataclass_fields__['keys'].type = tuple[str, ...] | None
setattr(KeyList, '__module__', 'dex_connectors.upstash_redis.models')


# GetListLengthInput identifies one Redis list.
@dataclass(frozen=True, slots=True)
class GetListLengthInput:
    # Key is the exact case-sensitive Redis list key.
    key: str = ''


setattr(GetListLengthInput, '__module__', 'dex_connectors.upstash_redis.models')


# ListLength reports the size of a Redis list, including zero for an absent key.
@dataclass(frozen=True, slots=True)
class ListLength:
    # Key is the requested list key.
    key: str = ''
    # Length is the number of list elements.
    length: int = 0


setattr(ListLength, '__module__', 'dex_connectors.upstash_redis.models')


# GetInfoInput requests the Redis server INFO report.
@dataclass(frozen=True, slots=True)
class GetInfoInput:
    pass


setattr(GetInfoInput, '__module__', 'dex_connectors.upstash_redis.models')


# DatabaseInfo contains the Redis INFO report as returned by Upstash.
@dataclass(frozen=True, slots=True)
class DatabaseInfo:
    # Report is the textual Redis INFO response.
    report: str = ''


setattr(DatabaseInfo, '__module__', 'dex_connectors.upstash_redis.models')


# PushListItemInput selects a list end and one value to append.
@dataclass(frozen=True, slots=True)
class PushListItemInput:
    # Key is the exact case-sensitive Redis list key.
    key: str = ''
    # Value is the string pushed onto the list, including an empty string.
    value: str = ''
    # Direction is left or right; blank chooses right.
    direction: str = ''


setattr(PushListItemInput, '__module__', 'dex_connectors.upstash_redis.models')


# ListPush reports the list size after a push.
@dataclass(frozen=True, slots=True)
class ListPush:
    # Key is the requested list key.
    key: str = ''
    # Length is the resulting number of list elements.
    length: int = 0


setattr(ListPush, '__module__', 'dex_connectors.upstash_redis.models')


# PublishMessageInput identifies a channel and one message.
@dataclass(frozen=True, slots=True)
class PublishMessageInput:
    # Channel is the exact Redis channel name.
    channel: str = ''
    # Message is the string delivered to current subscribers.
    message: str = ''


setattr(PublishMessageInput, '__module__', 'dex_connectors.upstash_redis.models')


# MessagePublication reports the subscriber count at publication time.
@dataclass(frozen=True, slots=True)
class MessagePublication:
    # Channel is the requested channel name.
    channel: str = ''
    # Subscribers is the number of recipients reported by Redis.
    subscribers: int = 0


setattr(MessagePublication, '__module__', 'dex_connectors.upstash_redis.models')
