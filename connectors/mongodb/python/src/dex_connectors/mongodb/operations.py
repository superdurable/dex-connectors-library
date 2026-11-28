# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""MongoDB read decisions matching the Go connector contract."""

import asyncio
import json
import re
from collections.abc import Mapping
from typing import Any

from bson import json_util
from bson.errors import BSONError, InvalidBSON
from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dns.exception import DNSException
from pymongo.asynchronous.command_cursor import AsyncCommandCursor
from pymongo.asynchronous.cursor import AsyncCursor
from pymongo.errors import (
    ConfigurationError,
    ConnectionFailure,
    InvalidOperation,
    OperationFailure,
    PyMongoError,
)

from ._generated.definitions import AGGREGATE_DOCUMENTS_DEFINITION, FIND_DOCUMENTS_DEFINITION
from .client import Client
from .models import AggregateDocumentsInput, DocumentSet, FindDocumentsInput

_COLLECTION_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*\Z")
_JAVASCRIPT_OPERATORS = frozenset(("$where", "$function", "$accumulator"))


_READ_STAGES = frozenset(
    (
        "$match",
        "$project",
        "$group",
        "$sort",
        "$limit",
        "$skip",
        "$unwind",
        "$addFields",
        "$count",
        "$lookup",
        "$facet",
        "$replaceRoot",
        "$replaceWith",
    )
)
_FORBIDDEN_PIPELINE_KEYS = _JAVASCRIPT_OPERATORS | {"$out", "$merge"}


def _has_forbidden_operator(value: object, forbidden: frozenset[str]) -> bool:
    if isinstance(value, Mapping):
        return any(
            key in forbidden or _has_forbidden_operator(child, forbidden) for key, child in value.items()
        )
    if isinstance(value, (list, tuple)):
        return any(_has_forbidden_operator(child, forbidden) for child in value)
    return False


def _stage_size(encoded: str) -> int:
    # Go's encoding/json escapes HTML characters and both Unicode line separators in marshaled stages.
    html_characters = sum(encoded.count(char) for char in "<>&")
    separators = encoded.count("\u2028") + encoded.count("\u2029")
    return len(encoded.encode("utf-8")) + 5 * html_characters + 3 * separators


def _valid_connection_uri(uri: str) -> bool:
    return (
        len(uri) <= 4096
        and not any(character in uri for character in "\x00\r\n")
        and uri.startswith(("mongodb://", "mongodb+srv://"))
    )


class _DocumentRead:
    _operation_name: str
    _success_branch: str
    _command_name: str

    def __init__(self, client: Client) -> None:
        self.client = client

    def _branch(
        self,
        branch: str,
        kind: FailureKind,
        message: str,
        output: DocumentSet | None = None,
    ) -> QueryAttempt[DocumentSet]:
        failure = Failure(kind, "mongodb", self._operation_name, message)
        return QueryAttempt.branch_result(branch, output or DocumentSet(), Receipt(), failure)

    def _retry(self, kind: FailureKind, message: str) -> QueryAttempt[DocumentSet]:
        return QueryAttempt.retry(Failure(kind, "mongodb", self._operation_name, message))

    async def _read_documents(
        self,
        call: Call,
        collection_name: str,
        command: dict[str, Any] | list[dict[str, Any]],
    ) -> QueryAttempt[DocumentSet]:
        try:
            credentials = await self.client.credentials.resolve(call)
        except Exception:
            return self._retry(FailureKind.TRANSPORT, "MongoDB credentials are unavailable")
        uri = credentials.connection_uri.reveal()
        if not _valid_connection_uri(uri):
            return self._branch("defect", FailureKind.AUTHENTICATION, "MongoDB connection URI is invalid")
        try:
            async with asyncio.timeout(self.client.config.timeout_seconds):
                async with self.client.create_driver(
                    uri,
                    serverSelectionTimeoutMS=int(self.client.config.timeout_seconds * 1000),
                    connectTimeoutMS=int(self.client.config.timeout_seconds * 1000),
                ) as provider_client:
                    collection = provider_client[self.client.config.database][collection_name]
                    cursor: AsyncCommandCursor[Any] | AsyncCursor[Any]
                    if isinstance(command, list):
                        cursor = await collection.aggregate(command)
                    else:
                        cursor = collection.find(command, limit=self.client.config.max_documents + 1)
                    result: list[dict[str, Any]] = []
                    encoded_bytes = 0
                    try:
                        async for document in cursor:
                            if len(result) >= self.client.config.max_documents:
                                return self._branch(
                                    "truncated",
                                    FailureKind.RESPONSE_TOO_LARGE,
                                    "MongoDB document count limit was reached",
                                    DocumentSet(tuple(result)),
                                )
                            try:
                                encoded = json_util.dumps(
                                    document,
                                    json_options=json_util.CANONICAL_JSON_OPTIONS,
                                    separators=(",", ":"),
                                    ensure_ascii=False,
                                )
                                decoded = json.loads(encoded)
                            except (TypeError, ValueError):
                                return self._branch(
                                    "invalidResponse",
                                    FailureKind.PROTOCOL,
                                    "MongoDB document encoding failed",
                                )
                            if uri in encoded:
                                return self._branch(
                                    "defect",
                                    FailureKind.AUTHENTICATION,
                                    "MongoDB response contained a credential",
                                )
                            encoded_bytes += len(encoded.encode("utf-8"))
                            if encoded_bytes > self.client.config.max_response_bytes:
                                return self._branch(
                                    "truncated",
                                    FailureKind.RESPONSE_TOO_LARGE,
                                    "MongoDB response byte limit was reached",
                                    DocumentSet(tuple(result)),
                                )
                            if not isinstance(decoded, dict):
                                return self._branch(
                                    "invalidResponse",
                                    FailureKind.PROTOCOL,
                                    "MongoDB document JSON was invalid",
                                )
                            result.append(decoded)
                    finally:
                        try:
                            await cursor.close()
                        except Exception:
                            pass  # The read decision is fixed; cursor cleanup is best effort.
                    return QueryAttempt.branch_result(
                        self._success_branch, DocumentSet(tuple(result)), Receipt()
                    )
        except (TimeoutError, ConnectionFailure):
            return self._retry(FailureKind.TRANSPORT, "MongoDB read was interrupted")
        except OperationFailure as error:
            labels = ("NetworkError", "NetworkTimeoutError", "ExceededTimeLimitError")
            if (
                error.code == 50
                or (error.details or {}).get("codeName") == "MaxTimeMSExpired"
                or any(error.has_error_label(label) for label in labels)
            ):
                return self._retry(FailureKind.TRANSPORT, "MongoDB read was interrupted")
            if error.has_error_label("RetryableReadError"):
                return self._retry(FailureKind.AVAILABILITY, "MongoDB read is temporarily unavailable")
            return self._branch(
                "providerRejected",
                FailureKind.PROVIDER_REJECTION,
                f"MongoDB rejected the {self._command_name} command",
            )
        except ConfigurationError as error:
            # pymongo raises SRV and TXT lookup failures as ConfigurationError from the dnspython error.
            if isinstance(error.__cause__, DNSException):
                return self._retry(FailureKind.TRANSPORT, "MongoDB DNS lookup failed")
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB connection URI was rejected")
        except (InvalidOperation, ValueError):
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB connection URI was rejected")
        except PyMongoError:
            return self._retry(FailureKind.TRANSPORT, "MongoDB read failed")
        except InvalidBSON:
            return self._branch("invalidResponse", FailureKind.PROTOCOL, "MongoDB document encoding failed")


