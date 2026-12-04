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


# GetPostInput selects one public X Post by its numeric URL ID.
@dataclass(frozen=True, slots=True)
class GetPostInput:
    # PostID is the decimal value after /status/ in an x.com Post URL.
    post_id: str = _dataclass_field(default='', metadata={'dex_json_name': 'postId'})


setattr(GetPostInput, '__module__', 'dex_connectors.x_twitter.models')


# PostMetadata contains the public Post identity and text.
@dataclass(frozen=True, slots=True)
class PostMetadata:
    # ID is the decimal Post ID returned by X.
    id: str = ''
    # Text is the Post's public text.
    text: str = ''


setattr(PostMetadata, '__module__', 'dex_connectors.x_twitter.models')


# GetUserInput identifies a public X user by username.
@dataclass(frozen=True, slots=True)
class GetUserInput:
    # Username is the handle without the leading @.
    username: str = ''


setattr(GetUserInput, '__module__', 'dex_connectors.x_twitter.models')


# UserMetadata contains public user identity and display name.
@dataclass(frozen=True, slots=True)
class UserMetadata:
    # ID is the user's numeric X ID.
    id: str = ''
    # Name is the user's public display name.
    name: str = ''
    # Username is the user's public handle without @.
    username: str = ''


setattr(UserMetadata, '__module__', 'dex_connectors.x_twitter.models')


# SearchRecentPostsInput selects one recent-search page.
@dataclass(frozen=True, slots=True)
class SearchRecentPostsInput:
    # Query is an X search expression of 1–4096 characters.
    query: str = ''
    # MaxResults is 10–100; zero uses X's default of 10.
    max_results: int = _dataclass_field(default=0, metadata={'dex_json_name': 'maxResults', 'dex_json_omit_default': True})
    # NextToken continues the previous page; blank starts at the first page.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})


setattr(SearchRecentPostsInput, '__module__', 'dex_connectors.x_twitter.models')


# PostPage contains one page of recent public Posts.
@dataclass(frozen=True, slots=True)
class PostPage:
    # Data contains the matching Posts.
    data: tuple[PostMetadata, ...] = ()
    # NextToken continues pagination when nonempty.
    next_token: str = _dataclass_field(default='', metadata={'dex_json_name': 'nextToken', 'dex_json_omit_default': True})

    def __post_init__(self) -> None:
        object.__setattr__(self, 'data', _replace_nil_slices(self.data, 1))


PostPage.__annotations__['data'] = tuple[PostMetadata, ...] | None
PostPage.__dataclass_fields__['data'].type = tuple[PostMetadata, ...] | None
setattr(PostPage, '__module__', 'dex_connectors.x_twitter.models')
