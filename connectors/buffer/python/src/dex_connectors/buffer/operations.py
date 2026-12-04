# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Buffer's typed GraphQL operations and bounded mutation dispatch."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlsplit

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from . import client as transport
from ._generated import definitions
from .models import (
    ChannelProfile,
    ChannelsList,
    CreateIdeaInput,
    CreatePostInput,
    CreateScheduledPostInput,
    DeletePostInput,
    EditPostInput,
    GetPostInput,
    IdeaProfile,
    IdeasPage,
    ListChannelsInput,
    ListIdeasInput,
    ListOrganizationsInput,
    ListPostsInput,
    OrganizationIdentity,
    OrganizationsList,
    PostAsset,
    PostDeleteResult,
    PostProfile,
    PostsList,
    PublishPostNowInput,
)

Output = TypeVar("Output")
_GET_POST = "query GetPost($input: PostInput!) { post(input: $input) { id text channelId } }"
_LIST_ORGANIZATIONS = "query ListOrganizations { account { organizations { id name } } }"
_LIST_CHANNELS = "query ListChannels($input: ChannelsInput!) { channels(input: $input) { id name service } }"
_LIST_POSTS = (
    "query ListPosts($input: PostsInput!, $first: Int, $after: String) { posts(input: "
    "$input, first: $first, after: $after) { pageInfo { endCursor hasNextPage } edges { "
    "node { id text channelId } } } }"
)
_LIST_IDEAS = (
    "query ListIdeas($input: IdeasInput!, $first: Int, $after: String) { ideas(input: "
    "$input, first: $first, after: $after) { pageInfo { endCursor hasNextPage } edges { "
    "node { id content { title text } } } } }"
)
_CREATE_IDEA = (
    "mutation CreateIdea($input: CreateIdeaInput!) { createIdea(input: $input) { ... on "
    "Idea { id content { title text } } } }"
)
_CREATE_POST = (
    "mutation CreatePost($input: CreatePostInput!) { createPost(input: $input) { "
    "__typename ... on PostActionSuccess { post { id text channelId } } } }"
)
_EDIT_POST = (
    "mutation EditPost($input: EditPostInput!) { editPost(input: $input) { __typename ... "
    "on PostActionSuccess { post { id text channelId } } } }"
)
_DELETE_POST = "mutation DeletePost($input: DeletePostInput!) { deletePost(input: $input) { __typename } }"


class _Query:
    _definition: QueryDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the Buffer GraphQL client."""
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the generated operation definition."""
        return self._definition


class _Mutation:
    _definition: MutationDefinition

    def __init__(self, client: transport.Client) -> None:
        """Bind the Buffer GraphQL client."""
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the generated operation definition."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: object) -> IdempotencyKey:
        """Use the Dex call ID consistently across write attempts."""
        return IdempotencyKey(str(call_id))


class ListOrganizationsOperation(_Query):
    """List organizations available to the current API key."""

    _definition = definitions.LIST_ORGANIZATIONS_DEFINITION

    async def invoke(self, call: Call, input: ListOrganizationsInput) -> QueryAttempt[OrganizationsList]:
        """Read organization IDs and names."""
        return await _query(
            self._client,
            call,
            "listOrganizations",
            _LIST_ORGANIZATIONS,
            {},
            OrganizationsList(),
            "listed",
            _organizations,
        )


class ListChannelsOperation(_Query):
    """List an organization's channels."""

    _definition = definitions.LIST_CHANNELS_DEFINITION

    async def invoke(self, call: Call, input: ListChannelsInput) -> QueryAttempt[ChannelsList]:
        """Validate the organization ID and read the channels."""
        operation = "listChannels"
        if not transport._valid_graphql_id(input.organization_id):
            return _query_failure(operation, "defect", ChannelsList(), FailureKind.VALIDATION)
        return await _query(
            self._client,
            call,
            operation,
            _LIST_CHANNELS,
            {"input": {"organizationId": input.organization_id}},
            ChannelsList(),
            "listed",
            _channels,
        )


