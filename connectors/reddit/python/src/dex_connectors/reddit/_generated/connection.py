# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from typing import Any

import httpx
from dex_connectors.sdk import ConnectionRef, Query, Call, SecretString, CredentialRefreshDriver
from dex_connectors.sdk.projectconfig import ConnectionKey, LoadedProject
from dex_connectors.sdk.projectconfig.provider import RefreshingCredentialProvider
from dex_connectors.sdk.oauthtoken import ManifestCredentialRefreshDriver

from ..client import Client, Config, Credentials
from .definitions import CONNECTOR_ID, GET_POST_DEFINITION, GET_SUBREDDIT_DEFINITION, GET_SUBREDDIT_RULES_DEFINITION, GET_USER_DEFINITION, LIST_POST_COMMENTS_DEFINITION, LIST_SUBREDDITS_DEFINITION, LIST_SUBREDDIT_POSTS_DEFINITION, SEARCH_POSTS_DEFINITION, SEARCH_SUBREDDITS_DEFINITION
from .refresh import AUTHORIZATION, CREDENTIAL_FIELDS
from ..models import CommentPage, GetPostInput, GetSubredditInput, GetSubredditRulesInput, GetUserInput, ListPostCommentsInput, ListSubredditPostsInput, ListSubredditsInput, Post, PostPage, SearchPostsInput, SearchSubredditsInput, Subreddit, SubredditPage, SubredditRules, UserProfile

class Connection:

    __slots__ = ('_get_user', '_get_subreddit', '_get_subreddit_rules', '_search_subreddits', '_list_subreddits', '_list_post_comments', '_get_post', '_list_subreddit_posts', '_search_posts', '_client', 'reference')

    def __init__(self,
        reference: ConnectionRef,
        get_user: Query[GetUserInput, UserProfile],
        get_subreddit: Query[GetSubredditInput, Subreddit],
        get_subreddit_rules: Query[GetSubredditRulesInput, SubredditRules],
        search_subreddits: Query[SearchSubredditsInput, SubredditPage],
        list_subreddits: Query[ListSubredditsInput, SubredditPage],
        list_post_comments: Query[ListPostCommentsInput, CommentPage],
        get_post: Query[GetPostInput, Post],
        list_subreddit_posts: Query[ListSubredditPostsInput, PostPage],
        search_posts: Query[SearchPostsInput, PostPage],
        client: Client | None = None,
    ) -> None:
        reference.validate()
        if reference.provider != CONNECTOR_ID or get_user is None or get_subreddit is None or get_subreddit_rules is None or search_subreddits is None or list_subreddits is None or list_post_comments is None or get_post is None or list_subreddit_posts is None or search_posts is None:
            raise ValueError("Reddit connection provider and operations are required")
        if get_user.definition().operation != GET_USER_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if get_subreddit.definition().operation != GET_SUBREDDIT_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if get_subreddit_rules.definition().operation != GET_SUBREDDIT_RULES_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if search_subreddits.definition().operation != SEARCH_SUBREDDITS_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if list_subreddits.definition().operation != LIST_SUBREDDITS_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if list_post_comments.definition().operation != LIST_POST_COMMENTS_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if get_post.definition().operation != GET_POST_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if list_subreddit_posts.definition().operation != LIST_SUBREDDIT_POSTS_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        if search_posts.definition().operation != SEARCH_POSTS_DEFINITION.operation:
            raise ValueError("Reddit connection operation identity differs")
        self.reference = reference
        self._get_user = get_user
        self._get_subreddit = get_subreddit
        self._get_subreddit_rules = get_subreddit_rules
        self._search_subreddits = search_subreddits
        self._list_subreddits = list_subreddits
        self._list_post_comments = list_post_comments
        self._get_post = get_post
        self._list_subreddit_posts = list_subreddit_posts
        self._search_posts = search_posts
        self._client = client

    def get_user(self) -> Query[GetUserInput, UserProfile]:
        return self._get_user

    def get_subreddit(self) -> Query[GetSubredditInput, Subreddit]:
        return self._get_subreddit

    def get_subreddit_rules(self) -> Query[GetSubredditRulesInput, SubredditRules]:
        return self._get_subreddit_rules

    def search_subreddits(self) -> Query[SearchSubredditsInput, SubredditPage]:
        return self._search_subreddits

    def list_subreddits(self) -> Query[ListSubredditsInput, SubredditPage]:
        return self._list_subreddits

    def list_post_comments(self) -> Query[ListPostCommentsInput, CommentPage]:
        return self._list_post_comments

    def get_post(self) -> Query[GetPostInput, Post]:
        return self._get_post

    def list_subreddit_posts(self) -> Query[ListSubredditPostsInput, PostPage]:
        return self._list_subreddit_posts

    def search_posts(self) -> Query[SearchPostsInput, PostPage]:
        return self._search_posts

    async def aclose(self) -> None:
        if self._client is not None:
            await self._client.aclose()

    def __repr__(self) -> str:
        return "reddit.Connection([REDACTED])"

    def __reduce__(self) -> tuple[object, ...]:
        raise TypeError("Reddit connections cannot be serialized")

