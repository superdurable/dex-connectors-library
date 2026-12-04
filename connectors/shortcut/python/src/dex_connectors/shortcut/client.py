# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bounded Shortcut Story operations with Go-compatible outcomes."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, TypeVar
from urllib.parse import urlencode

import httpx
from dex_connectors.sdk import (
    Call,
    CallID,
    CredentialProvider,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    QueryAttempt,
    QueryDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.config import Config as Config
from ._generated.config import Credentials as Credentials
from ._generated.definitions import (
    CREATE_STORY_DEFINITION,
    DELETE_STORY_DEFINITION,
    GET_STORY_DEFINITION,
    SEARCH_STORIES_DEFINITION,
    UPDATE_STORY_DEFINITION,
)
from .models import (
    CreateStoryInput,
    DeleteStoryInput,
    DeleteStoryOutput,
    GetStoryInput,
    SearchStoriesInput,
    SearchStoriesOutput,
    StoryMetadata,
    UpdateStoryInput,
)

MAX_SAFE_STORY_ID = 9007199254740991


@dataclass(frozen=True, slots=True)
class _Exchange:
    """One bounded provider response or request failure."""

    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: str = ""


def _failure(kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "shortcut", "getStory", message)


def _branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[StoryMetadata]:
    return QueryAttempt.branch_result(branch, StoryMetadata(), Receipt(), _failure(kind, message))


def _retry(kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[StoryMetadata]:
    return QueryAttempt.retry(_failure(kind, message), delay)


def _valid_story_id(story_id: str) -> bool:
    return (
        isinstance(story_id, str)
        and bool(story_id)
        and story_id[0] != "0"
        and story_id.isascii()
        and story_id.isdecimal()
        and len(story_id) <= 16
        and int(story_id) <= MAX_SAFE_STORY_ID
    )


class Client:
    """Resolve an API token per call and execute Story operations."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None or credentials is None:
            raise ValueError("Shortcut configuration and credential source are required")
        if (
            config.timeout_seconds <= 0
            or type(config.max_response_bytes) is not int
            or config.max_response_bytes < 1
        ):
            raise ValueError("Shortcut request limits must be positive")
        self.base_url = validate_base_url(config.base_url).rstrip("/")
        self.max_response_bytes = config.max_response_bytes
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(config.timeout_seconds)
        self._owns_client = http_client is None

    def get_story(self) -> GetStoryOperation:
        """Bind the getStory Query to this client."""
        return GetStoryOperation(self)

    def search_stories(self) -> SearchStoriesOperation:
        """Bind the story search Query."""
        return SearchStoriesOperation(self)

    def create_story(self) -> CreateStoryOperation:
        """Bind the fenced create Mutation."""
        return CreateStoryOperation(self)

    def update_story(self) -> UpdateStoryOperation:
        """Bind the absolute update Mutation."""
        return UpdateStoryOperation(self)

    def delete_story(self) -> DeleteStoryOperation:
        """Bind the repeat-safe delete Mutation."""
        return DeleteStoryOperation(self)

    async def aclose(self) -> None:
        """Close the HTTP client when this client created it."""
        if self._owns_client:
            await self.http_client.aclose()

    async def _get(self, call: Call, story_id: str) -> _Exchange:
        return await self._request(call, "GET", "/stories/" + story_id)

    async def _request(
        self, call: Call, method: str, path: str, fields: dict[str, str | int | bool] | None = None
    ) -> _Exchange:
        try:
            credential = await self.credentials.resolve(call)
            token = credential.api_token.reveal()
        except (ValueError, LookupError, OSError, AttributeError):
            return _Exchange(error="credential")
        if not is_header_safe_credential(token):
            return _Exchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                json=fields,
                headers={"Accept": "application/json", "Shortcut-Token": token},
            )
            response, _ = await send_traced(self.http_client, request)
        except (ProviderTransportError, httpx.HTTPError, ValueError):
            return _Exchange(error="request")
        try:
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="too_large")
            except ProviderTransportError:
                return _Exchange(status=response.status_code, retry_after=retry_after, error="interrupted")
            return _Exchange(status=response.status_code, body=body, retry_after=retry_after)
        finally:
            await response.aclose()


class GetStoryOperation:
    """Read a Story's public ID, title, type, workflow state, and archived flag."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query contract."""
        return GET_STORY_DEFINITION

    async def invoke(self, call: Call, input: GetStoryInput) -> QueryAttempt[StoryMetadata]:
        """Classify Story lookup outcomes consistently with Go."""
        if not isinstance(input, GetStoryInput) or not _valid_story_id(input.story_id):
            return _branch(
                "defect",
                FailureKind.VALIDATION,
                "story ID must be a positive decimal ID within the safe integer range",
            )
        exchange = await self.client._get(call, input.story_id)
        if exchange.error == "credential":
            return _branch(
                "defect", FailureKind.AUTHENTICATION, "Shortcut credentials are unavailable or invalid"
            )
        if exchange.error == "request":
            return _retry(FailureKind.TRANSPORT, "Shortcut request failed")
        if exchange.status == 429:
            return _retry(FailureKind.RATE_LIMIT, "Shortcut rate limited the request", exchange.retry_after)
        if exchange.status == 408 or exchange.status >= 500:
            return _retry(
                FailureKind.AVAILABILITY, "Shortcut is temporarily unavailable", exchange.retry_after
            )
        if exchange.status == 404:
            return _branch("notFound", FailureKind.NOT_FOUND, "Shortcut did not find the story")
        if exchange.status != 200:
            return _branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"Shortcut rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Shortcut response exceeded the configured limit",
            )
        if exchange.error:
            return _retry(FailureKind.TRANSPORT, "Shortcut response was interrupted")
        try:
            story = _decode_story(json.loads(exchange.body), input.story_id)
        except (ValueError, TypeError):
            return _branch("invalidResponse", FailureKind.PROTOCOL, "Shortcut returned invalid story JSON")
        return QueryAttempt.branch_result("found", story, Receipt())


class SearchStoriesOperation:
    """Read one bounded search page of story summaries."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated search contract."""
        return SEARCH_STORIES_DEFINITION

    async def invoke(self, call: Call, input: SearchStoriesInput) -> QueryAttempt[SearchStoriesOutput]:
        """Validate the search and classify the result."""
        query = input.query.strip()
        page_size = input.page_size or 25
        if (
            not query
            or len(query.encode()) > 512
            or not 1 <= page_size <= 250
            or len(input.next.encode()) > 2048
        ):
            return _search_branch(
                "defect", FailureKind.VALIDATION, "Shortcut search query, page size, or cursor is invalid"
            )
        parameters = {"query": query, "detail": "slim", "page_size": str(page_size)}
        if input.next:
            parameters["next"] = input.next
        exchange = await self.client._request(
            call, "GET", "/search/stories?" + urlencode(sorted(parameters.items()))
        )
        if exchange.error == "credential":
            return _search_branch(
                "defect", FailureKind.AUTHENTICATION, "Shortcut credentials are unavailable"
            )
        if exchange.status == 429:
            return _search_retry(FailureKind.RATE_LIMIT, "Shortcut rate limited search", exchange.retry_after)
        if _is_retry_status(exchange):
            return _search_retry(
                FailureKind.AVAILABILITY, "Shortcut search is unavailable", exchange.retry_after
            )
        if exchange.status != 200:
            return _search_branch(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Shortcut rejected search"
            )
        if exchange.error == "too_large":
            return _search_branch(
                "invalidResponse",
                FailureKind.RESPONSE_TOO_LARGE,
                "Shortcut search exceeded the response limit",
            )
        if exchange.error:
            return _search_retry(FailureKind.TRANSPORT, "Shortcut search response was interrupted", 0)
        try:
            raw = json.loads(exchange.body)
            if not isinstance(raw, dict) or not isinstance(raw.get("data"), list):
                raise ValueError("story search data is missing")
            total = raw.get("total")
            cursor = raw.get("next")
            if total is None:
                total = 0
            if cursor is None:
                cursor = ""
            if type(total) is not int or not 0 <= total < 2**63 or not isinstance(cursor, str):
                raise ValueError("story search metadata is invalid")
            stories = tuple(_decode_story(story) for story in raw["data"])
        except (ValueError, TypeError):
            return _search_branch(
                "invalidResponse", FailureKind.PROTOCOL, "Shortcut returned invalid search JSON"
            )
        return QueryAttempt.branch_result("found", SearchStoriesOutput(stories, cursor, total), Receipt())


class CreateStoryOperation:
    """Create a story with a durable limit on possible sends."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated story creation contract."""
        return CREATE_STORY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateStoryInput) -> IdempotencyKey:
        """Correlate dispatch checkpoints with the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateStoryInput) -> MutationAttempt[StoryMetadata]:
        """Create a story or confirm a prior dispatch by reading its recorded ID."""
        operation = "createStory"
        name = input.name.strip()
        if (
            not name
            or len(name.encode()) > 512
            or not _valid_story_id(input.workflow_state_id)
            or input.story_type not in ("feature", "bug", "chore")
        ):
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "Shortcut story name, type, or workflow state ID is invalid",
                StoryMetadata(),
            )
        try:
            fence = Fence(
                call, CREATE_STORY_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.LOCAL_DEFECT,
                "Shortcut create checkpoint could not be initialized",
                StoryMetadata(),
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "Shortcut create checkpoint is unavailable"
            )
        provider_id = decision.marker.provider_id if decision.marker else ""
        if _valid_story_id(provider_id):
            reply = await self.client._get(call, provider_id)
            if reply.status == 200 and not reply.error:
                try:
                    story = _decode_story(json.loads(reply.body), provider_id)
                except (ValueError, TypeError):
                    story = None
                if story and (story.name, story.story_type, story.workflow_state_id) == (
                    name,
                    input.story_type,
                    input.workflow_state_id,
                ):
                    return MutationAttempt.branch_result(
                        "created", story, _story_receipt(call, story.story_id)
                    )
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _create_uncertain("Shortcut story creation cannot be confirmed", _story_receipt(call, ""))

        async def dispatch(_: datetime) -> _Exchange:
            return await self.client._request(
                call,
                "POST",
                "/stories",
                {
                    "name": name,
                    "story_type": input.story_type,
                    "workflow_state_id": int(input.workflow_state_id),
                },
            )

        try:
            reply = await fence.dispatch(dispatch)
        except (CheckpointError, InsufficientAttemptTimeError, TimeoutError):
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "Shortcut create dispatch could not be checkpointed"
            )
        prior_sends = decision.prior_send_upper_bound
        if reply.error == "credential" and not prior_sends:
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "Shortcut credentials are unavailable",
                StoryMetadata(),
            )
        if reply.status in (429, 503):
            await _record_resend(fence)
            return _mutation_retry(
                operation,
                FailureKind.RATE_LIMIT,
                "Shortcut temporarily refused story creation",
                reply.retry_after,
            )
        if reply.error or reply.status == 408 or reply.status >= 500:
            return _create_unknown(call, prior_sends, reply)
        if reply.status not in (200, 201):
            if not prior_sends and _is_definite_refusal(reply):
                await _record_resend(fence)
                return _mutation_branch(
                    operation,
                    "providerRejected",
                    FailureKind.PROVIDER_REJECTION,
                    "Shortcut rejected story creation",
                    StoryMetadata(),
                )
            return _create_unknown(call, prior_sends, reply)
        try:
            story = _decode_story(json.loads(reply.body))
        except (ValueError, TypeError):
            return _create_unknown(call, prior_sends, reply)
        try:
            await fence.record_provider_id(story.story_id)
        except CheckpointError:
            # The prior claim still prevents an uncheckpointed resend.
            pass
        return MutationAttempt.branch_result("created", story, _story_receipt(call, story.story_id))


class UpdateStoryOperation:
    """Replace selected story fields with absolute values."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated story update contract."""
        return UPDATE_STORY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateStoryInput) -> IdempotencyKey:
        """Identify this repeat-safe update by its Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateStoryInput) -> MutationAttempt[StoryMetadata]:
        """Send an absolute update and retry unknown outcomes."""
        operation = "updateStory"
        fields = _update_fields(input)
        if fields is None:
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "Shortcut story ID or update fields are invalid",
                StoryMetadata(),
            )
        reply = await self.client._request(call, "PUT", "/stories/" + input.story_id, fields)
        if _is_retry_status(reply):
            return _mutation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "Shortcut update is temporarily unavailable",
                reply.retry_after,
            )
        if reply.error == "credential":
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "Shortcut credentials are unavailable",
                StoryMetadata(),
            )
        if reply.status != 200:
            if _is_definite_refusal(reply):
                branch, kind = (
                    ("notFound", FailureKind.NOT_FOUND)
                    if reply.status == 404
                    else ("providerRejected", FailureKind.PROVIDER_REJECTION)
                )
                return _mutation_branch(
                    operation, branch, kind, "Shortcut rejected the update", StoryMetadata()
                )
            return _mutation_retry(
                operation, FailureKind.AVAILABILITY, "Shortcut update outcome is unknown", reply.retry_after
            )
        try:
            if reply.error:
                raise ValueError("interrupted story response")
            story = _decode_story(json.loads(reply.body), input.story_id)
        except (ValueError, TypeError):
            return _mutation_retry(operation, FailureKind.PROTOCOL, "Shortcut returned invalid story JSON")
        return MutationAttempt.branch_result("updated", story, _story_receipt(call, story.story_id))


class DeleteStoryOperation:
    """Delete one story by public ID."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated story deletion contract."""
        return DELETE_STORY_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteStoryInput) -> IdempotencyKey:
        """Identify this repeat-safe deletion by its Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteStoryInput) -> MutationAttempt[DeleteStoryOutput]:
        """Accept a definite missing story as success after a retry."""
        operation = "deleteStory"
        if not _valid_story_id(input.story_id):
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.VALIDATION,
                "Shortcut story ID is invalid",
                DeleteStoryOutput(),
            )
        reply = await self.client._request(call, "DELETE", "/stories/" + input.story_id)
        if _is_retry_status(reply):
            return _mutation_retry(
                operation,
                FailureKind.AVAILABILITY,
                "Shortcut delete is temporarily unavailable",
                reply.retry_after,
            )
        if reply.error == "credential":
            return _mutation_branch(
                operation,
                "defect",
                FailureKind.AUTHENTICATION,
                "Shortcut credentials are unavailable",
                DeleteStoryOutput(),
            )
        refused = _is_definite_refusal(reply)
        if reply.status == 404 and refused and (call.context.attempt if call.context else 1) == 1:
            return _mutation_branch(
                operation,
                "notFound",
                FailureKind.NOT_FOUND,
                "Shortcut did not find the story",
                DeleteStoryOutput(),
            )
        if reply.status == 204 or (reply.status == 404 and refused):
            return MutationAttempt.branch_result(
                "deleted", DeleteStoryOutput(input.story_id), _story_receipt(call, input.story_id)
            )
        if refused:
            return _mutation_branch(
                operation,
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                "Shortcut rejected the delete",
                DeleteStoryOutput(),
            )
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "Shortcut delete outcome is unknown", reply.retry_after
        )


_Output = TypeVar("_Output")
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


def _decode_story(raw: Any, expected_id: str = "") -> StoryMetadata:
    if not isinstance(raw, dict):
        raise ValueError("story is not an object")
    story_id = raw.get("id")
    state_id = raw.get("workflow_state_id")
    if (
        type(story_id) is not int
        or not 0 < story_id <= MAX_SAFE_STORY_ID
        or (expected_id and str(story_id) != expected_id)
        or type(state_id) is not int
        or not 0 < state_id <= MAX_SAFE_STORY_ID
        or not isinstance(raw.get("name"), str)
        or not raw["name"]
        or not isinstance(raw.get("story_type"), str)
        or not raw["story_type"]
        or type(raw.get("archived")) is not bool
    ):
        raise ValueError("story identity or fields missing")
    return StoryMetadata(str(story_id), raw["name"], raw["story_type"], str(state_id), raw["archived"])


def _update_fields(input: UpdateStoryInput) -> dict[str, str | int | bool] | None:
    if not _valid_story_id(input.story_id):
        return None
    fields: dict[str, str | int | bool] = {}
    if input.name:
        if not input.name.strip() or len(input.name.encode()) > 512:
            return None
        fields["name"] = input.name
    if input.workflow_state_id:
        if not _valid_story_id(input.workflow_state_id):
            return None
        fields["workflow_state_id"] = int(input.workflow_state_id)
    if input.archived is not None:
        fields["archived"] = input.archived
    return fields or None


def _is_retry_status(reply: _Exchange) -> bool:
    return reply.status in (408, 429) or reply.status >= 500 or reply.error == "request"


def _is_definite_refusal(reply: _Exchange) -> bool:
    if reply.error or reply.status not in _REFUSAL_STATUSES:
        return False
    try:
        raw = json.loads(reply.body)
    except ValueError:
        return False
    if not isinstance(raw, dict) or not isinstance(raw.get("message"), str) or not raw["message"]:
        return False
    story_id = raw.get("id")
    return story_id is None or (type(story_id) is int and story_id == 0)


def _search_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[SearchStoriesOutput]:
    return QueryAttempt.branch_result(
        branch, SearchStoriesOutput(), Receipt(), Failure(kind, "shortcut", "searchStories", message)
    )


def _search_retry(kind: FailureKind, message: str, delay: float) -> QueryAttempt[SearchStoriesOutput]:
    return QueryAttempt.retry(Failure(kind, "shortcut", "searchStories", message), delay)


def _mutation_branch(
    operation: str, branch: str, kind: FailureKind, message: str, output: _Output
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        branch, output, Receipt(), Failure(kind, "shortcut", operation, message)
    )


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[_Output]:
    return MutationAttempt.retry(Failure(kind, "shortcut", operation, message), delay)


def _story_receipt(call: Call, story_id: str) -> Receipt:
    return Receipt(
        call_id=call.id,
        idempotency_key=call.idempotency_key,
        provider="shortcut",
        provider_object_id=story_id,
    )


def _create_uncertain(message: str, receipt: Receipt) -> MutationAttempt[StoryMetadata]:
    return MutationAttempt.uncertain(
        StoryMetadata(), Failure(FailureKind.AVAILABILITY, "shortcut", "createStory", message), receipt
    )


def _create_unknown(call: Call, prior_sends: int, reply: _Exchange) -> MutationAttempt[StoryMetadata]:
    message = "Shortcut story creation outcome is unknown"
    if prior_sends + 1 < call.max_sends:
        return _mutation_retry("createStory", FailureKind.AVAILABILITY, message, reply.retry_after)
    return _create_uncertain(message, Receipt())


async def _record_resend(fence: Fence) -> None:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        # A missing checkpoint leaves the earlier send claim in place.
        pass
