# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""S3 account, folder, and binary object operations."""

from __future__ import annotations

import asyncio
import base64
import re
import xml.etree.ElementTree as ET
from collections.abc import Awaitable, Callable
from dataclasses import replace
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Generic, TypeVar
from urllib.parse import quote

import httpx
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

from ._generated import definitions, models
from .client import Client, Response, Session, _CredentialUnavailableError, validate_bucket, validate_key
from .operations import (
    _classify,
    _credential_echo,
    _credentials_retry_failure,
    _error_code,
    _list_page,
    _metadata,
    _parse_media_type,
    _printable,
    _safe_header,
    _strip_xml_namespaces,
    failure,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REGION = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?")
_TOKEN = re.compile(r"[!-~]*")


class _Operation(Generic[_Input, _Output]):
    def __init__(self, client: Client) -> None:
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated query definition."""
        return self.contract


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Return the stable invocation ID shared by retries."""
        return IdempotencyKey(call_id)


class ListBucketsOperation(_Query[models.ListBucketsInput, models.ListBucketsOutput]):
    """List one page of buckets in the connected account."""

    contract = definitions.LIST_BUCKETS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListBucketsInput
    ) -> QueryAttempt[models.ListBucketsOutput]:
        """Read bucket names, creation dates, and available Regions."""
        empty = models.ListBucketsOutput()
        max_buckets = input.max_buckets or 100
        if (
            not 1 <= max_buckets <= 10000
            or len(input.prefix.encode()) > 63
            or len(input.continuation_token.encode()) > 1024
        ):
            return _query_defect(call, empty, "bucket listing parameters are invalid")
        query = {"max-buckets": str(max_buckets)}
        if input.prefix:
            query["prefix"] = input.prefix
        if input.continuation_token:
            query["continuation-token"] = input.continuation_token

        def decode(
            response: Response, session: Session, receipt: Receipt
        ) -> QueryAttempt[models.ListBucketsOutput]:
            if response.is_too_large:
                return _query_error(
                    call,
                    "invalidResponse",
                    empty,
                    Receipt(),
                    FailureKind.RESPONSE_TOO_LARGE,
                    "S3 bucket list exceeds maxResponseBytes",
                )
            try:
                if _credential_echo(response.body.decode(), session, True):
                    raise ValueError("S3 bucket list contains connection credentials")
                return QueryAttempt.branch_result("listed", _bucket_page(response.body, max_buckets), receipt)
            except (UnicodeDecodeError, ValueError):
                return _query_error(
                    call,
                    "invalidResponse",
                    empty,
                    Receipt(),
                    FailureKind.PROTOCOL,
                    "S3 returned an invalid bucket list",
                )

        return await _read(self.client, call, empty, "", None, query, "bucket listing", decode)


class ListFoldersOperation(_Query[models.ListFoldersInput, models.ListFoldersOutput]):
    """List one page of immediate child prefixes."""

    contract = definitions.LIST_FOLDERS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListFoldersInput
    ) -> QueryAttempt[models.ListFoldersOutput]:
        """Return full child prefixes and the next continuation token."""
        empty = models.ListFoldersOutput()
        max_keys = input.max_keys or self.client.config.list_page_size
        try:
            bucket = self.client.bucket(input.bucket)
            validate_key(input.parent_prefix, "parentPrefix", allow_empty=True)
            if input.parent_prefix and not input.parent_prefix.endswith("/"):
                raise ValueError("parentPrefix must end with a slash")
            if len(input.continuation_token) > 4096 or not _TOKEN.fullmatch(input.continuation_token):
                raise ValueError("continuation token is invalid")
            if not 1 <= max_keys <= 1000:
                raise ValueError("maxKeys must be 1 to 1000")
        except ValueError as error:
            return _query_defect(call, empty, str(error))
        value = models.ListFoldersOutput(bucket=bucket, parent_prefix=input.parent_prefix)
        query = _folder_query(input.parent_prefix, max_keys)
        query["delimiter"] = "/"
        if input.continuation_token:
            query["continuation-token"] = input.continuation_token

        def decode(
            response: Response, session: Session, receipt: Receipt
        ) -> QueryAttempt[models.ListFoldersOutput]:
            if response.is_too_large:
                return _query_error(
                    call,
                    "invalidResponse",
                    value,
                    receipt,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "S3 folder list exceeds maxResponseBytes",
                )
            try:
                page = _folder_page(response, session, bucket, input.parent_prefix)
            except ValueError:
                return _query_error(
                    call,
                    "invalidResponse",
                    value,
                    receipt,
                    FailureKind.PROTOCOL,
                    "S3 returned an invalid folder list",
                )
            output = replace(
                value,
                folders=page.common_prefixes,
                is_truncated=page.is_truncated,
                next_continuation_token=page.next_continuation_token,
            )
            if any(
                not folder.startswith(input.parent_prefix) or not folder.endswith("/")
                for folder in output.folders
            ):
                return _query_error(
                    call,
                    "invalidResponse",
                    output,
                    receipt,
                    FailureKind.PROTOCOL,
                    "S3 returned a folder outside the parent prefix",
                )
            if not output.folders and not output.is_truncated:
                return _query_error(
                    call,
                    "notFound",
                    output,
                    receipt,
                    FailureKind.NOT_FOUND,
                    "no child folder matched the parent prefix",
                )
            return QueryAttempt.branch_result("listed", output, receipt)

        return await _read(
            self.client, call, empty, bucket, None, query, "folder listing", decode, identity=value
        )


