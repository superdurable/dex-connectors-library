# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Bucket lifecycle and object metadata operations for Cloud Storage."""

from __future__ import annotations

import json
import re
from datetime import datetime
from functools import partial
from hashlib import sha256
from typing import Any, TypeVar
from urllib.parse import quote, urlencode

from dex_connectors.sdk import (
    Call,
    CallID,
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
    WriteWindowTimeoutError,
)

from ._generated import definitions
from .client import Client, Exchange
from .models import (
    Bucket,
    BucketsPage,
    CreateBucketInput,
    DeleteBucketInput,
    DeletedBucket,
    DeletedObject,
    DeleteObjectInput,
    GetBucketInput,
    ListBucketsInput,
    Object,
    UpdateBucketLabelsInput,
    UpdateObjectMetadataInput,
)
from .operations import _branch, _document, _failure, _object, _read_failure, _valid_bucket, _valid_generation
from .operations import _valid_name as _valid_object_name

_PROJECT = re.compile(r"[A-Za-z0-9][A-Za-z0-9:._-]{0,127}")
_PROJECT_NUMBER = re.compile(r"[1-9][0-9]{0,19}")
_LABEL_KEY = re.compile(r"[a-z][a-z0-9_-]{0,62}")
_MEDIA_TOKEN = r"[!#$%&'*+.^_`|~0-9A-Za-z-]+"
_MEDIA_TYPE = re.compile(
    rf"[ \t]*{_MEDIA_TOKEN}(?:/{_MEDIA_TOKEN})?[ \t]*"
    rf'(?:;[ \t]*{_MEDIA_TOKEN}[ \t]*=[ \t]*(?:{_MEDIA_TOKEN}|"(?:[^"\\]|\\.)*")[ \t]*)*;?[ \t]*'
)
_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})
_Output = TypeVar("_Output")


class ListBucketsOperation:
    """List one bounded page of bucket identities."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated bucket listing Query."""
        return definitions.LIST_BUCKETS_DEFINITION

    async def invoke(self, call: Call, input: ListBucketsInput) -> QueryAttempt[BucketsPage]:
        """List buckets for the selected project and optional prefix."""
        operation = "listBuckets"
        empty = BucketsPage()
        if (
            not _PROJECT.fullmatch(input.project)
            or type(input.page_size) is not int
            or not 0 <= input.page_size <= 1000
            or not _valid_text(input.prefix, 1024)
            or not _valid_text(input.page_token, 4096)
        ):
            return _branch(operation, "defect", FailureKind.VALIDATION, "bucket page input is invalid", empty)
        limit = input.page_size or 100
        query = {"project": input.project, "maxResults": str(limit)}
        if input.prefix:
            query["prefix"] = input.prefix
        if input.page_token:
            query["pageToken"] = input.page_token
        response = await self.client.request(call, "/storage/v1/b?" + urlencode(sorted(query.items())))
        failed = _read_failure(operation, response, empty)
        if failed is not None:
            return failed
        try:
            result = _bucket_page(response.body, limit)
        except (ValueError, RecursionError):
            return _branch(
                operation,
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned an invalid bucket page",
                empty,
            )
        return QueryAttempt.branch_result("listed", result, Receipt())


class GetBucketOperation:
    """Read metadata for one bucket."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated bucket lookup Query."""
        return definitions.GET_BUCKET_DEFINITION

    async def invoke(self, call: Call, input: GetBucketInput) -> QueryAttempt[Bucket]:
        """Project bucket identity and location without policy fields."""
        operation = "getBucket"
        empty = Bucket()
        if not _valid_bucket(input.name):
            return _branch(operation, "defect", FailureKind.VALIDATION, "bucket name is invalid", empty)
        response = await self.client.request(call, _bucket_path(input.name))
        if response.status == 404 and not response.error:
            return _branch(
                operation, "notFound", FailureKind.PROVIDER_REJECTION, "bucket was not found", empty
            )
        failed = _read_failure(operation, response, empty)
        if failed is not None:
            return failed
        result = _bucket(_document(response.body))
        if result is None or result.name != input.name or not result.location:
            return _branch(
                operation,
                "invalidResponse",
                FailureKind.PROTOCOL,
                "Google returned invalid bucket metadata",
                empty,
            )
        return QueryAttempt.branch_result("found", result, Receipt())