class GetPostOperation(_Query):
    """Read one Buffer post."""

    _definition = definitions.GET_POST_DEFINITION

    async def invoke(self, call: Call, input: GetPostInput) -> QueryAttempt[PostProfile]:
        """Read the post by ID."""
        operation = "getPost"
        if not transport._valid_graphql_id(input.post_id):
            return _query_failure(operation, "defect", PostProfile(), FailureKind.VALIDATION)
        return await _query(
            self._client,
            call,
            operation,
            _GET_POST,
            {"input": {"id": input.post_id}},
            PostProfile(),
            "found",
            lambda data: _single_post(data, input.post_id),
            not_found=True,
        )


class ListPostsOperation(_Query):
    """Read a page of an organization's posts."""

    _definition = definitions.LIST_POSTS_DEFINITION

    async def invoke(self, call: Call, input: ListPostsInput) -> QueryAttempt[PostsList]:
        """Read post summaries and the next cursor."""
        return await _query_page(self._client, call, "listPosts", _LIST_POSTS, input, PostsList(), _posts)


class ListIdeasOperation(_Query):
    """Read a page of an organization's ideas."""

    _definition = definitions.LIST_IDEAS_DEFINITION

    async def invoke(self, call: Call, input: ListIdeasInput) -> QueryAttempt[IdeasPage]:
        """Read idea summaries and the next cursor."""
        return await _query_page(self._client, call, "listIdeas", _LIST_IDEAS, input, IdeasPage(), _ideas)


class CreateIdeaOperation(_Mutation):
    """Create an idea with bounded sends after ambiguous outcomes."""

    _definition = definitions.CREATE_IDEA_DEFINITION

    async def invoke(self, call: Call, input: CreateIdeaInput) -> MutationAttempt[IdeaProfile]:
        """Create an idea with the requested title and text."""
        operation = "createIdea"
        if (
            not transport._valid_graphql_id(input.organization_id)
            or not input.title.strip()
            or not input.text.strip()
        ):
            return _mutation_failure(operation, "defect", IdeaProfile(), FailureKind.VALIDATION)
        content = {"title": input.title, "text": input.text}
        response = await _dispatch(
            self._client,
            call,
            self._definition,
            operation,
            _CREATE_IDEA,
            {"organizationId": input.organization_id, "content": content},
            IdeaProfile(),
            _unconfirmed_idea,
        )
        if isinstance(response, MutationAttempt):
            return response
        try:
            envelope = _envelope(response.body)
            if _errors(envelope):
                raise ValueError("GraphQL rejected the idea")
            idea = _idea(_record(_record(envelope.get("data")).get("createIdea")))
        except (ValueError, TypeError):
            return _mutation_failure(
                operation, "providerRejected", IdeaProfile(), FailureKind.PROVIDER_REJECTION
            )
        if not idea.id or idea.title != input.title or idea.text != input.text:
            return _mutation_failure(operation, "providerRejected", IdeaProfile(), FailureKind.PROTOCOL)
        return MutationAttempt.branch_result("created", idea, Receipt())


class CreatePostOperation(_Mutation):
    """Add one post to a channel's queue."""

    _definition = definitions.CREATE_POST_DEFINITION

    async def invoke(self, call: Call, input: CreatePostInput) -> MutationAttempt[PostProfile]:
        """Queue the post with automatic scheduling."""
        return await _create_post(self._client, call, self._definition, "createPost", input, "addToQueue")


class CreateScheduledPostOperation(_Mutation):
    """Schedule one post for a particular time."""

    _definition = definitions.CREATE_SCHEDULED_POST_DEFINITION

    async def invoke(self, call: Call, input: CreateScheduledPostInput) -> MutationAttempt[PostProfile]:
        """Queue the post at the supplied RFC 3339 timestamp."""
        return await _create_post(
            self._client, call, self._definition, "createScheduledPost", input, "customScheduled"
        )