class GetObjectBytesOperation(_Query[models.GetObjectBytesInput, models.ObjectBytes]):
    """Read one complete object as base64 without text decoding."""

    contract = definitions.GET_OBJECT_BYTES_DEFINITION

    async def invoke(self, call: Call, input: models.GetObjectBytesInput) -> QueryAttempt[models.ObjectBytes]:
        """Return bounded bytes and safe metadata, or a typed rejection."""
        empty = models.ObjectBytes()
        try:
            bucket = self.client.bucket(input.bucket)
            validate_key(input.key)
        except ValueError as error:
            return _query_defect(call, empty, str(error))
        value = models.ObjectBytes(bucket=bucket, key=input.key)
        limit = self.client.config.max_response_bytes

        def decode(
            response: Response, session: Session, receipt: Receipt
        ) -> QueryAttempt[models.ObjectBytes]:
            declared_length = response.header("content-length")
            length = int(declared_length) if re.fullmatch(r"[0-9]{1,19}", declared_length) else None
            if length is not None and length > (1 << 63) - 1:
                length = None
            output = replace(
                value,
                content_type=_safe_header(response, "content-type", session),
                e_tag=_safe_header(response, "etag", session),
                version_id=_safe_header(response, "x-amz-version-id", session),
                last_modified=_http_time(response.header("last-modified")),
            )
            if response.is_too_large or (length is not None and length > limit):
                if length is not None and length > limit:
                    output = replace(output, size_bytes=length)
                return _query_error(
                    call,
                    "tooLarge",
                    output,
                    receipt,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "object exceeds maxResponseBytes",
                )
            if length is not None and length != len(response.body):
                return _query_error(
                    call,
                    "invalidResponse",
                    output,
                    receipt,
                    FailureKind.PROTOCOL,
                    "S3 returned an incomplete object",
                )
            if any(
                secret and secret.encode() in response.body
                for secret in (session.secret_access_key, session.session_token)
            ):
                return _query_error(
                    call,
                    "invalidResponse",
                    output,
                    receipt,
                    FailureKind.PROTOCOL,
                    "object contains connection credentials",
                )
            return QueryAttempt.branch_result(
                "read",
                replace(
                    output, size_bytes=len(response.body), bytes=base64.b64encode(response.body).decode()
                ),
                receipt,
            )

        return await _read(
            self.client,
            call,
            empty,
            bucket,
            input.key,
            {},
            "object bytes read",
            decode,
            identity=value,
            limit=limit,
        )


class DeleteBucketOperation(_Mutation[models.DeleteBucketInput, models.DeletedBucket]):
    """Delete one empty S3 bucket."""

    contract = definitions.DELETE_BUCKET_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteBucketInput
    ) -> MutationAttempt[models.DeletedBucket]:
        """Treat an explicit NoSuchBucket response as an absent bucket."""
        empty = models.DeletedBucket()
        try:
            bucket = self.client.bucket(input.bucket)
        except ValueError as error:
            return _mutation_defect(call, empty, str(error))
        return await _write(
            self.client,
            call,
            empty,
            models.DeletedBucket(bucket),
            "DELETE",
            bucket,
            None,
            "bucket deletion",
            "deleted",
            absent_bucket=True,
        )