setattr(Connection, '__module__', 'dex_connectors.reddit.connection')


def new_connection(client: Client, reference: ConnectionRef) -> Connection:
    if client is None:
        raise ValueError("Reddit client is required")
    return Connection(reference, client.get_user(), client.get_subreddit(), client.get_subreddit_rules(), client.search_subreddits(), client.list_subreddits(), client.list_post_comments(), client.get_post(), client.list_subreddit_posts(), client.search_posts(), client)

setattr(new_connection, '__module__', 'dex_connectors.reddit.connection')


def new_connection_with_operations(
    get_user: Query[GetUserInput, UserProfile],
    get_subreddit: Query[GetSubredditInput, Subreddit],
    get_subreddit_rules: Query[GetSubredditRulesInput, SubredditRules],
    search_subreddits: Query[SearchSubredditsInput, SubredditPage],
    list_subreddits: Query[ListSubredditsInput, SubredditPage],
    list_post_comments: Query[ListPostCommentsInput, CommentPage],
    get_post: Query[GetPostInput, Post],
    list_subreddit_posts: Query[ListSubredditPostsInput, PostPage],
    search_posts: Query[SearchPostsInput, PostPage],
    reference: ConnectionRef,
) -> Connection:
    return Connection(reference, get_user, get_subreddit, get_subreddit_rules, search_subreddits, list_subreddits, list_post_comments, get_post, list_subreddit_posts, search_posts)

setattr(new_connection_with_operations, '__module__', 'dex_connectors.reddit.connection')


class CredentialMaterialError(ValueError):
    "Stored Reddit credential material fails the connector credential checks, so no retry can succeed."


def is_credential_material_error(error: BaseException) -> bool:
    """Report malformed stored credential material, also behind the SDK provider's decoding ValueError."""
    if isinstance(error, CredentialMaterialError):
        return True
    # Only the SDK decoding wrapper qualifies; other errors may be transient.
    return (
        type(error) is ValueError
        and str(error) in {'project credential decoding failed', 'shared project credential decoding failed'}
        and isinstance(error.__context__, CredentialMaterialError)
    )


def decode_credentials(material: dict[str, Any], *, shared: bool = False) -> Credentials:
    if not isinstance(material, dict):
        raise CredentialMaterialError("Reddit stored credential does not match the connector credential fields")
    if set(material) - set(('oauth_client_id', 'oauth_client_secret', 'access_token', 'refresh_token')):
        raise CredentialMaterialError("Reddit stored credential does not match the connector credential fields")
    is_shared = shared
    oauth_client_id = material.get("oauth_client_id")
    if oauth_client_id is not None and not (isinstance(oauth_client_id, str)):
        raise CredentialMaterialError("Reddit credential oauth_client_id has an invalid type")
    oauth_client_secret = material.get("oauth_client_secret")
    if oauth_client_secret is not None and not (isinstance(oauth_client_secret, str)):
        raise CredentialMaterialError("Reddit credential oauth_client_secret has an invalid type")
    access_token = material.get("access_token")
    if access_token is not None and not (isinstance(access_token, str)):
        raise CredentialMaterialError("Reddit credential access_token has an invalid type")
    refresh_token = material.get("refresh_token")
    if refresh_token is not None and not (isinstance(refresh_token, str)):
        raise CredentialMaterialError("Reddit credential refresh_token has an invalid type")
    if not oauth_client_id:
        raise CredentialMaterialError("Reddit credential oauth_client_id is required")
    if not oauth_client_secret and not is_shared:
        raise CredentialMaterialError("Reddit credential oauth_client_secret is required")
    if not access_token:
        raise CredentialMaterialError("Reddit credential access_token is required")
    if not refresh_token and not is_shared:
        raise CredentialMaterialError("Reddit credential refresh_token is required")
    return Credentials(oauth_client_id, SecretString(oauth_client_secret or ''), SecretString(access_token), SecretString(refresh_token or ''))