class PublishPostNowOperation(_Mutation):
    """Create one post for immediate publishing."""

    _definition = definitions.PUBLISH_POST_NOW_DEFINITION

    async def invoke(self, call: Call, input: PublishPostNowInput) -> MutationAttempt[PostProfile]:
        """Submit the post for immediate publishing."""
        return await _create_post(self._client, call, self._definition, "publishPostNow", input, "shareNow")


class EditPostOperation(_Mutation):
    """Replace the text and supplied assets of one Buffer post."""

    _definition = definitions.EDIT_POST_DEFINITION

    async def invoke(self, call: Call, input: EditPostInput) -> MutationAttempt[PostProfile]:
        """Replace the selected post's content."""
        operation = "editPost"
        try:
            fields = _post_fields("id", input.post_id, input.text, input.assets)
        except ValueError:
            return _mutation_failure(operation, "defect", PostProfile(), FailureKind.VALIDATION)
        response = await self._client._execute_graphql(call, _EDIT_POST, {"input": fields})
        failure = _write_failure(call, response, operation, PostProfile())
        return failure or _post_result(response, operation, "editPost", "updated")


class DeletePostOperation(_Mutation):
    """Remove one post from Buffer."""

    _definition = definitions.DELETE_POST_DEFINITION

    async def invoke(self, call: Call, input: DeletePostInput) -> MutationAttempt[PostDeleteResult]:
        """Remove the post by ID and report confirmation."""
        operation = "deletePost"
        empty = PostDeleteResult()
        if not transport._valid_graphql_id(input.post_id):
            return _mutation_failure(operation, "defect", empty, FailureKind.VALIDATION)
        response = await self._client._execute_graphql(call, _DELETE_POST, {"input": {"id": input.post_id}})
        failure = _write_failure(call, response, operation, empty)
        if failure:
            return failure
        try:
            envelope = _envelope(response.body)
            if _errors(envelope) or _payload(envelope, operation).get("__typename") != "DeletePostSuccess":
                raise ValueError("unconfirmed delete")
        except (TypeError, ValueError):
            return _write_retry(operation, FailureKind.PROTOCOL)
        return MutationAttempt.branch_result("deleted", PostDeleteResult(input.post_id), Receipt())


async def _query_page(
    client: transport.Client,
    call: Call,
    operation: str,
    statement: str,
    input: ListIdeasInput | ListPostsInput,
    empty: Output,
    decode: Callable[[dict[str, Any]], Output],
) -> QueryAttempt[Output]:
    if (
        not transport._valid_graphql_id(input.organization_id)
        or not 0 <= input.first <= 100
        or len(input.after.encode()) > 512
    ):
        return _query_failure(operation, "defect", empty, FailureKind.VALIDATION)
    variables = {
        "input": {"organizationId": input.organization_id},
        "first": input.first or 20,
        "after": input.after,
    }
    return await _query(client, call, operation, statement, variables, empty, "listed", decode)