class CreateFolderOperation(_Mutation[models.CreateFolderInput, models.CreatedFolder]):
    """Create the empty S3 object that marks a prefix as a folder."""

    contract = definitions.CREATE_FOLDER_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateFolderInput
    ) -> MutationAttempt[models.CreatedFolder]:
        """Ensure the slash-terminated folder marker exists."""
        empty = models.CreatedFolder()
        try:
            bucket, prefix = _folder_location(self.client, input.bucket, input.prefix)
        except ValueError as error:
            return _mutation_defect(call, empty, str(error))
        return await _write(
            self.client,
            call,
            empty,
            models.CreatedFolder(bucket, prefix),
            "PUT",
            bucket,
            prefix,
            "folder marker write",
            "created",
            headers={"content-type": "application/x-directory"},
            body=b"",
        )


class DeleteObjectOperation(_Mutation[models.DeleteObjectInput, models.DeletedObject]):
    """Delete the current object at one exact location."""

    contract = definitions.DELETE_OBJECT_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteObjectInput
    ) -> MutationAttempt[models.DeletedObject]:
        """Return the bucket and key acknowledged by S3."""
        empty = models.DeletedObject()
        try:
            bucket = self.client.bucket(input.bucket)
            validate_key(input.key)
        except ValueError as error:
            return _mutation_defect(call, empty, str(error))
        return await _write(
            self.client,
            call,
            empty,
            models.DeletedObject(bucket, input.key),
            "DELETE",
            bucket,
            input.key,
            "object deletion",
            "deleted",
        )


class DeleteFolderOperation(_Mutation[models.DeleteFolderInput, models.DeletedFolder]):
    """Delete current objects beneath one slash-terminated prefix."""

    contract = definitions.DELETE_FOLDER_DEFINITION

    async def invoke(
        self, call: Call, input: models.DeleteFolderInput
    ) -> MutationAttempt[models.DeletedFolder]:
        """Re-list after each batch so a retry resumes from current S3 state."""
        empty = models.DeletedFolder()
        try:
            bucket, prefix = _folder_location(self.client, input.bucket, input.prefix)
        except ValueError as error:
            return _mutation_defect(call, empty, str(error))
        try:
            session = await self.client._resolve_session(call)
        except _CredentialUnavailableError:
            return MutationAttempt.retry(_credentials_retry_failure(call.operation.operation_id))
        if session is None:
            return MutationAttempt.branch_result("defect", empty, Receipt(), _credential_failure(call))
        try:
            async with asyncio.timeout(12):
                return await self._delete_pages(call, session, bucket, prefix)
        except TimeoutError:
            return MutationAttempt.retry(_transport_failure(call, "folder deletion"))

    async def _delete_pages(
        self,
        call: Call,
        session: Session,
        bucket: str,
        prefix: str,
    ) -> MutationAttempt[models.DeletedFolder]:
        value = models.DeletedFolder(bucket, prefix)
        has_deleted = False
        while True:
            try:
                response = await self.client.exchange(
                    call, session, "GET", bucket, query=_folder_query(prefix, 100)
                )
            except httpx.HTTPError:
                return MutationAttempt.retry(_transport_failure(call, "folder listing"))
            receipt = self.client.receipt(call, response, bucket, prefix)
            if not _success(response):
                return _write_failure(
                    self.client, call, response, session, value, receipt, "folder listing", False
                )
            try:
                page = _folder_page(response, session, bucket, prefix)
                if not page.objects and page.is_truncated:
                    raise ValueError("S3 returned an invalid folder listing")
                for item in page.objects:
                    if not item.key.startswith(prefix):
                        raise ValueError("S3 returned an object outside the folder prefix")
                    validate_key(item.key)
            except ValueError:
                error = failure(
                    call.operation.operation_id, FailureKind.PROTOCOL, "S3 returned an invalid folder listing"
                )
                if not has_deleted and _attempt(call) == 1:
                    return MutationAttempt.branch_result("invalidResponse", value, receipt, error)
                return MutationAttempt.retry(error)
            if not page.objects:
                return MutationAttempt.branch_result("deleted", value, receipt)
            for item in page.objects:
                try:
                    deleted = await self.client.exchange(call, session, "DELETE", bucket, item.key)
                except httpx.HTTPError:
                    return MutationAttempt.retry(_transport_failure(call, "folder object deletion"))
                if not _success(deleted):
                    return _write_failure(
                        self.client,
                        call,
                        deleted,
                        session,
                        value,
                        self.client.receipt(call, deleted, bucket, item.key),
                        "folder object deletion",
                        True,
                    )
                has_deleted = True