class FindDocumentsOperation(_DocumentRead):
    """Read a bounded set of documents with a native asynchronous driver."""

    _operation_name = "findDocuments"
    _success_branch = "found"
    _command_name = "find"

    def definition(self) -> QueryDefinition:
        """Return the generated Query identity and branches."""
        return FIND_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: FindDocumentsInput) -> QueryAttempt[DocumentSet]:
        """Resolve the current URI, read once, and classify the definite outcome."""
        if (
            not _COLLECTION_NAME.fullmatch(input.collection)
            or (input.filter is not None and not isinstance(input.filter, dict))
            or _has_forbidden_operator(input.filter, _JAVASCRIPT_OPERATORS)
        ):
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB collection or filter is invalid")
        try:
            filter_json = json.dumps(
                input.filter if input.filter is not None else {}, separators=(",", ":"), allow_nan=False
            )
            if len(filter_json.encode("utf-8")) > 64 << 10:
                raise ValueError("filter too large")
            decoded_filter = json_util.loads(filter_json)
            if not isinstance(decoded_filter, dict):
                raise ValueError("filter must be a JSON object")
        except (BSONError, TypeError, ValueError, KeyError, OverflowError, RecursionError):
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB filter Extended JSON is invalid")
        return await self._read_documents(call, input.collection, decoded_filter)


class AggregateDocumentsOperation(_DocumentRead):
    """Run a read-only pipeline and return a bounded set of canonical Extended JSON documents."""

    _operation_name = "aggregateDocuments"
    _success_branch = "aggregated"
    _command_name = "aggregate"

    def definition(self) -> QueryDefinition:
        """Return the generated aggregation Query identity and branches."""
        return AGGREGATE_DOCUMENTS_DEFINITION

    async def invoke(self, call: Call, input: AggregateDocumentsInput) -> QueryAttempt[DocumentSet]:
        """Validate up to twenty read-only stages and append the server-side document bound."""
        if (
            not isinstance(input.collection, str) or not _COLLECTION_NAME.fullmatch(input.collection)
            or not 1 <= len(input.pipeline) <= 20
        ):
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB collection or pipeline is invalid")
        pipeline: list[dict[str, Any]] = []
        try:
            for stage in input.pipeline:
                if not isinstance(stage, dict) or len(stage) != 1 or not _READ_STAGES.issuperset(stage):
                    raise ValueError("unsupported stage")
                encoded = json.dumps(
                    stage, separators=(",", ":"), ensure_ascii=False, allow_nan=False, sort_keys=True,
                )
                if (
                    _has_forbidden_operator(stage, _FORBIDDEN_PIPELINE_KEYS)
                    or _stage_size(encoded) > 64 << 10
                ):
                    raise ValueError("invalid stage")
                decoded = json_util.loads(encoded)
                if not isinstance(decoded, dict):
                    raise ValueError("invalid Extended JSON")
                pipeline.append(decoded)
        except (BSONError, TypeError, ValueError, KeyError, OverflowError, RecursionError):
            return self._branch("defect", FailureKind.VALIDATION, "MongoDB aggregation stage is invalid")
        pipeline.append({"$limit": self.client.config.max_documents + 1})
        return await self._read_documents(call, input.collection, pipeline)


__all__ = ["AggregateDocumentsOperation", "FindDocumentsOperation"]