class CreateBucketOperation:
    """Create a bucket and reconcile interrupted responses by its request label."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated limited-dispatch creation Mutation."""
        return definitions.CREATE_BUCKET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateBucketInput) -> IdempotencyKey:
        """Use the stable Dex call ID to identify creation attempts."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateBucketInput) -> MutationAttempt[Bucket]:
        """Require matching project and request label before confirming creation."""
        if (
            not _PROJECT_NUMBER.fullmatch(input.project_number)
            or not _valid_bucket(input.name)
            or not 0 <= _utf8_size(input.location) <= 63
        ):
            return _mutation_branch(
                "createBucket", Bucket(), "defect", FailureKind.VALIDATION, "bucket creation input is invalid"
            )
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return _mutation_branch(
                "createBucket",
                Bucket(),
                "defect",
                FailureKind.LOCAL_DEFECT,
                "bucket dispatch fence could not be constructed",
            )
        marker = sha256(str(call.id).encode()).hexdigest()[:32]
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return _create_retry("bucket dispatch checkpoint is unreadable")
        if decision.kind in (DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED):
            recovered, inconclusive = await _read_back(self.client, call, input, marker)
            if recovered is not None:
                return MutationAttempt.branch_result("created", recovered, Receipt())
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return _uncertain()
            if inconclusive:
                return _create_retry("bucket creation cannot yet be confirmed")
        payload: dict[str, Any] = {"name": input.name, "labels": {"dex_request_id": marker}}
        if input.location:
            payload["location"] = input.location
        path = "/storage/v1/b?" + urlencode({"project": input.project_number})
        try:
            response = await fence.dispatch(
                partial(_dispatch_create, self.client, call, path, _json(payload))
            )
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return _create_retry("bucket creation was not dispatched")
        except WriteWindowTimeoutError as error:
            response = Exchange(status=error.observed_status or 0, error="read")
        return await _resolve_create(
            self.client,
            call,
            input,
            marker,
            fence,
            decision.prior_send_upper_bound,
            response,
        )


class UpdateBucketLabelsOperation:
    """Set explicit labels on one bucket."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated bucket label Mutation."""
        return definitions.UPDATE_BUCKET_LABELS_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateBucketLabelsInput) -> IdempotencyKey:
        """Use the stable Dex identity for the repeatable patch."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateBucketLabelsInput) -> MutationAttempt[Bucket]:
        """Confirm that the provider returned the requested label map."""
        operation = "updateBucketLabels"
        empty = Bucket()
        labels = input.labels or {}
        if (
            not _valid_bucket(input.name)
            or not 1 <= len(labels) <= 64
            or any(
                not _LABEL_KEY.fullmatch(key) or not 0 <= _utf8_size(value) <= 63
                for key, value in labels.items()
            )
        ):
            return _mutation_branch(
                operation, empty, "defect", FailureKind.VALIDATION, "bucket labels input is invalid"
            )
        response = await self.client.request(
            call,
            _bucket_path(input.name),
            method="PATCH",
            body=_json({"labels": labels}),
            content_type="application/json",
        )
        failed = _patch_failure(operation, empty, response)
        if failed is not None:
            return failed
        document = _document(response.body)
        result = _bucket(document)
        if (
            result is None
            or document is None
            or result.name != input.name
            or not result.location
            or not _matching_map(
                document.get("labels"),
                labels,
            )
        ):
            return _mutation_retry(operation, FailureKind.PROTOCOL, "Google returned invalid bucket metadata")
        return MutationAttempt.branch_result("updated", result, Receipt())


class UpdateObjectMetadataOperation:
    """Set selected object metadata without altering the stored object content."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated object metadata Mutation."""
        return definitions.UPDATE_OBJECT_METADATA_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateObjectMetadataInput) -> IdempotencyKey:
        """Use the stable Dex call ID for retries of the patch."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UpdateObjectMetadataInput) -> MutationAttempt[Object]:
        """Confirm returned identity, generation, and any requested metadata values."""
        operation = "updateObjectMetadata"
        empty = Object()
        metadata = input.metadata or {}
        if (
            not _valid_bucket(input.bucket)
            or not _safe_object_name(input.name)
            or (not input.content_type and not metadata)
            or len(metadata) > 128
            or (input.content_type and not _valid_media_type(input.content_type))
            or any(
                not key or not _valid_text(key, 128) or not _valid_text(value, 1024)
                for key, value in metadata.items()
            )
        ):
            return _mutation_branch(
                operation, empty, "defect", FailureKind.VALIDATION, "object metadata input is invalid"
            )
        payload: dict[str, Any] = {}
        if input.content_type:
            payload["contentType"] = input.content_type
        if metadata:
            payload["metadata"] = metadata
        response = await self.client.request(
            call,
            _object_path(input.bucket, input.name),
            method="PATCH",
            body=_json(payload),
            content_type="application/json",
        )
        failed = _patch_failure(operation, empty, response)
        if failed is not None:
            return failed
        document = _document(response.body)
        value = _object(document, input.name)
        content_type = document.get("contentType") if document is not None else None
        confirmed_metadata = _string_map(document.get("metadata")) if document is not None else None
        if (
            value is None
            or document is None
            or (content_type is not None and not isinstance(content_type, str))
            or (input.content_type and content_type != input.content_type)
            or confirmed_metadata is None
            or (metadata and confirmed_metadata != metadata)
        ):
            return _mutation_retry(operation, FailureKind.PROTOCOL, "Google returned invalid object metadata")
        return MutationAttempt.branch_result("updated", value, Receipt())


class DeleteBucketOperation:
    """Delete an empty bucket or confirm that it is already absent."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated bucket deletion Mutation."""
        return definitions.DELETE_BUCKET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteBucketInput) -> IdempotencyKey:
        """Use a stable call ID across deletion retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteBucketInput) -> MutationAttempt[DeletedBucket]:
        """Return deleted only when the provider confirms absence."""
        operation = "deleteBucket"
        if not _valid_bucket(input.name):
            return _mutation_branch(
                operation, DeletedBucket(), "defect", FailureKind.VALIDATION, "bucket name is invalid"
            )
        response = await self.client.request(call, _bucket_path(input.name), method="DELETE")
        return _delete_result(operation, DeletedBucket(), DeletedBucket(input.name), response)


class DeleteObjectOperation:
    """Delete an object, optionally targeting an immutable generation."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated object deletion Mutation."""
        return definitions.DELETE_OBJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteObjectInput) -> IdempotencyKey:
        """Use a stable call ID across deletion retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteObjectInput) -> MutationAttempt[DeletedObject]:
        """Confirm absence while preserving the generation constraint on retries."""
        operation = "deleteObject"
        if (
            not _valid_bucket(input.bucket)
            or not _safe_object_name(input.name)
            or (input.generation and not _valid_generation(input.generation))
        ):
            return _mutation_branch(
                operation,
                DeletedObject(),
                "defect",
                FailureKind.VALIDATION,
                "object deletion input is invalid",
            )
        path = _object_path(input.bucket, input.name)
        if input.generation:
            path += "?" + urlencode({"generation": input.generation})
        response = await self.client.request(call, path, method="DELETE")
        return _delete_result(operation, DeletedObject(), DeletedObject(input.bucket, input.name), response)


def _definite_refusal(response: Exchange) -> bool:
    if response.status not in _REFUSAL_STATUSES:
        return False
    document = _document(response.body)
    if document is None or document.get("id") is not None or document.get("name") is not None:
        return False
    error = document.get("error")
    if not isinstance(error, dict):
        return False
    code, message = error.get("code"), error.get("message")
    return type(code) is int and code == response.status and isinstance(message, str) and bool(message)


def _mutation_branch(
    operation: str,
    empty: _Output,
    branch: str,
    kind: FailureKind,
    message: str,
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _mutation_retry(
    operation: str, kind: FailureKind, message: str, delay: float = 0
) -> MutationAttempt[Any]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _credential_failure(operation: str, empty: _Output, response: Exchange) -> MutationAttempt[_Output]:
    if response.status:
        return _mutation_retry(
            operation, FailureKind.AVAILABILITY, "Google write response cannot be confirmed"
        )
    return _mutation_branch(
        operation,
        empty,
        "defect",
        FailureKind.AUTHENTICATION,
        "connection credentials are unavailable or invalid",
    )


def _patch_failure(operation: str, empty: _Output, response: Exchange) -> MutationAttempt[_Output] | None:
    if response.error == "credential":
        return _credential_failure(operation, empty, response)
    if response.error or response.status == 429 or response.status >= 500:
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Google patch is temporarily unavailable",
            response.retry_after,
        )
    if response.status == 200:
        return None
    if not _definite_refusal(response):
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Google response does not prove refusal",
            response.retry_after,
        )
    if response.status == 404:
        return _mutation_branch(
            operation, empty, "notFound", FailureKind.PROVIDER_REJECTION, "resource was not found"
        )
    return _mutation_branch(
        operation,
        empty,
        "providerRejected",
        FailureKind.PROVIDER_REJECTION,
        f"Google rejected HTTP {response.status}",
    )


def _delete_result(
    operation: str, empty: _Output, deleted: _Output, response: Exchange
) -> MutationAttempt[_Output]:
    if response.error == "credential":
        return _credential_failure(operation, empty, response)
    if response.error:
        return _mutation_retry(operation, FailureKind.TRANSPORT, "Google deletion request failed")
    if response.status == 204 or (response.status == 404 and _definite_refusal(response)):
        return MutationAttempt.branch_result("deleted", deleted, Receipt())
    if response.status == 429:
        return _mutation_retry(
            operation, FailureKind.RATE_LIMIT, "Google rate limited the deletion", response.retry_after
        )
    if response.status == 408 or response.status >= 500:
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Google deletion is temporarily unavailable",
            response.retry_after,
        )
    if not _definite_refusal(response):
        return _mutation_retry(
            operation,
            FailureKind.AVAILABILITY,
            "Google deletion response does not prove refusal",
            response.retry_after,
        )
    return _mutation_branch(
        operation,
        empty,
        "providerRejected",
        FailureKind.PROVIDER_REJECTION,
        f"Google rejected HTTP {response.status}",
    )


async def _dispatch_create(client: Client, call: Call, path: str, payload: bytes, _: datetime) -> Exchange:
    return await client.request(call, path, method="POST", body=payload, content_type="application/json")


async def _resolve_create(
    client: Client,
    call: Call,
    input: CreateBucketInput,
    marker: str,
    fence: Fence,
    prior: int,
    response: Exchange,
) -> MutationAttempt[Bucket]:
    at_cap = prior + 1 >= call.max_sends
    if response.error == "credential":
        if prior or response.status:
            return (
                _uncertain()
                if at_cap
                else _create_retry("credentials became unavailable after a possible send")
            )
        if not await _record_resend(fence):
            return _create_retry("credential failure could not be checkpointed")
        return _credential_failure("createBucket", Bucket(), response)
    if response.status in (429, 503):
        if not await _record_resend(fence):
            return _create_retry("bucket retry could not be checkpointed")
        return _mutation_retry(
            "createBucket", FailureKind.RATE_LIMIT, "Google deferred bucket creation", response.retry_after
        )
    if response.status == 409:
        bucket, _ = await _read_back(client, call, input, marker)
        if bucket is not None:
            return MutationAttempt.branch_result("created", bucket, Receipt())
        return (
            _uncertain()
            if at_cap
            else _create_retry("bucket creation cannot be confirmed after conflict", response.retry_after)
        )
    if response.error or response.status == 408 or response.status >= 500:
        return (
            _uncertain()
            if at_cap
            else _create_retry("bucket creation outcome is unknown", response.retry_after)
        )
    if response.status not in (200, 201):
        if not _definite_refusal(response) or prior:
            return (
                _uncertain()
                if at_cap
                else _create_retry("bucket response does not prove refusal", response.retry_after)
            )
        if not await _record_resend(fence):
            return _create_retry("bucket refusal checkpoint is unavailable")
        return _mutation_branch(
            "createBucket",
            Bucket(),
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Google rejected HTTP {response.status}",
        )
    bucket, _ = _confirm_bucket(response.body, input, marker)
    if bucket is not None:
        return MutationAttempt.branch_result("created", bucket, Receipt())
    return (
        _uncertain()
        if at_cap
        else _mutation_retry(
            "createBucket", FailureKind.PROTOCOL, "Google returned invalid bucket creation metadata"
        )
    )


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _create_retry(message: str, delay: float = 0) -> MutationAttempt[Bucket]:
    return _mutation_retry("createBucket", FailureKind.AVAILABILITY, message, delay)


def _uncertain() -> MutationAttempt[Bucket]:
    return MutationAttempt.uncertain(
        Bucket(),
        _failure(
            "createBucket", FailureKind.TRANSPORT, "bucket creation could not be confirmed after the send cap"
        ),
        Receipt(),
    )


async def _read_back(
    client: Client, call: Call, input: CreateBucketInput, marker: str
) -> tuple[Bucket | None, bool]:
    response = await client.request(call, _bucket_path(input.name))
    if response.status == 404 and not response.error:
        return None, False
    if response.status != 200 or response.error:
        return None, True
    return _confirm_bucket(response.body, input, marker)


def _confirm_bucket(body: bytes, input: CreateBucketInput, marker: str) -> tuple[Bucket | None, bool]:
    document = _document(body)
    bucket = _bucket(document)
    if bucket is None or bucket.name != input.name or document is None:
        return None, True
    labels = document.get("labels")
    if labels is not None and (
        not isinstance(labels, dict)
        or any(value is not None and not isinstance(value, str) for value in labels.values())
    ):
        return None, True
    if (
        bucket.project_number == input.project_number
        and isinstance(labels, dict)
        and labels.get("dex_request_id") == marker
    ):
        return bucket, False
    return None, False


def _matching_map(value: Any, expected: dict[str, str]) -> bool:
    return _string_map(value) == expected


def _string_map(value: Any) -> dict[str, str] | None:
    if value is None:
        return {}
    if not isinstance(value, dict) or any(
        entry is not None and not isinstance(entry, str) for entry in value.values()
    ):
        return None
    return {key: entry or "" for key, entry in value.items()}


def _bucket(value: Any) -> Bucket | None:
    if not isinstance(value, dict):
        return None
    fields = (value.get("name"), value.get("location"), value.get("projectNumber"))
    if any(field is not None and not isinstance(field, str) for field in fields):
        return None
    name, location, project = fields
    return Bucket(name or "", location or "", project or "")


def _bucket_page(body: bytes, limit: int) -> BucketsPage:
    document = json.loads(body)
    if document is None:
        document = {}
    if not isinstance(document, dict):
        raise ValueError("invalid bucket page JSON")
    entries = document.get("items")
    cursor = document.get("nextPageToken")
    entries = [] if entries is None else entries
    cursor = "" if cursor is None else cursor
    if not isinstance(entries, list) or len(entries) > limit or not _valid_text(cursor, 4096):
        raise ValueError("invalid bucket page bounds")
    buckets: list[Bucket] = []
    for entry in entries:
        bucket = _bucket(entry)
        if bucket is None or not _valid_bucket(bucket.name) or not bucket.location:
            raise ValueError("invalid bucket identity")
        buckets.append(bucket)
    return BucketsPage(tuple(buckets), cursor)


def _valid_media_type(value: str) -> bool:
    return "\r" not in value and "\n" not in value and _MEDIA_TYPE.fullmatch(value) is not None


def _utf8_size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _valid_text(value: object, maximum: int) -> bool:
    return (
        isinstance(value, str)
        and 0 <= _utf8_size(value) <= maximum
        and "\r" not in value
        and "\n" not in value
    )


def _safe_object_name(value: str) -> bool:
    return _utf8_size(value) >= 0 and _valid_object_name(value)


def _json(value: dict[str, Any]) -> bytes:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def _bucket_path(name: str) -> str:
    return "/storage/v1/b/" + quote(name, safe="")


def _object_path(bucket: str, name: str) -> str:
    return _bucket_path(bucket) + "/o/" + quote(name, safe=":@&=+$")