async def _read(
    client: Client,
    call: Call,
    empty: _Output,
    bucket: str,
    key: str | None,
    query: dict[str, str],
    subject: str,
    decode: Callable[[Response, Session, Receipt], QueryAttempt[_Output]],
    *,
    identity: _Output | None = None,
    limit: int | None = None,
) -> QueryAttempt[_Output]:
    try:
        session = await client._resolve_session(call)
    except _CredentialUnavailableError:
        return QueryAttempt.retry(_credentials_retry_failure(call.operation.operation_id))
    if session is None:
        return QueryAttempt.branch_result("defect", empty, Receipt(), _credential_failure(call))
    try:
        response = await client.exchange(call, session, "GET", bucket, key, query, limit=limit)
    except httpx.HTTPError:
        return QueryAttempt.retry(_transport_failure(call, subject))
    receipt = client.receipt(call, response, bucket, key)
    if _success(response):
        return decode(response, session, receipt)
    outcome, error, delay = _classify(
        call.operation.operation_id, subject, response, session, key is not None, client.now()
    )
    if outcome == "retry":
        return QueryAttempt.retry(error, delay)
    return QueryAttempt.branch_result(
        "notFound" if outcome == "notFound" else "providerRejected",
        identity if identity is not None else empty,
        receipt,
        error,
    )


async def _write(
    client: Client,
    call: Call,
    empty: _Output,
    value: _Output,
    method: str,
    bucket: str,
    key: str | None,
    subject: str,
    branch: str,
    *,
    absent_bucket: bool = False,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
) -> MutationAttempt[_Output]:
    try:
        session = await client._resolve_session(call)
    except _CredentialUnavailableError:
        return MutationAttempt.retry(_credentials_retry_failure(call.operation.operation_id))
    if session is None:
        return MutationAttempt.branch_result("defect", empty, Receipt(), _credential_failure(call))
    try:
        response = await client.exchange(call, session, method, bucket, key, headers=headers, body=body)
    except httpx.HTTPError:
        return MutationAttempt.retry(_transport_failure(call, subject))
    receipt = client.receipt(call, response, bucket, key)
    if _success(response) or (
        absent_bucket and response.status == 404 and _error_code(response, session) == "NoSuchBucket"
    ):
        return MutationAttempt.branch_result(branch, value, receipt)
    return _write_failure(client, call, response, session, value, receipt, subject, key is not None)


def _write_failure(
    client: Client,
    call: Call,
    response: Response,
    session: Session,
    value: _Output,
    receipt: Receipt,
    subject: str,
    is_object: bool,
) -> MutationAttempt[_Output]:
    outcome, error, delay = _classify(
        call.operation.operation_id, subject, response, session, is_object, client.now()
    )
    if outcome == "retry" or _attempt(call) > 1 or not _definite_refusal(response, session):
        return MutationAttempt.retry(error, delay)
    return MutationAttempt.branch_result("providerRejected", value, receipt, error)


def _definite_refusal(response: Response, session: Session) -> bool:
    code = _error_code(response, session)
    if response.status in (400, 401, 403, 404, 411, 413, 414, 415, 422):
        return bool(code)
    return code == {301: "PermanentRedirect", 409: "BucketNotEmpty", 501: "NotImplemented"}.get(
        response.status
    )