async def _query(
    client: transport.Client,
    call: Call,
    operation: str,
    query: str,
    variables: dict[str, Any],
    empty: Output,
    success: str,
    decode: Callable[[dict[str, Any]], Output | None],
    *,
    not_found: bool = False,
) -> QueryAttempt[Output]:
    response = await client._execute_graphql(call, query, variables)
    if response.error == "credential":
        return _query_failure(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT), 0)
    if response.status == 429:
        return QueryAttempt.retry(_failure(operation, FailureKind.RATE_LIMIT), response.retry_after)
    if response.status == 408 or response.status >= 500:
        return QueryAttempt.retry(_failure(operation, FailureKind.AVAILABILITY), response.retry_after)
    if response.status != 200:
        return _query_failure(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    if response.error == "too_large":
        return _query_failure(operation, "invalidResponse", empty, FailureKind.RESPONSE_TOO_LARGE)
    if response.error:
        return QueryAttempt.retry(_failure(operation, FailureKind.TRANSPORT), 0)
    try:
        envelope = _envelope(response.body)
        if errors := _errors(envelope):
            transport._raise_graphql_errors(errors)
        value = decode(_record(envelope.get("data")))
        if value is None:
            raise transport._GraphQLNotFound()
    except transport._GraphQLRetry as retry:
        return QueryAttempt.retry(_failure(operation, retry.kind), response.retry_after)
    except transport._GraphQLNotFound:
        return _query_failure(
            operation,
            "notFound" if not_found else "providerRejected",
            empty,
            FailureKind.NOT_FOUND if not_found else FailureKind.PROVIDER_REJECTION,
        )
    except transport._GraphQLRejection:
        return _query_failure(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
    except (ValueError, TypeError):
        return _query_failure(operation, "invalidResponse", empty, FailureKind.PROTOCOL)
    return QueryAttempt.branch_result(success, value, Receipt())


async def _create_post(
    client: transport.Client,
    call: Call,
    contract: MutationDefinition,
    operation: str,
    input: CreatePostInput | CreateScheduledPostInput | PublishPostNowInput,
    mode: str,
) -> MutationAttempt[PostProfile]:
    try:
        fields = _post_fields("channelId", input.channel_id, input.text, input.assets or None)
        if isinstance(input, CreateScheduledPostInput):
            fields["dueAt"] = _utc_timestamp(input.due_at)
    except ValueError:
        return _mutation_failure(operation, "defect", PostProfile(), FailureKind.VALIDATION)
    fields.update(mode=mode, schedulingType="automatic")
    response = await _dispatch(
        client, call, contract, operation, _CREATE_POST, fields, PostProfile(), _unconfirmed_post
    )
    if isinstance(response, MutationAttempt):
        return response
    return _post_result(response, operation, "createPost", "created", input.channel_id)


async def _dispatch(
    client: transport.Client,
    call: Call,
    contract: MutationDefinition,
    operation: str,
    statement: str,
    fields: dict[str, Any],
    empty: Output,
    unconfirmed: Callable[[bytes], bool],
) -> MutationAttempt[Output] | transport._Exchange:
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_failure(operation, "defect", empty, FailureKind.LOCAL_DEFECT)
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _write_retry(operation, FailureKind.TRANSPORT)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.TRANSPORT), Receipt())

    async def send(_: datetime) -> transport._Exchange:
        return await client._execute_graphql(call, statement, {"input": fields})

    try:
        response = await fence.dispatch(send)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _write_retry(operation, FailureKind.AVAILABILITY)
    except TimeoutError:
        response = transport._Exchange(error="request")
    if response.status in (429, 503):
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _write_retry(operation, FailureKind.AVAILABILITY)
        return _write_retry(
            operation,
            FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY,
            response.retry_after,
        )
    if (
        response.error
        or response.status == 408
        or response.status >= 500
        or response.status == 200
        and unconfirmed(response.body)
    ):
        if decision.prior_send_upper_bound + 1 >= call.max_sends:
            return MutationAttempt.uncertain(empty, _failure(operation, FailureKind.TRANSPORT), Receipt())
        return _write_retry(operation, FailureKind.TRANSPORT)
    if _definite_refusal(response):
        if decision.prior_send_upper_bound:
            return _write_retry(operation, FailureKind.TRANSPORT)
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return _write_retry(operation, FailureKind.AVAILABILITY)
    return _write_failure(call, response, operation, empty) or response


def _write_failure(
    call: Call, response: transport._Exchange, operation: str, empty: Output
) -> MutationAttempt[Output] | None:
    attempt = call.context.attempt if call.context is not None else 1
    if response.error == "credential":
        if attempt > 1:
            return _write_retry(operation, FailureKind.TRANSPORT)
        return _mutation_failure(operation, "defect", empty, FailureKind.AUTHENTICATION)
    if response.error == "request":
        return _write_retry(operation, FailureKind.TRANSPORT)
    if response.status == 429:
        return _write_retry(operation, FailureKind.RATE_LIMIT, response.retry_after)
    if response.status == 408 or response.status >= 500:
        return _write_retry(operation, FailureKind.AVAILABILITY, response.retry_after)
    if response.status != 200:
        if attempt == 1 and _definite_refusal(response):
            return _mutation_failure(operation, "providerRejected", empty, FailureKind.PROVIDER_REJECTION)
        return _write_retry(operation, FailureKind.TRANSPORT)
    if response.error:
        return _write_retry(
            operation,
            FailureKind.RESPONSE_TOO_LARGE if response.error == "too_large" else FailureKind.TRANSPORT,
        )
    return None


