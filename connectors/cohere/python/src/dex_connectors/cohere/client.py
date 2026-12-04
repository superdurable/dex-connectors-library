# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Cohere embedding and rerank calls with Go-compatible classification."""

import json
import math
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeVar

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import RetryPolicy as RetryPolicy
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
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

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import ANSWERED as ANSWERED
from ._generated.definitions import CHAT_DEFINITION as CHAT_DEFINITION
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    EMBED_DEFINITION as EMBED_DEFINITION,
)
from ._generated.definitions import (
    EMBED_OPERATION_ID as EMBED_OPERATION_ID,
)
from ._generated.definitions import (
    EMBEDDED as EMBEDDED,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    RANKED as RANKED,
)
from ._generated.definitions import (
    RERANK_DEFINITION as RERANK_DEFINITION,
)
from ._generated.definitions import (
    RERANK_OPERATION_ID as RERANK_OPERATION_ID,
)
from .models import (
    ChatInput,
    ChatMessage,
    ChatOutput,
    EmbedInput,
    EmbedOutput,
    RankedDocument,
    RerankInput,
    RerankOutput,
)

INPUT_TYPES = ("search_document", "search_query", "classification", "clustering")
_DEFAULT_BASE_URL = "https://api.cohere.com"
_DEFAULT_TIMEOUT_SECONDS = 30
_DEFAULT_MAX_RESPONSE_BYTES = 4_194_304
# Billed calls: three attempts within five minutes, as the manifest explains.