def _bucket_page(body: bytes, maximum: int) -> models.ListBucketsOutput:
    try:
        root = ET.fromstring(body)
    except ET.ParseError as error:
        raise ValueError("S3 returned an invalid bucket list") from error
    _strip_xml_namespaces(root)
    if root.tag != "ListAllMyBucketsResult":
        raise ValueError("S3 returned an invalid bucket list")
    entries = root.findall("Buckets/Bucket")
    token = root.findtext("ContinuationToken") or ""
    if len(entries) > maximum or len(token.encode()) > 1024:
        raise ValueError("S3 returned an invalid bucket list")
    output = []
    for item in entries:
        name = item.findtext("Name") or ""
        validate_bucket(name)
        date = datetime.fromisoformat((item.findtext("CreationDate") or "").replace("Z", "+00:00"))
        region = item.findtext("BucketRegion") or ""
        if (
            date.tzinfo is None
            or date == datetime.min.replace(tzinfo=UTC)
            or (region and not _REGION.fullmatch(region))
        ):
            raise ValueError("S3 returned an invalid bucket summary")
        output.append(models.BucketSummary(name, date, region))
    return models.ListBucketsOutput(tuple(output), token)


def _folder_location(client: Client, bucket: str, prefix: str) -> tuple[str, str]:
    if not prefix:
        raise ValueError("folder prefix is required")
    resolved = prefix if prefix.endswith("/") else prefix + "/"
    validate_key(resolved)
    return client.bucket(bucket), resolved


def _folder_query(prefix: str, max_keys: int) -> dict[str, str]:
    query = {"list-type": "2", "encoding-type": "url", "max-keys": str(max_keys)}
    if prefix:
        query["prefix"] = prefix
    return query


def _folder_page(response: Response, session: Session, bucket: str, prefix: str) -> models.ListObjectsOutput:
    if response.is_too_large or _credential_echo(response.body.decode(), session, True):
        raise ValueError("S3 folder listing is incomplete, oversized, or secret-bearing")
    return _list_page(response.body, bucket, prefix, "/")


def _http_time(value: str) -> datetime:
    try:
        result = parsedate_to_datetime(value)
        return result.replace(tzinfo=UTC) if result.tzinfo is None else result
    except (TypeError, ValueError):
        return datetime.min.replace(tzinfo=UTC)


def _attempt(call: Call) -> int:
    return call.context.attempt if call.context is not None else 1


def _success(response: Response) -> bool:
    return 200 <= response.status < 300


def _credential_failure(call: Call) -> Failure:
    return failure(
        call.operation.operation_id, FailureKind.AUTHENTICATION, "S3 connection credentials are unavailable"
    )


def _transport_failure(call: Call, subject: str) -> Failure:
    return failure(call.operation.operation_id, FailureKind.TRANSPORT, f"S3 {subject} request failed")


def _query_error(
    call: Call,
    branch: str,
    output: _Output,
    receipt: Receipt,
    kind: FailureKind,
    message: str,
) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        branch, output, receipt, failure(call.operation.operation_id, kind, message)
    )


def _query_defect(call: Call, value: _Output, message: str) -> QueryAttempt[_Output]:
    return _query_error(call, "defect", value, Receipt(), FailureKind.VALIDATION, message)


def _mutation_defect(call: Call, value: _Output, message: str) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(
        "defect", value, Receipt(), failure(call.operation.operation_id, FailureKind.VALIDATION, message)
    )


class CreateBucketOperation(_Mutation[models.CreateBucketInput, models.CreatedBucket]):
    """Create an S3 bucket with a bounded send count."""

    contract = definitions.CREATE_BUCKET_DEFINITION

    async def invoke(
        self, call: Call, input: models.CreateBucketInput
    ) -> MutationAttempt[models.CreatedBucket]:
        """Create the bucket in the configured Region and protect existing us-east-1 ACLs."""
        try:
            validate_bucket(input.bucket)
        except ValueError as error:
            return _mutation_defect(call, models.CreatedBucket(), str(error))
        region = self.client.config.region
        value = models.CreatedBucket(input.bucket, region)
        body = None
        headers = None
        if region not in ("us-east-1", "auto"):
            body = (
                '<CreateBucketConfiguration xmlns="http://s3.amazonaws.com/doc/2006-03-01/">'
                f"<LocationConstraint>{region}</LocationConstraint></CreateBucketConfiguration>"
            ).encode()
            headers = {"content-type": "application/xml"}

        async def check_existing() -> bool:
            if region != "us-east-1" or _attempt(call) != 1:
                return False
            response = await _probe(self.client, call, input.bucket, None)
            return response is not None and response[0].status == 200

        return await _limited_write(
            self.client,
            call,
            self.contract,
            value,
            input.bucket,
            None,
            "bucket creation",
            "created",
            lambda _response, _session: value,
            headers=headers,
            body=body,
            refuses_existing=check_existing,
        )


