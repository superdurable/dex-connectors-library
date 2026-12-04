# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Query

from ..connection import Connection, new_connection_with_operations
from ..models import GetPostInput, GetUserInput, PostMetadata, PostPage, SearchRecentPostsInput, UserMetadata
from .definitions import CONNECTOR_ID, DEFECT, FOUND, GET_POST_DEFINITION, GET_USER_DEFINITION, INVALID_RESPONSE, NOT_FOUND, PROVIDER_REJECTED, SEARCH_RECENT_POSTS_DEFINITION

def get_post_found(value: PostMetadata, failure: Failure | None = None) -> Case[PostMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_post_found, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_not_found(value: PostMetadata, failure: Failure | None = None) -> Case[PostMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_post_not_found, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_provider_rejected(value: PostMetadata, failure: Failure | None = None) -> Case[PostMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_post_provider_rejected, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_invalid_response(value: PostMetadata, failure: Failure | None = None) -> Case[PostMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_post_invalid_response, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_defect(value: PostMetadata, failure: Failure | None = None) -> Case[PostMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_post_defect, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_retry(failure: Failure, after_seconds: float = 0) -> Case[PostMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_post_retry, '__module__', "dex_connectors.x_twitter.xmock")

def get_post_found_default() -> Case[PostMetadata]:
    return Case.branch_result(FOUND, PostMetadata(id='1845123456789012345', text='Example public Post'))

setattr(get_post_found_default, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_found(value: UserMetadata, failure: Failure | None = None) -> Case[UserMetadata]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_user_found, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_not_found(value: UserMetadata, failure: Failure | None = None) -> Case[UserMetadata]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_user_not_found, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_provider_rejected(value: UserMetadata, failure: Failure | None = None) -> Case[UserMetadata]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_user_provider_rejected, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_invalid_response(value: UserMetadata, failure: Failure | None = None) -> Case[UserMetadata]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_user_invalid_response, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_defect(value: UserMetadata, failure: Failure | None = None) -> Case[UserMetadata]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_user_defect, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_retry(failure: Failure, after_seconds: float = 0) -> Case[UserMetadata]:
    return Case.retry(failure, after_seconds)

setattr(get_user_retry, '__module__', "dex_connectors.x_twitter.xmock")

def get_user_found_default() -> Case[UserMetadata]:
    return Case.branch_result(FOUND, UserMetadata(id='123456789', name='Ada Lovelace', username='ada'))

setattr(get_user_found_default, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_found(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(FOUND, value, failure)

setattr(search_recent_posts_found, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_provider_rejected(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(search_recent_posts_provider_rejected, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_invalid_response(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(search_recent_posts_invalid_response, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_defect(value: PostPage, failure: Failure | None = None) -> Case[PostPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(search_recent_posts_defect, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_retry(failure: Failure, after_seconds: float = 0) -> Case[PostPage]:
    return Case.retry(failure, after_seconds)

setattr(search_recent_posts_retry, '__module__', "dex_connectors.x_twitter.xmock")

def search_recent_posts_found_default() -> Case[PostPage]:
    return Case.branch_result(FOUND, PostPage(data=(PostMetadata(id='1845123456789012345', text='Example public Post'),), next_token=''))

setattr(search_recent_posts_found_default, '__module__', "dex_connectors.x_twitter.xmock")


class Mock:

    def __init__(self, connection_name: str = "x-twitter") -> None:
        self.get_post_script: Query[GetPostInput, PostMetadata] = Query(GET_POST_DEFINITION)
        self.get_post_script.default(get_post_found_default())
        self.get_user_script: Query[GetUserInput, UserMetadata] = Query(GET_USER_DEFINITION)
        self.get_user_script.default(get_user_found_default())
        self.search_recent_posts_script: Query[SearchRecentPostsInput, PostPage] = Query(SEARCH_RECENT_POSTS_DEFINITION)
        self.search_recent_posts_script.default(search_recent_posts_found_default())
        self._connection = new_connection_with_operations(
            get_post=self.get_post_script,
            get_user=self.get_user_script,
            search_recent_posts=self.search_recent_posts_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.x_twitter.xmock")

__all__ = [
    "Mock",
    "get_post_found",
    "get_post_not_found",
    "get_post_provider_rejected",
    "get_post_invalid_response",
    "get_post_defect",
    "get_post_retry",
    "get_post_found_default",
    "get_user_found",
    "get_user_not_found",
    "get_user_provider_rejected",
    "get_user_invalid_response",
    "get_user_defect",
    "get_user_retry",
    "get_user_found_default",
    "search_recent_posts_found",
    "search_recent_posts_provider_rejected",
    "search_recent_posts_invalid_response",
    "search_recent_posts_defect",
    "search_recent_posts_retry",
    "search_recent_posts_found_default",
]