Output = TypeVar("Output")


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Cohere configuration is required")
        if credentials is None:
            raise ValueError("Cohere credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Cohere timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def chat(self) -> "ChatOperation":
        """Bind the text generation Query to this client."""
        return ChatOperation(self)

    def embed(self) -> "EmbedOperation":
        """Bind the embedding Query to this client."""
        return EmbedOperation(self)

    def rerank(self) -> "RerankOperation":
        """Bind the rerank Query to this client."""
        return RerankOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def invoke_json(
        self,
        call: Call,
        operation: str,
        path: str,
        payload: dict[str, Any],
        empty: Output,
        success: str,
        decode: Callable[[Any], Output],
    ) -> QueryAttempt[Output]:
        """POST one JSON request and classify it exactly like the Go invokeJSON helper."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are unavailable"
            )
        key = credentials.api_key.reveal()
        if not key or not is_header_safe_credential(key):
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "connection credentials are invalid"
            )
        try:
            request = self.http_client.build_request(
                "POST",
                self.base_url + path,
                content=json.dumps(payload).encode(),
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "Authorization": "Bearer " + key,
                },
            )
        except (httpx.HTTPError, ValueError, TypeError):
            return _failed(operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "request cannot be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "Cohere request failed", 0)
        try:
            status = response.status_code
            if status != 200:
                retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
                if status == 429:
                    return _retry(operation, FailureKind.RATE_LIMIT, "Cohere rate limit", retry_after)
                if status in (408, 409) or status >= 500:
                    return _retry(
                        operation, FailureKind.AVAILABILITY, "Cohere temporarily unavailable", retry_after
                    )
                if status in (401, 498):
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHENTICATION,
                        "Cohere rejected the API key",
                    )
                if status == 403:
                    return _failed(
                        operation,
                        PROVIDER_REJECTED,
                        empty,
                        FailureKind.AUTHORIZATION,
                        "Cohere denied the request",
                    )
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"Cohere rejected HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Cohere response exceeded configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "Cohere response interrupted", 0)
            try:
                value = decode(
                    json.loads(body.decode("utf-8", "replace"), parse_constant=_reject_non_json_number)
                )
            except (ValueError, TypeError, OverflowError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "Cohere returned unusable JSON"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


_GO_SPACE = (
    "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004"
    "\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
)


def _reject_non_json_number(token: str) -> None:
    raise ValueError("invalid JSON number")


class ChatOperation:
    """Generate one text reply. A repeated request can be billed again."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Cohere client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest's chat identity and billed-operation retry policy."""
        return CHAT_DEFINITION

    async def invoke(self, call: Call, input: ChatInput) -> QueryAttempt[ChatOutput]:
        """Validate and submit the conversation in its original order."""
        if (
            not isinstance(input, ChatInput)
            or not isinstance(input.model, str)
            or not input.model.strip(_GO_SPACE)
            or not isinstance(input.messages, (tuple, list))
            or not 1 <= len(input.messages) <= 100
            or type(input.max_tokens) is not int
            or not 0 <= input.max_tokens < 2**63
        ):
            return _failed(
                "chat",
                DEFECT,
                ChatOutput(),
                FailureKind.VALIDATION,
                "model, 1 to 100 messages, and nonnegative maxTokens are required",
            )
        messages = []
        for message in input.messages:
            if (
                not isinstance(message, ChatMessage)
                or message.role not in ("user", "assistant", "system")
                or not isinstance(message.content, str)
                or not message.content.strip(_GO_SPACE)
            ):
                return _failed(
                    "chat",
                    DEFECT,
                    ChatOutput(),
                    FailureKind.VALIDATION,
                    "messages require text and a supported role",
                )
            messages.append({"role": message.role, "content": message.content})
        payload: dict[str, Any] = {"model": input.model, "messages": messages}
        if input.max_tokens:
            payload["max_tokens"] = input.max_tokens
        return await self.client.invoke_json(
            call, "chat", "/v2/chat", payload, ChatOutput(), ANSWERED, _decode_chat
        )


def _decode_chat(document: Any) -> ChatOutput:
    reply = _object(document)
    message = _object(reply.get("message"))
    if (
        not isinstance(reply.get("id"), str)
        or not reply["id"]
        or not isinstance(reply.get("finish_reason"), str)
        or not reply["finish_reason"]
        or message.get("role") != "assistant"
        or not isinstance(message.get("content"), list)
    ):
        raise ValueError("incomplete chat reply")
    parts = []
    for raw_part in message["content"]:
        part = _object(raw_part)
        if part.get("type") != "text" or (part.get("text") is not None and not isinstance(part["text"], str)):
            raise ValueError("unsupported chat content")
        parts.append(part.get("text") or "")
    text = "".join(parts)
    if not text:
        raise ValueError("empty chat reply")
    return ChatOutput(reply["id"], text, reply["finish_reason"])


class EmbedOperation:
    """Embed texts as float vectors; a repeat may be billed again."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Cohere client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and the billed-operation retry policy."""
        return EMBED_DEFINITION

    async def invoke(self, call: Call, input: EmbedInput) -> QueryAttempt[EmbedOutput]:
        """Validate, send once, then select a branch or limited retry."""
        operation = EMBED_OPERATION_ID
        if (
            not isinstance(input, EmbedInput)
            or not isinstance(input.model, str)
            or not input.model.strip(_GO_SPACE)
            or not isinstance(input.texts, (tuple, list))
            or not 1 <= len(input.texts) <= 96
        ):
            return _failed(
                operation,
                DEFECT,
                EmbedOutput(),
                FailureKind.VALIDATION,
                "model and 1 to 96 texts are required",
            )
        if any(not isinstance(text, str) or not text.strip(_GO_SPACE) for text in input.texts):
            return _failed(operation, DEFECT, EmbedOutput(), FailureKind.VALIDATION, "texts must be nonempty")
        if input.input_type not in INPUT_TYPES:
            return _failed(operation, DEFECT, EmbedOutput(), FailureKind.VALIDATION, "unsupported input_type")
        payload = {
            "model": input.model,
            "texts": list(input.texts),
            "input_type": input.input_type,
            "embedding_types": ["float"],
        }
        expected = len(input.texts)
        return await self.client.invoke_json(
            call,
            operation,
            "/v2/embed",
            payload,
            EmbedOutput(),
            EMBEDDED,
            lambda document: _decode_embed(document, expected),
        )


class RerankOperation:
    """Rank documents against a query; a repeat may be billed again."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Cohere client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and the billed-operation retry policy."""
        return RERANK_DEFINITION

    async def invoke(self, call: Call, input: RerankInput) -> QueryAttempt[RerankOutput]:
        """Validate, send once, then select a branch or limited retry."""
        operation = RERANK_OPERATION_ID
        documents = input.documents if isinstance(input, RerankInput) else ()
        if (
            not isinstance(input, RerankInput)
            or not isinstance(input.model, str)
            or not isinstance(input.query, str)
            or not input.model.strip(_GO_SPACE)
            or not input.query.strip(_GO_SPACE)
            or not isinstance(documents, (tuple, list))
            or not 1 <= len(documents) <= 1000
            or type(input.top_n) is not int
            or not 0 <= input.top_n <= len(documents)
        ):
            return _failed(
                operation,
                DEFECT,
                RerankOutput(),
                FailureKind.VALIDATION,
                "model, query, 1 to 1000 documents, and valid topN are required",
            )
        if any(not isinstance(document, str) or not document.strip(_GO_SPACE) for document in documents):
            return _failed(
                operation, DEFECT, RerankOutput(), FailureKind.VALIDATION, "documents must be nonempty"
            )
        payload: dict[str, Any] = {"model": input.model, "query": input.query, "documents": list(documents)}
        if input.top_n:
            payload["top_n"] = input.top_n
        count = len(documents)
        return await self.client.invoke_json(
            call,
            operation,
            "/v2/rerank",
            payload,
            RerankOutput(),
            RANKED,
            lambda document: _decode_rerank(document, count),
        )


def _decode_embed(document: Any, expected: int) -> EmbedOutput:
    document = _object(document)
    embedding_id = document.get("id")
    vectors = _object(document.get("embeddings") or {}).get("float")
    if (
        not isinstance(embedding_id, str)
        or not embedding_id
        or not isinstance(vectors, list)
        or len(vectors) != expected
    ):
        raise ValueError
    decoded = []
    for vector in vectors:
        if not isinstance(vector, list) or not vector:
            raise ValueError("empty or invalid embedding vector")
        decoded.append(tuple(_number(value) for value in vector))
    return EmbedOutput(embedding_id, tuple(decoded))


def _decode_rerank(document: Any, count: int) -> RerankOutput:
    results = _object(document).get("results")
    if not isinstance(results, list):
        raise ValueError
    seen: set[int] = set()
    ranked = []
    for result in map(_object, results):
        index = result.get("index")
        if index is None:
            index = 0
        if type(index) is not int or not 0 <= index < count or index in seen:
            raise ValueError("invalid document index")
        seen.add(index)
        ranked.append(RankedDocument(index, _number(result.get("relevance_score"))))
    return RerankOutput(tuple(ranked))


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _object(value: Any) -> dict[str, Any]:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError("expected a Cohere response object")
    return {key.lower().replace("ſ", "s"): field for key, field in value.items()}


def _number(value: object) -> float:
    if value is None:
        return 0.0
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise ValueError("expected a finite Cohere number")
    return float(value)


Config.__doc__ = "Cohere HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Cohere API key, resolved anew for every provider attempt."