class CopyObjectOperation(_Mutation[models.CopyObjectInput, models.CopiedObject]):
    """Copy an object and check its destination marker before resending."""

    contract = definitions.COPY_OBJECT_DEFINITION

    async def invoke(self, call: Call, input: models.CopyObjectInput) -> MutationAttempt[models.CopiedObject]:
        """Return the copy acknowledged by S3 or confirmed by a matching destination marker."""
        marker = str(call.idempotency_key)
        try:
            source_bucket = self.client.bucket(input.source_bucket)
            destination_bucket = self.client.bucket(input.destination_bucket)
            validate_key(input.source_key)
            validate_key(input.destination_key)
            _validate_copy_headers(input, marker)
        except ValueError as error:
            return _mutation_defect(call, models.CopiedObject(), str(error))
        value = models.CopiedObject(
            source_bucket, input.source_key, destination_bucket, input.destination_key
        )
        headers = {
            "content-type": input.content_type,
            "x-amz-copy-source": quote(f"/{source_bucket}/{input.source_key}", safe="/-._~"),
            "x-amz-metadata-directive": "REPLACE",
            "x-amz-meta-dex-idempotency-key": marker,
            **{"x-amz-meta-" + name: text for name, text in input.metadata.items()},
        }
        if input.source_e_tag:
            headers["x-amz-copy-source-if-match"] = input.source_e_tag

        def decode(response: Response, session: Session) -> models.CopiedObject:
            if response.is_too_large or _credential_echo(response.body.decode(), session, True):
                raise ValueError("copy response could not be verified")
            try:
                root = ET.fromstring(response.body)
            except ET.ParseError as error:
                raise ValueError("copy response could not be verified") from error
            _strip_xml_namespaces(root)
            etag = root.findtext("ETag") or ""
            if root.tag != "CopyObjectResult" or not 0 < len(etag.encode()) <= 128:
                raise ValueError("copy response could not be verified")
            return replace(value, e_tag=etag, version_id=_safe_header(response, "x-amz-version-id", session))

        async def read_back() -> models.CopiedObject | None:
            probe = await _probe(self.client, call, destination_bucket, input.destination_key)
            if probe is None or not _success(probe[0]):
                return None
            metadata = _metadata(*probe, destination_bucket, input.destination_key)
            if (
                metadata is None
                or not metadata.metadata
                or metadata.metadata.get("dex-idempotency-key") != marker
            ):
                return None
            return replace(
                value, e_tag=metadata.e_tag, version_id=metadata.version_id, is_from_earlier_attempt=True
            )

        return await _limited_write(
            self.client,
            call,
            self.contract,
            value,
            destination_bucket,
            input.destination_key,
            "object copy",
            "copied",
            decode,
            headers=headers,
            limit=65_536,
            read_back=read_back,
        )