def _definite_refusal(response: transport._Exchange) -> bool:
    if response.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return False
    try:
        body = _envelope(response.body)
    except (TypeError, ValueError):
        return False
    if body.get("success") is True or any(
        body.get(key) not in (None, {}, []) for key in ("data", "result", "results")
    ):
        return False
    return any(
        body.get(key) not in (None, "", [], {}) for key in ("code", "message", "error", "errors", "errorInfo")
    )


def _post_result(
    response: transport._Exchange, operation: str, field: str, branch: str, channel_id: str = ""
) -> MutationAttempt[PostProfile]:
    try:
        envelope = _envelope(response.body)
        if _errors(envelope):
            raise ValueError("unconfirmed GraphQL result")
        payload = _payload(envelope, field)
        if payload.get("__typename") != "PostActionSuccess":
            raise ValueError("unconfirmed post")
        post = _post(_record(payload.get("post")))
        if channel_id and post.channel_id != channel_id:
            raise ValueError("unexpected post channel")
    except (TypeError, ValueError):
        return _write_retry(operation, FailureKind.PROTOCOL)
    return MutationAttempt.branch_result(branch, post, Receipt())


def _unconfirmed_post(body: bytes) -> bool:
    try:
        envelope = _envelope(body)
        if _errors(envelope):
            return False
        payload = _payload(envelope, "createPost")
        kind = _required_text(payload, "__typename")
        if kind == "PostActionSuccess":
            _post(_record(payload.get("post")))
    except (TypeError, ValueError):
        return True
    return False


def _unconfirmed_idea(body: bytes) -> bool:
    try:
        envelope = _envelope(body)
        if _errors(envelope):
            return False
        _required_text(_payload(envelope, "createIdea"), "id")
    except (TypeError, ValueError):
        return True
    return False


def _post_fields(
    id_field: str, identifier: str, text: str, assets: tuple[PostAsset, ...] | None
) -> dict[str, Any]:
    if not transport._valid_graphql_id(identifier) or not (text.strip() or assets):
        raise ValueError("identifier and text or assets are required")
    fields: dict[str, Any] = {id_field: identifier, "text": text}
    if assets is not None:
        fields["assets"] = [_asset(asset) for asset in assets]
    return fields


def _asset(asset: PostAsset) -> dict[str, Any]:
    url = {"url": _media_url(asset.url)}
    if asset.type == "image" and not asset.title and asset.thumbnail_offset_ms is None:
        if asset.thumbnail_url:
            url["thumbnailUrl"] = _media_url(asset.thumbnail_url)
        return {"image": url}
    if asset.type == "video" and not asset.title and not asset.thumbnail_url:
        if asset.thumbnail_offset_ms is None:
            return {"video": url}
        if asset.thumbnail_offset_ms >= 0:
            return {"video": {**url, "metadata": {"thumbnailOffset": asset.thumbnail_offset_ms}}}
    if asset.type == "document" and asset.title.strip() and asset.thumbnail_offset_ms is None:
        return {"document": {**url, "title": asset.title, "thumbnailUrl": _media_url(asset.thumbnail_url)}}
    raise ValueError("media asset fields are invalid")


def _media_url(value: str) -> str:
    url = urlsplit(value)
    if (
        url.scheme != "https"
        or not url.netloc
        or url.username is not None
        or url.query
        or url.fragment
        or any(c in value for c in "\r\n")
    ):
        raise ValueError("invalid media URL")
    return value