def decode_shared_credentials(material: dict[str, Any]) -> Credentials:
    return decode_credentials(material, shared=True)


def encode_credentials(credentials: Credentials) -> dict[str, Any]:
    material: dict[str, Any] = {}
    if credentials.oauth_client_id:
        material["oauth_client_id"] = credentials.oauth_client_id
    if credentials.oauth_client_secret.reveal():
        material["oauth_client_secret"] = credentials.oauth_client_secret.reveal()
    if credentials.access_token.reveal():
        material["access_token"] = credentials.access_token.reveal()
    if credentials.refresh_token.reveal():
        material["refresh_token"] = credentials.refresh_token.reveal()
    decode_credentials(material)
    return material


class _ProjectCredentialSource:
    def __init__(self, project: LoadedProject, key: ConnectionKey, http_client: httpx.AsyncClient, settings: dict[str, Any]) -> None:
        self.provider = RefreshingCredentialProvider(
            project.connections, key, decode_credentials, encode_credentials, decode_shared_credentials
        )
        self.driver = ManifestCredentialRefreshDriver[Credentials]("Reddit", AUTHORIZATION, CREDENTIAL_FIELDS, http_client, settings=settings)

    async def resolve(self, call: Call) -> Credentials:
        return await self.provider.resolve_with_refresh(call, self.driver)

    async def resolve_with_refresh(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_with_refresh(call, driver or self.driver)

    async def resolve_after_rejection(self, call: Call, driver: CredentialRefreshDriver[Credentials] | None = None) -> Credentials:
        return await self.provider.resolve_after_rejection(call, driver or self.driver)


def new_project_connection(
    project: LoadedProject, connection_name: str, http_client: httpx.AsyncClient | None = None
) -> Connection:
    if project is None:
        raise ValueError("Reddit connection requires loaded project configuration")
    reference = ConnectionRef(CONNECTOR_ID, connection_name)
    reference.validate()
    key = ConnectionKey(CONNECTOR_ID, connection_name)
    matching = [
        entry
        for entry in project.configuration.connections
        if entry.connector_id == CONNECTOR_ID and entry.connection_name == connection_name
    ]
    if len(matching) != 1:
        raise ValueError("Reddit project connection is missing or duplicated")
    if matching[0].provider != CONNECTOR_ID:
        raise ValueError("Reddit project connection provider differs")
    config = _decode_config(matching[0].configuration)
    http_client = http_client or httpx.AsyncClient()
    client = Client(config, _ProjectCredentialSource(project, key, http_client, matching[0].configuration), http_client)
    return new_connection(client, reference)

setattr(new_project_connection, '__module__', 'dex_connectors.reddit.connection')


def _decode_config(value: dict[str, Any]) -> Config:
    if set(value) - {"baseUrl", "redditUsername", "timeout", "maxResponseBytes"}:
        raise ValueError("Reddit configuration has unknown fields")
    config_arguments: dict[str, Any] = {}
    if "baseUrl" in value:
        base_url = value["baseUrl"]
        if not (isinstance(base_url, str)):
            raise ValueError("Reddit configuration baseUrl has an invalid type")
        config_arguments['base_url'] = base_url
    if "redditUsername" in value:
        reddit_username = value["redditUsername"]
        if not (isinstance(reddit_username, str)):
            raise ValueError("Reddit configuration redditUsername has an invalid type")
        config_arguments['reddit_username'] = reddit_username
    else:
        raise ValueError("Reddit configuration redditUsername is required")
    if "timeout" in value:
        timeout = value["timeout"]
        if not (type(timeout) is int):
            raise ValueError("Reddit configuration timeout has an invalid type")
        config_arguments['timeout_seconds'] = timeout / 1_000_000_000
    if "maxResponseBytes" in value:
        max_response_bytes = value["maxResponseBytes"]
        if not (type(max_response_bytes) is int):
            raise ValueError("Reddit configuration maxResponseBytes has an invalid type")
        config_arguments['max_response_bytes'] = max_response_bytes
    return Config(**config_arguments)