async def _limited_write(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    value: _Output,
    bucket: str,
    key: str | None,
    subject: str,
    branch: str,
    decode: Callable[[Response, Session], _Output],
    *,
    headers: dict[str, str] | None = None,
    body: bytes | None = None,
    limit: int | None = None,
    read_back: Callable[[], Awaitable[_Output | None]] | None = None,
    refuses_existing: Callable[[], Awaitable[bool]] | None = None,
) -> MutationAttempt[_Output]:
    operation = call.operation.operation_id
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return MutationAttempt.branch_result(
            "defect",
            value,
            Receipt(),
            failure(operation, FailureKind.LOCAL_DEFECT, f"S3 {subject} fence could not be initialized"),
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return MutationAttempt.retry(
            failure(operation, FailureKind.AVAILABILITY, f"S3 {subject} checkpoint is unavailable")
        )
    if read_back is not None and decision.kind in (
        DecisionKind.READ_BACK_REQUIRED,
        DecisionKind.READ_BACK_THEN_RESEND_ALLOWED,
    ):
        confirmed = await read_back()
        if confirmed is not None:
            receipt = client.receipt(call, Response(200, httpx.Headers(), b""), bucket, key)
            return MutationAttempt.branch_result(branch, confirmed, receipt)
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return MutationAttempt.uncertain(
            value,
            failure(
                operation, FailureKind.TRANSPORT, f"S3 {subject} could not be confirmed after the send cap"
            ),
            Receipt(),
        )
    if refuses_existing is not None and await refuses_existing():
        return MutationAttempt.branch_result(
            "providerRejected",
            value,
            Receipt(),
            failure(
                operation,
                FailureKind.CONFLICT,
                "S3 bucket already exists; recreating it in us-east-1 can reset its ACL",
            ),
        )
    try:
        session = await client._resolve_session(call)
    except _CredentialUnavailableError:
        return MutationAttempt.retry(_credentials_retry_failure(operation))
    if session is None:
        try:
            await fence.record_not_sent()
        except (CheckpointError, DispatchNotAllowedError):
            return MutationAttempt.retry(
                failure(operation, FailureKind.AVAILABILITY, "S3 unsent checkpoint could not be recorded")
            )
        terminal = _credential_failure(call)
        if decision.prior_send_upper_bound:
            return MutationAttempt.retry(terminal)
        return MutationAttempt.branch_result("defect", value, Receipt(), terminal)

    def unknown(error: Failure) -> MutationAttempt[_Output]:
        if decision.prior_send_upper_bound + 1 >= call.max_sends:
            return MutationAttempt.uncertain(value, error, Receipt())
        return MutationAttempt.retry(error)

    async def dispatch(_: datetime) -> Response:
        return await client.exchange(
            call, session, "PUT", bucket, key, headers=headers, body=body, limit=limit
        )

    try:
        response = await fence.dispatch(dispatch)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return MutationAttempt.retry(
            failure(operation, FailureKind.AVAILABILITY, f"S3 {subject} dispatch checkpoint is unavailable")
        )
    except (httpx.HTTPError, TimeoutError):
        return unknown(_transport_failure(call, subject))
    receipt = client.receipt(call, response, bucket, key)
    if _success(response):
        try:
            return MutationAttempt.branch_result(branch, decode(response, session), receipt)
        except ValueError:
            return unknown(
                failure(operation, FailureKind.PROTOCOL, f"S3 {subject} response could not be verified")
            )
    outcome, error, delay = _classify(operation, subject, response, session, False, client.now())
    can_retry = outcome == "retry" and response.status in (429, 503)
    refused = (
        outcome != "retry" and not decision.prior_send_upper_bound and _definite_refusal(response, session)
    )
    if can_retry or refused:
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return MutationAttempt.retry(
                failure(operation, FailureKind.AVAILABILITY, "S3 resend checkpoint could not be recorded")
            )
        if can_retry:
            return MutationAttempt.retry(error, delay)
        return MutationAttempt.branch_result("providerRejected", value, receipt, error)
    return unknown(error)


async def _probe(client: Client, call: Call, bucket: str, key: str | None) -> tuple[Response, Session] | None:
    try:
        session = await client._resolve_session(call)
        if session is not None:
            return await client.exchange(call, session, "HEAD", bucket, key), session
    except (_CredentialUnavailableError, httpx.HTTPError):
        return None
    return None


def _validate_copy_headers(input: models.CopyObjectInput, marker: str) -> None:
    content_type = input.content_type
    if (
        not content_type
        or len(content_type) > 256
        or not _printable(content_type)
        or _parse_media_type(content_type) is None
    ):
        raise ValueError("contentType is invalid")
    if input.source_e_tag and (
        not _printable(input.source_e_tag)
        or len(input.source_e_tag) > 128
        or not input.source_e_tag.startswith('"')
        or not input.source_e_tag.endswith('"')
    ):
        raise ValueError("sourceETag must be a quoted S3 ETag")
    if not re.fullmatch(r"[!-~]{1,128}", marker):
        raise ValueError("idempotency key is missing or not header-safe")
    metadata_bytes = len("x-amz-meta-dex-idempotency-key") + 128
    for name, value in input.metadata.items():
        if not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", name) or name == "dex-idempotency-key":
            raise ValueError("metadata name is invalid")
        if not value or not _printable(value) or value.strip() != value:
            raise ValueError("metadata value is invalid")
        metadata_bytes += len("x-amz-meta-") + len(name) + len(value)
    if metadata_bytes > 2048:
        raise ValueError("metadata exceeds S3 limit")