def _utc_timestamp(value: str) -> str:
    match = re.fullmatch(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:[.,](\d+))?(Z|[+-]\d{2}:\d{2})", value)
    if not match:
        raise ValueError("invalid timestamp")
    timestamp = datetime.fromisoformat(match[1] + match[3]).astimezone(UTC)
    fraction = (match[2] or "")[:9].rstrip("0")
    if (
        timestamp.year == 1
        and timestamp.month == 1
        and timestamp.day == 1
        and timestamp.time() == datetime.min.time()
        and not fraction
    ):
        raise ValueError("invalid zero timestamp")
    return timestamp.isoformat()[:19] + (f".{fraction}" if fraction else "") + "Z"


def _organizations(data: dict[str, Any]) -> OrganizationsList:
    return OrganizationsList(
        tuple(
            OrganizationIdentity(_required_text(item, "id"), _required_text(item, "name"))
            for item in _records(_record(data.get("account")).get("organizations"))
        )
    )


def _channels(data: dict[str, Any]) -> ChannelsList:
    return ChannelsList(
        tuple(
            ChannelProfile(
                _required_text(item, "id"), _required_text(item, "name"), _required_text(item, "service")
            )
            for item in _records(data.get("channels"))
        )
    )


def _single_post(data: dict[str, Any], post_id: str) -> PostProfile | None:
    if data.get("post") is None:
        return None
    post = _post(_record(data["post"]))
    if post.id != post_id:
        raise ValueError("unexpected post ID")
    return post


def _posts(data: dict[str, Any]) -> PostsList:
    nodes, cursor, has_next = _page(data.get("posts"))
    return PostsList(tuple(_post(node) for node in nodes), cursor, has_next)


def _ideas(data: dict[str, Any]) -> IdeasPage:
    nodes, cursor, has_next = _page(data.get("ideas"))
    return IdeasPage(tuple(_idea(node) for node in nodes), cursor, has_next)


def _page(value: Any) -> tuple[list[dict[str, Any]], str, bool]:
    page = _record(value)
    info = _record(page.get("pageInfo") or {})
    cursor = _text(info, "endCursor")
    has_next = info.get("hasNextPage")
    if has_next is None:
        has_next = False
    if type(has_next) is not bool or has_next and not cursor:
        raise ValueError("invalid page info")
    return [_record(edge.get("node")) for edge in _records(page.get("edges"))], cursor, has_next


def _post(value: dict[str, Any]) -> PostProfile:
    return PostProfile(_required_text(value, "id"), _text(value, "text"), _required_text(value, "channelId"))


def _idea(value: dict[str, Any]) -> IdeaProfile:
    content = _record(value.get("content") or {})
    return IdeaProfile(_required_text(value, "id"), _text(content, "title"), _text(content, "text"))


def _envelope(body: bytes) -> dict[str, Any]:
    return _record(json.loads(body))


def _payload(envelope: dict[str, Any], field: str) -> dict[str, Any]:
    return _record(_record(envelope.get("data")).get(field))


def _errors(envelope: dict[str, Any]) -> list[Any]:
    errors = envelope.get("errors")
    if errors is None:
        return []
    if not isinstance(errors, list):
        raise ValueError("invalid GraphQL errors")
    return errors


def _record(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("object expected")
    return value


def _records(value: Any) -> list[dict[str, Any]]:
    if not isinstance(value, list):
        raise ValueError("array expected")
    return [_record(item) for item in value]


def _text(value: dict[str, Any], field: str) -> str:
    text = value.get(field)
    if text is None:
        return ""
    if not isinstance(text, str):
        raise ValueError("invalid response text")
    return text


def _required_text(value: dict[str, Any], field: str) -> str:
    text = _text(value, field)
    if not text:
        raise ValueError("required text is empty")
    return text


def _failure(operation: str, kind: FailureKind) -> Failure:
    return Failure(kind, "buffer", operation, f"Buffer {operation} failed with {kind.value}")


def _query_failure(operation: str, branch: str, empty: Output, kind: FailureKind) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _mutation_failure(
    operation: str, branch: str, empty: Output, kind: FailureKind
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind))


def _write_retry(operation: str, kind: FailureKind, delay: float = 0) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind), delay)
