# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""OneDrive operation validation, Graph decisions, and retry-safe writes."""

import base64
import binascii
import json
import re
from collections.abc import Callable
from dataclasses import replace
from datetime import datetime
from functools import partial
from typing import Any, TypeVar
from urllib.parse import urlsplit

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
from dex_connectors.sdk.providerhttp import parse_retry_after, read_error_tokens
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from .client import (
    ERROR_POINTERS,
    ITEM_FIELDS,
    SEARCH_FIELDS,
    TEXT_FIELDS,
    Client,
    Credentials,
    Exchange,
    decode_item,
    decode_json,
    graph_failure,
    odata_query,
    path_escape,
    receipt,
    retryable_status,
    status_failure_kind,
    validate_ids,
    validate_name,
)
from .models import (
    CopyFileInput,
    CopyFileOutput,
    CreateFolderInput,
    CreateFolderOutput,
    DeleteItemInput,
    DeleteItemOutput,
    DriveItem,
    FileSummary,
    GetFileInput,
    MoveItemInput,
    MoveItemOutput,
    ReadFileTextInput,
    ReadFileTextOutput,
    RenameItemInput,
    RenameItemOutput,
    SearchFilesInput,
    SearchFilesOutput,
    UploadFileInput,
    UploadFileOutput,
)

T = TypeVar("T")
TEXT_MIME_TYPES = frozenset(
    (
        "application/json",
        "application/ld+json",
        "application/xml",
        "application/yaml",
        "application/x-yaml",
        "application/x-ndjson",
        "application/javascript",
        "application/sql",
        "application/x-sh",
        "application/toml",
    )
)
TEXT_EXTENSIONS = frozenset(
    (
        ".txt",
        ".md",
        ".markdown",
        ".csv",
        ".tsv",
        ".json",
        ".ndjson",
        ".xml",
        ".yaml",
        ".yml",
        ".toml",
        ".ini",
        ".cfg",
        ".conf",
        ".log",
        ".sql",
        ".html",
        ".htm",
        ".css",
        ".js",
        ".ts",
        ".py",
        ".go",
        ".sh",
    )
)


def _go_equal_fold(left: str, right: str) -> bool:
    return len(left) == len(right) and left.casefold() == right.casefold()


def _go_path_extension(path: str) -> str:
    name = path.rsplit("/", 1)[-1]
    dot = name.rfind(".")
    return name[dot:] if dot >= 0 else ""


def _query_failure(
    client: Client, call: Call, operation: str, exchange: Exchange, zero: T, *, not_found: str
) -> QueryAttempt[T] | None:
    result = client.failed_read(
        call,
        operation,
        exchange,
        not_found_branch=not_found,
        provider_rejected_branch=defs.PROVIDER_REJECTED,
        invalid_branch=defs.INVALID_RESPONSE,
        defect_branch=defs.DEFECT,
    )
    if result is None:
        return None
    branch, failure, delay, received = result
    return (
        QueryAttempt.branch_result(branch, zero, received, failure)
        if branch
        else QueryAttempt.retry(failure, delay)
    )


def _mutation_read_failure(
    client: Client, call: Call, operation: str, exchange: Exchange, zero: T
) -> MutationAttempt[T] | None:
    result = client.failed_read(
        call,
        operation,
        exchange,
        not_found_branch="",
        provider_rejected_branch=defs.PROVIDER_REJECTED,
        invalid_branch=defs.INVALID_RESPONSE,
        defect_branch=defs.DEFECT,
    )
    if result is None:
        return None
    branch, failure, delay, received = result
    # A read-back follows a write, so only a definite refusal on a first attempt selects a branch.
    if branch and not _is_later_attempt(call) and _is_definite_write_refusal(exchange):
        return MutationAttempt.branch_result(branch, zero, received, failure)
    return MutationAttempt.retry(failure, delay)


# Graph documents 507 as a full quota, a definite refusal that no repeat clears.
_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422, 507))


def _is_definite_write_refusal(exchange: Exchange) -> bool:
    """Report an allowlisted refusal status whose fully read body describes no item."""
    if exchange.error or exchange.is_error_body_incomplete:
        return False
    if exchange.status not in _DEFINITE_REFUSAL_STATUSES:
        return False
    try:
        _response_item(exchange)
    except (ValueError, TypeError, UnicodeError, KeyError):
        return True
    return False


def _is_later_attempt(call: Call) -> bool:
    """Report an attempt that may follow an earlier attempt's applied write."""
    return call.context is not None and call.context.attempt > 1


def _write_credential_failure(call: Call, failure: Failure, zero: T) -> MutationAttempt[T]:
    """Retry a credential failure after a possible earlier write, where defect would misreport it."""
    if _is_later_attempt(call) and failure.kind is FailureKind.AUTHENTICATION:
        return MutationAttempt.retry(failure)
    return MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)


def _response_item(exchange: Exchange) -> DriveItem:
    return decode_item(decode_json(exchange.body))


def _plain_media_type(value: str) -> bool:
    token = r"[a-z0-9!#$%&'*+.^_`|~-]+"
    return bool(re.fullmatch(token + "/" + token, value))


def _summary(item: DriveItem) -> FileSummary:
    return FileSummary(
        item.id,
        item.name,
        item.drive_id,
        item.parent_folder_id,
        item.is_folder,
        item.is_package,
        item.mime_type,
        item.size_bytes,
        item.last_modified_date_time,
        item.web_url,
    )


class SearchFilesOperation:
    """Search drive-wide indexed items or one folder's immediate children."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return stable searchFiles identity and branches."""
        return defs.SEARCH_FILES_DEFINITION

    async def invoke(self, call: Call, input: SearchFilesInput) -> QueryAttempt[SearchFilesOutput]:
        """Run a bounded Graph search page with Go-compatible filtering."""
        operation = "searchFiles"
        zero = SearchFilesOutput()
        try:
            validate_ids(input.drive_id, input.parent_folder_id)
            if input.name_match not in (None, "", "exact", "contains"):
                raise ValueError("nameMatch must be exact or contains")
            if input.name_match and not input.name:
                raise ValueError("nameMatch requires a name")
            if input.name:
                if not input.name.strip():
                    raise ValueError("name cannot be only whitespace")
                if len(input.name.encode("utf-8")) > 255:
                    raise ValueError("name must be valid UTF-8 of at most 255 bytes")
                if any(
                    character in '/\\*<>?:|#%"' or ord(character) < 32 or ord(character) == 127
                    for character in input.name
                ):
                    raise ValueError('name cannot contain / \\ * < > ? : | # % or "')
            if input.mime_type and not _plain_media_type(input.mime_type):
                raise ValueError("mimeType must be one lowercase type/subtype without parameters")
            if input.page_token and (
                len(input.page_token.encode("utf-8")) > 8192
                or any(character in " \r\n\t" for character in input.page_token)
                or not self.client.valid_next_link(input.page_token)
            ):
                raise ValueError(
                    "pageToken must be a Microsoft Graph next-page link from an earlier searchFiles result"
                )
            page_size = input.page_size or self.client.search_page_size
            if not 1 <= page_size <= 200:
                raise ValueError("pageSize must be from 1 to 200")
            if not input.parent_folder_id and not input.name:
                raise ValueError(
                    "name is required when parentFolderId is blank, because drive search needs search text"
                )
        except ValueError as error:
            return QueryAttempt.branch_result(
                defs.DEFECT, zero, Receipt(), graph_failure(FailureKind.VALIDATION, operation, str(error))
            )
        credentials, failure = await self.client.resolve_credentials(call, operation, input.drive_id)
        if failure is not None and failure.kind is FailureKind.AVAILABILITY:
            return QueryAttempt.retry(failure)
        if failure is not None or credentials is None:
            return QueryAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)
        is_path = bool(
            input.parent_folder_id and input.name and input.name_match != "contains" and not input.page_token
        )
        is_indexed = not input.parent_folder_id
        if is_path:
            target = (
                self.client.child_url(input.drive_id, input.parent_folder_id, input.name)
                + "?"
                + odata_query(("$select", SEARCH_FIELDS))
            )
            exchange = await self.client.send(call, credentials, "GET", target)
            failed = _query_failure(self.client, call, operation, exchange, zero, not_found=defs.NOT_FOUND)
            if failed is not None:
                if failed.kind == "branch" and failed.branch == defs.NOT_FOUND:
                    return QueryAttempt.branch_result(
                        defs.NOT_FOUND,
                        zero,
                        failed.receipt or Receipt(),
                        graph_failure(FailureKind.NOT_FOUND, operation, "no item matched the search"),
                    )
                return failed
            received = receipt(call, exchange.request_id, now=self.client.now())
            try:
                item = _response_item(exchange)
                if not _go_equal_fold(item.name, input.name):
                    raise ValueError("name mismatch")
            except (ValueError, TypeError, UnicodeError):
                return QueryAttempt.branch_result(
                    defs.INVALID_RESPONSE,
                    zero,
                    received,
                    graph_failure(
                        FailureKind.PROTOCOL, operation, "provider returned an invalid item response"
                    ),
                )
            received = receipt(call, exchange.request_id, item.id, self.client.now())
            files: tuple[FileSummary, ...] = (_summary(item),) if _matches_mime(item, input.mime_type) else ()
            output = SearchFilesOutput(files)
            if not files:
                return QueryAttempt.branch_result(
                    defs.NOT_FOUND,
                    output,
                    received,
                    graph_failure(FailureKind.NOT_FOUND, operation, "no item matched the search"),
                )
            return QueryAttempt.branch_result(defs.FOUND, output, received)
        if input.page_token:
            target = input.page_token
        else:
            query = "?" + odata_query(("$select", SEARCH_FIELDS), ("$top", str(page_size)))
            if is_indexed:
                search_text = path_escape(input.name.replace("'", "''"))
                target = (
                    self.client.drive_url(input.drive_id) + "/root/search(q='" + search_text + "')" + query
                )
            else:
                target = self.client.item_url(input.drive_id, input.parent_folder_id) + "/children" + query
        exchange = await self.client.send(call, credentials, "GET", target)
        failed = _query_failure(
            self.client, call, operation, exchange, zero, not_found=defs.PROVIDER_REJECTED
        )
        if failed is not None:
            return failed
        received = receipt(call, exchange.request_id, now=self.client.now())
        try:
            page = decode_json(exchange.body)
            if not isinstance(page, dict) or not isinstance(page.get("value"), list):
                raise ValueError("invalid collection")
            resources = page["value"]
            if len(resources) > 200:
                raise ValueError("too many items")
            next_link = page.get("@odata.nextLink", "")
            if not isinstance(next_link, str) or (
                next_link
                and (len(next_link.encode("utf-8")) > 8192 or not self.client.valid_next_link(next_link))
            ):
                raise ValueError("invalid next link")
            files = tuple(
                _summary(item)
                for resource in resources
                if _matches_item(item := decode_item(resource), input)
            )
            output = SearchFilesOutput(files, next_link, is_indexed)
        except (ValueError, TypeError, UnicodeError):
            return QueryAttempt.branch_result(
                defs.INVALID_RESPONSE,
                zero,
                received,
                graph_failure(
                    FailureKind.PROTOCOL, operation, "provider returned an invalid search response"
                ),
            )
        if not output.files and not output.next_page_token:
            return QueryAttempt.branch_result(
                defs.NOT_FOUND,
                output,
                received,
                graph_failure(FailureKind.NOT_FOUND, operation, "no item matched the search"),
            )
        return QueryAttempt.branch_result(defs.FOUND, output, received)


def _matches_mime(item: DriveItem, mime_type: str) -> bool:
    return not mime_type or (not item.is_folder and _go_equal_fold(item.mime_type, mime_type))


def _matches_item(item: DriveItem, input: SearchFilesInput) -> bool:
    if input.name:
        if input.name_match == "contains":
            is_match = input.name.lower() in item.name.lower()
        else:
            is_match = _go_equal_fold(item.name, input.name)
        if not is_match:
            return False
    return _matches_mime(item, input.mime_type)


class GetFileOperation:
    """Read a single OneDrive or SharePoint drive item."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return stable getFile identity and branches."""
        return defs.GET_FILE_DEFINITION

    async def invoke(self, call: Call, input: GetFileInput) -> QueryAttempt[DriveItem]:
        """Read and strictly decode one item metadata response."""
        operation = "getFile"
        zero = DriveItem()
        try:
            validate_ids(input.drive_id, input.item_id)
            if not input.item_id:
                raise ValueError("missing item")
        except ValueError:
            return QueryAttempt.branch_result(
                defs.DEFECT,
                zero,
                Receipt(),
                graph_failure(
                    FailureKind.VALIDATION,
                    operation,
                    "itemId must be a Microsoft Graph item ID or root, and driveId a drive ID or blank",
                ),
            )
        credentials, failure = await self.client.resolve_credentials(call, operation, input.drive_id)
        if failure is not None and failure.kind is FailureKind.AVAILABILITY:
            return QueryAttempt.retry(failure)
        if failure is not None or credentials is None:
            return QueryAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)
        target = (
            self.client.item_url(input.drive_id, input.item_id) + "?" + odata_query(("$select", ITEM_FIELDS))
        )
        exchange = await self.client.send(call, credentials, "GET", target)
        failed = _query_failure(self.client, call, operation, exchange, zero, not_found=defs.NOT_FOUND)
        if failed is not None:
            return failed
        received = receipt(call, exchange.request_id, input.item_id, self.client.now())
        try:
            item = _response_item(exchange)
        except (ValueError, TypeError, UnicodeError):
            return QueryAttempt.branch_result(
                defs.INVALID_RESPONSE,
                zero,
                received,
                graph_failure(FailureKind.PROTOCOL, operation, "provider returned an invalid item response"),
            )
        return QueryAttempt.branch_result(
            defs.FOUND, item, receipt(call, exchange.request_id, item.id, self.client.now())
        )


class ReadFileTextOperation:
    """Read bounded UTF-8 file content, following one safe download redirect."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return stable readFileText identity and branches."""
        return defs.READ_FILE_TEXT_DEFINITION

    async def invoke(self, call: Call, input: ReadFileTextInput) -> QueryAttempt[ReadFileTextOutput]:
        """Read metadata, then content only for a small supported text file."""
        operation = "readFileText"
        zero = ReadFileTextOutput()
        try:
            validate_ids(input.drive_id, input.item_id)
            if not input.item_id or input.item_id == "root":
                raise ValueError("missing file")
        except ValueError:
            return QueryAttempt.branch_result(
                defs.DEFECT,
                zero,
                Receipt(),
                graph_failure(
                    FailureKind.VALIDATION,
                    operation,
                    "itemId must be a Microsoft Graph file item ID, and driveId a drive ID or blank",
                ),
            )
        credentials, failure = await self.client.resolve_credentials(call, operation, input.drive_id)
        if failure is not None and failure.kind is FailureKind.AVAILABILITY:
            return QueryAttempt.retry(failure)
        if failure is not None or credentials is None:
            return QueryAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)
        item_url = self.client.item_url(input.drive_id, input.item_id)
        exchange = await self.client.send(
            call, credentials, "GET", item_url + "?" + odata_query(("$select", TEXT_FIELDS))
        )
        credentials = exchange.credentials or credentials
        failed = _query_failure(self.client, call, operation, exchange, zero, not_found=defs.NOT_FOUND)
        if failed is not None:
            return failed
        metadata_receipt = receipt(call, exchange.request_id, input.item_id, self.client.now())
        try:
            item = _response_item(exchange)
        except (ValueError, TypeError, UnicodeError):
            return QueryAttempt.branch_result(
                defs.INVALID_RESPONSE,
                zero,
                metadata_receipt,
                graph_failure(FailureKind.PROTOCOL, operation, "provider returned an invalid item response"),
            )
        output = ReadFileTextOutput(item.id, item.name, item.mime_type, item.size_bytes)
        reason = _unsupported_reason(item)
        if reason:
            return QueryAttempt.branch_result(
                defs.UNSUPPORTED_CONTENT,
                output,
                metadata_receipt,
                graph_failure(FailureKind.VALIDATION, operation, reason),
            )
        if item.size_bytes > self.client.max_text_bytes:
            return QueryAttempt.branch_result(
                defs.TOO_LARGE,
                output,
                metadata_receipt,
                graph_failure(
                    FailureKind.RESPONSE_TOO_LARGE, operation, "file size exceeds the configured text limit"
                ),
            )
        content = await self.client.send(
            call, credentials, "GET", item_url + "/content", limit=self.client.max_text_bytes, raw=True
        )
        classified = self._classify_content(call, output, content, False)
        if classified is not None:
            return classified
        if content.status in (301, 302, 303, 307, 308):
            location = (content.headers or httpx.Headers()).get("Location", "")
            if not self._valid_download_url(location):
                return QueryAttempt.branch_result(
                    defs.INVALID_RESPONSE,
                    output,
                    receipt(call, content.request_id, output.item_id, self.client.now()),
                    graph_failure(
                        FailureKind.PROTOCOL, operation, "provider returned an unusable download redirect"
                    ),
                )
            downloaded = await self.client.send(
                call,
                credentials,
                "GET",
                location,
                limit=self.client.max_text_bytes,
                raw=True,
                preauthenticated=True,
            )
            downloaded = Exchange(
                downloaded.status, downloaded.headers, downloaded.body, downloaded.error, content.request_id
            )
            classified = self._classify_content(call, output, downloaded, True)
            if classified is not None:
                return classified
            if downloaded.status in (301, 302, 303, 307, 308):
                return QueryAttempt.branch_result(
                    defs.INVALID_RESPONSE,
                    output,
                    receipt(call, content.request_id, output.item_id, self.client.now()),
                    graph_failure(FailureKind.PROTOCOL, operation, "file download redirected more than once"),
                )
            content = downloaded
        try:
            text = content.body.decode("utf-8")
            if "\x00" in text:
                raise ValueError("NUL byte")
        except (UnicodeDecodeError, ValueError):
            return QueryAttempt.branch_result(
                defs.UNSUPPORTED_CONTENT,
                output,
                receipt(call, content.request_id, item.id, self.client.now()),
                graph_failure(FailureKind.VALIDATION, operation, "file content is not valid UTF-8 text"),
            )
        output = ReadFileTextOutput(
            item.id, item.name, item.mime_type, item.size_bytes, text, len(content.body)
        )
        return QueryAttempt.branch_result(
            defs.READ, output, receipt(call, content.request_id, item.id, self.client.now())
        )

    def _valid_download_url(self, location: str) -> bool:
        try:
            parsed = urlsplit(location)
            if not parsed.netloc or parsed.username or parsed.password or parsed.fragment:
                return False
            if parsed.scheme == "https":
                return True
            return (
                parsed.scheme == "http"
                and urlsplit(self.client.endpoint).scheme == "http"
                and parsed.hostname in ("localhost", "127.0.0.1", "::1")
            )
        except ValueError:
            return False

    def _classify_content(
        self, call: Call, output: ReadFileTextOutput, exchange: Exchange, download: bool
    ) -> QueryAttempt[ReadFileTextOutput] | None:
        operation = "readFileText"
        received = receipt(call, exchange.request_id, output.item_id, self.client.now())
        if exchange.error == "tooLarge":
            return QueryAttempt.branch_result(
                defs.TOO_LARGE,
                output,
                received,
                graph_failure(
                    FailureKind.RESPONSE_TOO_LARGE,
                    operation,
                    "file content exceeds the configured text limit",
                ),
            )
        if exchange.error == "defect":
            return QueryAttempt.branch_result(
                defs.DEFECT,
                output,
                received,
                graph_failure(FailureKind.LOCAL_DEFECT, operation, "provider request could not be built"),
            )
        if exchange.error:
            return QueryAttempt.retry(graph_failure(FailureKind.TRANSPORT, operation, "file download failed"))
        if 200 <= exchange.status < 300 or exchange.status in (301, 302, 303, 307, 308):
            return None
        if download and exchange.status in (401, 403):
            return QueryAttempt.retry(
                graph_failure(FailureKind.AUTHORIZATION, operation, "file download link expired")
            )
        return _query_failure(self.client, call, operation, exchange, output, not_found=defs.NOT_FOUND)


def _unsupported_reason(item: DriveItem) -> str:
    if item.is_folder:
        return "item is a folder"
    if item.is_package:
        return "item is a package, such as a OneNote notebook"
    media_type = item.mime_type.split(";", 1)[0].strip().lower()
    if (
        media_type.startswith("text/")
        or media_type in TEXT_MIME_TYPES
        or media_type.endswith(("+json", "+xml"))
    ):
        return ""
    if (
        item.mime_type in ("", "application/octet-stream")
        and _go_path_extension(item.name).lower() in TEXT_EXTENSIONS
    ):
        return ""
    return "file type is not text"


class UploadFileOperation:
    """PUT one file by stable path with conflict read-back."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return stable uploadFile identity and branches."""
        return defs.UPLOAD_FILE_DEFINITION

    def idempotency_key(self, call_id: CallID, _: UploadFileInput) -> IdempotencyKey:
        """Use the stable connector call ID as the receipt key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: UploadFileInput) -> MutationAttempt[UploadFileOutput]:
        """Upload one file or classify the existing item after a conflict."""
        operation = "uploadFile"
        zero = UploadFileOutput()
        try:
            validate_ids(input.drive_id, input.parent_folder_id)
            validate_name(input.name, False)
            if input.conflict_behavior not in ("fail", "replace"):
                raise ValueError("conflictBehavior must be fail or replace")
            if not _plain_media_type(input.mime_type):
                raise ValueError("mimeType must be one lowercase type/subtype without parameters")
            if input.text_content and input.byte_content:
                raise ValueError("set textContent or byteContent, not both")
            binary = base64.b64decode(input.byte_content, validate=True) if input.byte_content else b""
            content = input.text_content.encode("utf-8") if input.text_content else binary
            if len(content) > self.client.max_upload_bytes:
                raise ValueError(
                    f"content exceeds the configured upload limit of {self.client.max_upload_bytes} bytes"
                )
        except (ValueError, binascii.Error) as error:
            return MutationAttempt.branch_result(
                defs.DEFECT, zero, Receipt(), graph_failure(FailureKind.VALIDATION, operation, str(error))
            )
        credentials, failure = await self.client.resolve_credentials(call, operation, input.drive_id)
        if failure is not None and failure.kind is FailureKind.AVAILABILITY:
            return MutationAttempt.retry(failure)
        if failure is not None:
            return _write_credential_failure(call, failure, zero)
        if credentials is None:
            return MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)
        target = (
            self.client.child_url(input.drive_id, input.parent_folder_id, input.name)
            + ":/content?"
            + odata_query(("@microsoft.graph.conflictBehavior", input.conflict_behavior))
        )
        exchange = await self.client.send(
            call, credentials, "PUT", target, body=content, content_type=input.mime_type
        )
        credentials = exchange.credentials or credentials
        received = receipt(call, exchange.request_id, now=self.client.now())
        if exchange.error == "defect":
            return MutationAttempt.branch_result(
                defs.DEFECT,
                zero,
                received,
                graph_failure(FailureKind.LOCAL_DEFECT, operation, "provider request could not be built"),
            )
        if exchange.error:
            return MutationAttempt.retry(
                graph_failure(FailureKind.TRANSPORT, operation, "provider upload outcome is unknown")
            )
        codes = read_error_tokens(exchange.body, ERROR_POINTERS)
        if 200 <= exchange.status < 300:
            try:
                item = _response_item(exchange)
                if item.is_folder:
                    raise ValueError("folder upload")
            except (ValueError, TypeError, UnicodeError):
                return MutationAttempt.retry(
                    graph_failure(
                        FailureKind.PROTOCOL, operation, "provider returned an invalid upload response"
                    )
                )
            return MutationAttempt.branch_result(
                defs.UPLOADED,
                UploadFileOutput(item),
                receipt(call, exchange.request_id, item.id, self.client.now()),
            )
        if exchange.status in (409, 423):
            return await self._read_back(call, credentials, input, content, codes)
        if retryable_status(exchange.status, codes):
            delay = parse_retry_after(
                (exchange.headers or httpx.Headers()).get("Retry-After", ""), self.client.now()
            )
            return MutationAttempt.retry(
                graph_failure(
                    status_failure_kind(exchange.status, codes),
                    operation,
                    "provider temporarily rejected the upload",
                ),
                delay,
            )
        if not _is_definite_write_refusal(exchange):
            # An unlisted status, such as 501, or an unreadable body leaves the PUT unsettled.
            return MutationAttempt.retry(
                graph_failure(
                    FailureKind.PROTOCOL,
                    operation,
                    "provider answer did not settle the upload, so the PUT repeats",
                )
            )
        return MutationAttempt.branch_result(
            defs.PROVIDER_REJECTED,
            zero,
            received,
            graph_failure(
                status_failure_kind(exchange.status, codes), operation, "provider rejected the upload"
            ),
        )

    async def _read_back(
        self, call: Call, credentials: Any, input: UploadFileInput, content: bytes, codes: tuple[str, ...]
    ) -> MutationAttempt[UploadFileOutput]:
        operation = "uploadFile"
        zero = UploadFileOutput()
        target = (
            self.client.child_url(input.drive_id, input.parent_folder_id, input.name)
            + "?"
            + odata_query(("$select", ITEM_FIELDS))
        )
        exchange = await self.client.send(call, credentials, "GET", target)
        failed = _mutation_read_failure(self.client, call, operation, exchange, zero)
        if failed is not None:
            if exchange.status == 404 and failed.kind == "retry":
                return MutationAttempt.retry(
                    graph_failure(FailureKind.CONFLICT, operation, "conflicting item is not readable yet")
                )
            return failed
        received = receipt(call, exchange.request_id, now=self.client.now())
        try:
            item = _response_item(exchange)
        except (ValueError, TypeError, UnicodeError):
            return MutationAttempt.retry(
                graph_failure(FailureKind.PROTOCOL, operation, "provider returned an invalid item response")
            )
        received = receipt(call, exchange.request_id, item.id, self.client.now())
        if not item.is_folder and not item.is_package and not item.quick_xor_hash:
            return MutationAttempt.retry(
                graph_failure(
                    FailureKind.AVAILABILITY,
                    operation,
                    "provider has not reported the existing file's content hash yet",
                )
            )
        from .quick_xor_hash import compute_quick_xor_hash

        identical = (
            not item.is_folder
            and not item.is_package
            and _go_equal_fold(item.name, input.name)
            and item.size_bytes == len(content)
            and item.quick_xor_hash == compute_quick_xor_hash(content)
        )
        if identical:
            return MutationAttempt.branch_result(defs.UPLOADED, UploadFileOutput(item, True), received)
        if input.conflict_behavior == "fail" and "nameAlreadyExists" in codes:
            return MutationAttempt.branch_result(
                defs.ALREADY_EXISTS,
                UploadFileOutput(item),
                received,
                graph_failure(FailureKind.CONFLICT, operation, "an item with this name already exists"),
            )
        return MutationAttempt.branch_result(
            defs.PROVIDER_REJECTED,
            zero,
            received,
            graph_failure(
                FailureKind.CONFLICT,
                operation,
                "provider rejected the upload because the item is locked or conflicts",
            ),
        )


class CreateFolderOperation:
    """POST one folder with fail-on-conflict and read-back reconciliation."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return stable createFolder identity and branches."""
        return defs.CREATE_FOLDER_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CreateFolderInput) -> IdempotencyKey:
        """Use the stable connector call ID as the receipt key."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateFolderInput) -> MutationAttempt[CreateFolderOutput]:
        """Create a folder or read the existing item after a name conflict."""
        operation = "createFolder"
        zero = CreateFolderOutput()
        try:
            validate_ids(input.drive_id, input.parent_folder_id)
            validate_name(input.name, True)
        except ValueError as error:
            return MutationAttempt.branch_result(
                defs.DEFECT, zero, Receipt(), graph_failure(FailureKind.VALIDATION, operation, str(error))
            )
        credentials, failure = await self.client.resolve_credentials(call, operation, input.drive_id)
        if failure is not None and failure.kind is FailureKind.AVAILABILITY:
            return MutationAttempt.retry(failure)
        if failure is not None:
            return _write_credential_failure(call, failure, zero)
        if credentials is None:
            return MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)
        body = json.dumps(
            {"@microsoft.graph.conflictBehavior": "fail", "folder": {}, "name": input.name},
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode()
        target = (
            self.client.item_url(input.drive_id, input.parent_folder_id)
            + "/children?"
            + odata_query(("@microsoft.graph.conflictBehavior", "fail"))
        )
        exchange = await self.client.send(
            call, credentials, "POST", target, body=body, content_type="application/json"
        )
        credentials = exchange.credentials or credentials
        received = receipt(call, exchange.request_id, now=self.client.now())
        if exchange.error == "defect":
            return MutationAttempt.branch_result(
                defs.DEFECT,
                zero,
                received,
                graph_failure(FailureKind.LOCAL_DEFECT, operation, "provider request could not be built"),
            )
        if exchange.error:
            return MutationAttempt.retry(
                graph_failure(FailureKind.TRANSPORT, operation, "provider folder outcome is unknown")
            )
        codes = read_error_tokens(exchange.body, ERROR_POINTERS)
        if 200 <= exchange.status < 300:
            try:
                item = _response_item(exchange)
                if not item.is_folder:
                    raise ValueError("not folder")
            except (ValueError, TypeError, UnicodeError):
                return MutationAttempt.retry(
                    graph_failure(
                        FailureKind.PROTOCOL, operation, "provider returned an invalid folder response"
                    )
                )
            return MutationAttempt.branch_result(
                defs.CREATED,
                CreateFolderOutput(item),
                receipt(call, exchange.request_id, item.id, self.client.now()),
            )
        if exchange.status == 409 and "nameAlreadyExists" in codes:
            return await self._read_back(call, credentials, input)
        if retryable_status(exchange.status, codes):
            delay = parse_retry_after(
                (exchange.headers or httpx.Headers()).get("Retry-After", ""), self.client.now()
            )
            return MutationAttempt.retry(
                graph_failure(
                    status_failure_kind(exchange.status, codes),
                    operation,
                    "provider temporarily rejected the folder creation",
                ),
                delay,
            )
        if not _is_definite_write_refusal(exchange):
            # Another 409, an unlisted status, or an unreadable body leaves the creation unsettled.
            return MutationAttempt.retry(
                graph_failure(
                    FailureKind.PROTOCOL,
                    operation,
                    "provider answer did not settle the folder creation, so it repeats",
                )
            )
        return MutationAttempt.branch_result(
            defs.PROVIDER_REJECTED,
            zero,
            received,
            graph_failure(
                status_failure_kind(exchange.status, codes),
                operation,
                "provider rejected the folder creation",
            ),
        )

    async def _read_back(
        self, call: Call, credentials: Any, input: CreateFolderInput
    ) -> MutationAttempt[CreateFolderOutput]:
        operation = "createFolder"
        zero = CreateFolderOutput()
        target = (
            self.client.child_url(input.drive_id, input.parent_folder_id, input.name)
            + "?"
            + odata_query(("$select", ITEM_FIELDS))
        )
        exchange = await self.client.send(call, credentials, "GET", target)
        failed = _mutation_read_failure(self.client, call, operation, exchange, zero)
        if failed is not None:
            if exchange.status == 404 and failed.kind == "retry":
                return MutationAttempt.retry(
                    graph_failure(FailureKind.CONFLICT, operation, "conflicting item is not readable yet")
                )
            return failed
        received = receipt(call, exchange.request_id, now=self.client.now())
        try:
            item = _response_item(exchange)
        except (ValueError, TypeError, UnicodeError):
            return MutationAttempt.retry(
                graph_failure(FailureKind.PROTOCOL, operation, "provider returned an invalid item response")
            )
        received = receipt(call, exchange.request_id, item.id, self.client.now())
        if item.is_folder:
            return MutationAttempt.branch_result(defs.CREATED, CreateFolderOutput(item, True), received)
        return MutationAttempt.branch_result(
            defs.NAME_CONFLICT,
            CreateFolderOutput(item),
            received,
            graph_failure(FailureKind.CONFLICT, operation, "a file already has this name"),
        )


class DeleteItemOperation:
    """Move an item to the recycle bin and accept an already absent item."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return defs.DELETE_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeleteItemInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeleteItemInput) -> MutationAttempt[DeleteItemOutput]:
        """Delete the item, or report the absent state on 404."""
        operation = "deleteItem"
        zero = DeleteItemOutput()
        try:
            _validate_item_target(input.drive_id, input.item_id)
        except ValueError as error:
            return _item_defect(operation, zero, str(error))
        credential, failed = await _resolve_item_write(self.client, call, operation, input.drive_id, zero)
        if failed is not None:
            return failed
        assert credential is not None
        exchange = await self.client.send(
            call, credential, "DELETE", self.client.item_url(input.drive_id, input.item_id)
        )
        received = receipt(call, exchange.request_id, input.item_id, self.client.now())
        if not exchange.error and exchange.status in (204, 404):
            return MutationAttempt.branch_result(defs.DELETED, DeleteItemOutput(input.item_id), received)
        return _item_write_failure(self.client, operation, exchange, zero, received, has_not_found=False)


class RenameItemOperation:
    """Set the absolute name of one file or folder."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated rename contract."""
        return defs.RENAME_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, _: RenameItemInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: RenameItemInput) -> MutationAttempt[RenameItemOutput]:
        """Rename an item with a repeatable absolute patch."""
        operation = "renameItem"
        try:
            _validate_item_target(input.drive_id, input.item_id)
            validate_name(input.name, False)
        except ValueError as error:
            return _item_defect(operation, RenameItemOutput(), str(error))
        return await _invoke_item_patch(
            self.client,
            call,
            operation,
            input.drive_id,
            input.item_id,
            {"name": input.name},
            defs.RENAMED,
            RenameItemOutput(),
            RenameItemOutput,
        )


class MoveItemOperation:
    """Set the absolute parent folder of an item in its drive."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated move contract."""
        return defs.MOVE_ITEM_DEFINITION

    def idempotency_key(self, call_id: CallID, _: MoveItemInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: MoveItemInput) -> MutationAttempt[MoveItemOutput]:
        """Move one item to the requested folder or root."""
        operation = "moveItem"
        try:
            _validate_item_target(input.drive_id, input.item_id)
            validate_ids(input.drive_id, input.parent_folder_id)
            if not input.parent_folder_id or input.item_id == input.parent_folder_id:
                raise ValueError("item ID or destination folder ID is invalid")
        except ValueError as error:
            return _item_defect(operation, MoveItemOutput(), str(error))
        return await _invoke_item_patch(
            self.client,
            call,
            operation,
            input.drive_id,
            input.item_id,
            {"parentReference": {"id": input.parent_folder_id}},
            defs.MOVED,
            MoveItemOutput(),
            MoveItemOutput,
        )


class CopyFileOperation:
    """Queue a copy and read the destination before any permitted resend."""

    def __init__(self, client: Client) -> None:
        """Bind the Graph client."""
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated copy contract."""
        return defs.COPY_FILE_DEFINITION

    def idempotency_key(self, call_id: CallID, _: CopyFileInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt and dispatch fence."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CopyFileInput) -> MutationAttempt[CopyFileOutput]:
        """Queue a copy or report uncertainty when the send cap is reached."""
        operation = "copyFile"
        zero = CopyFileOutput()
        try:
            _validate_item_target(input.drive_id, input.item_id)
            validate_ids(input.destination_drive_id, input.destination_folder_id)
            validate_name(input.name, False)
            if not input.destination_folder_id or (
                input.drive_id == input.destination_drive_id and input.item_id == input.destination_folder_id
            ):
                raise ValueError("source or destination is invalid")
        except ValueError as error:
            return _item_defect(operation, zero, str(error))
        try:
            fence = Fence(
                call, defs.COPY_FILE_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return MutationAttempt.branch_result(
                defs.DEFECT,
                zero,
                Receipt(),
                graph_failure(FailureKind.LOCAL_DEFECT, operation, "copy dispatch checkpoint is invalid"),
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                graph_failure(
                    FailureKind.LOCAL_DEFECT, operation, "copy dispatch checkpoint could not be read"
                )
            )
        prior_sends = decision.prior_send_upper_bound
        credential, credential_failure = await self.client.resolve_credentials(
            call, operation, input.drive_id
        )
        if credential_failure is not None:
            if prior_sends or credential_failure.kind == FailureKind.AVAILABILITY:
                return MutationAttempt.retry(credential_failure)
            return MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), credential_failure)
        assert credential is not None

        base_output = CopyFileOutput(input.destination_drive_id, input.destination_folder_id, input.name)
        if not input.destination_drive_id and credential.auth_method_id == "microsoft-app-only":
            if prior_sends and decision.kind == DecisionKind.READ_BACK_REQUIRED:
                return _uncertain_copy(
                    base_output, "copy destination cannot be read after authorization changed"
                )
            why = graph_failure(
                FailureKind.VALIDATION,
                operation,
                "destinationDriveId is required with app-only authorization",
            )
            return (
                MutationAttempt.retry(why)
                if prior_sends
                else MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), why)
            )

        target = (
            self.client.child_url(input.destination_drive_id, input.destination_folder_id, input.name)
            + "?"
            + odata_query(("$select", ITEM_FIELDS))
        )
        read = await self.client.send(call, credential, "GET", target)
        if failed := self._destination_outcome(call, input, read, prior_sends):
            return failed
        if decision.kind == DecisionKind.READ_BACK_REQUIRED:
            return _uncertain_copy(
                base_output, "copy destination cannot be uniquely confirmed after the send cap"
            )

        credential = read.credentials or credential
        try:
            exchange = await fence.dispatch(partial(self._send_copy, call, credential, input))
        except (CheckpointError, InsufficientAttemptTimeError, TimeoutError):
            return MutationAttempt.retry(
                graph_failure(FailureKind.TRANSPORT, operation, "copy send outcome is unknown")
            )
        return await self._copy_response(call, input, exchange, fence, prior_sends, base_output)

    def _destination_outcome(
        self, call: Call, input: CopyFileInput, exchange: Exchange, prior_sends: int
    ) -> MutationAttempt[CopyFileOutput] | None:
        operation = "copyFile"
        zero = CopyFileOutput()
        outcome = self.client.failed_read(
            call,
            operation,
            exchange,
            not_found_branch=defs.NAME_CONFLICT,
            provider_rejected_branch=defs.PROVIDER_REJECTED,
            invalid_branch=defs.INVALID_RESPONSE,
            defect_branch=defs.DEFECT,
        )
        if outcome is not None:
            branch, reason, delay, received = outcome
            if branch == defs.NAME_CONFLICT:
                return None
            if prior_sends or not branch:
                return MutationAttempt.retry(reason, 0 if prior_sends else delay)
            return MutationAttempt.branch_result(branch, zero, received, reason)
        try:
            item = _response_item(exchange)
            if item.name != input.name or item.is_folder:
                raise ValueError("unexpected copy destination")
        except (ValueError, TypeError, UnicodeError):
            reason = graph_failure(
                FailureKind.PROTOCOL, operation, "provider returned invalid copy destination metadata"
            )
            if prior_sends:
                return MutationAttempt.retry(reason)
            received = receipt(call, exchange.request_id, now=self.client.now())
            return MutationAttempt.branch_result(defs.INVALID_RESPONSE, zero, received, reason)
        if prior_sends == 0:
            reason = graph_failure(FailureKind.CONFLICT, operation, "destination name already exists")
            return MutationAttempt.branch_result(defs.NAME_CONFLICT, zero, Receipt(), reason)
        return None

    async def _send_copy(
        self, call: Call, credentials: Credentials, input: CopyFileInput, _deadline: datetime
    ) -> Exchange:
        parent = {"id": input.destination_folder_id}
        if input.destination_drive_id:
            parent["driveId"] = input.destination_drive_id
        body = _item_payload({"name": input.name, "parentReference": parent})
        source = self.client.item_url(input.drive_id, input.item_id) + "/copy"
        return await self.client.send(
            call, credentials, "POST", source, body=body, content_type="application/json"
        )

    async def _copy_response(
        self,
        call: Call,
        input: CopyFileInput,
        exchange: Exchange,
        fence: Fence,
        prior_sends: int,
        output: CopyFileOutput,
    ) -> MutationAttempt[CopyFileOutput]:
        operation = "copyFile"
        if exchange.error == "defect":
            return MutationAttempt.branch_result(
                defs.DEFECT,
                CopyFileOutput(),
                Receipt(),
                graph_failure(FailureKind.LOCAL_DEFECT, operation, "provider request could not be built"),
            )
        if exchange.error:
            return MutationAttempt.retry(
                graph_failure(FailureKind.TRANSPORT, operation, "copy send outcome is unknown")
            )
        received = receipt(call, exchange.request_id, input.item_id, self.client.now())
        if exchange.status == 202:
            return MutationAttempt.branch_result(defs.QUEUED, replace(output, is_queued=True), received)
        codes = read_error_tokens(exchange.body, ERROR_POINTERS)
        kind = status_failure_kind(exchange.status, codes)
        is_rejected_before_acceptance = exchange.status in (429, 503)
        if not is_rejected_before_acceptance and (
            prior_sends
            or retryable_status(exchange.status, codes)
            or not _is_definite_item_refusal(exchange.status, codes)
        ):
            return MutationAttempt.retry(graph_failure(kind, operation, "copy outcome is unknown"))
        try:
            await fence.record_can_resend()
        except CheckpointError:
            return MutationAttempt.retry(
                graph_failure(
                    FailureKind.AVAILABILITY, operation, "copy rejection checkpoint could not be recorded"
                )
            )
        if is_rejected_before_acceptance:
            return MutationAttempt.retry(
                graph_failure(kind, operation, "provider temporarily rejected the copy"),
                _item_retry_delay(self.client, exchange),
            )
        return MutationAttempt.branch_result(
            defs.PROVIDER_REJECTED,
            CopyFileOutput(),
            received,
            graph_failure(kind, operation, "provider rejected the copy"),
        )


def _validate_item_target(drive_id: str, item_id: str) -> None:
    validate_ids(drive_id, item_id)
    if not item_id or item_id == "root":
        raise ValueError("itemId must identify a file or folder other than root")


def _item_defect(operation: str, zero: T, message: str) -> MutationAttempt[T]:
    return MutationAttempt.branch_result(
        defs.DEFECT, zero, Receipt(), graph_failure(FailureKind.VALIDATION, operation, message)
    )


async def _resolve_item_write(
    client: Client, call: Call, operation: str, drive_id: str, zero: T
) -> tuple[Credentials | None, MutationAttempt[T] | None]:
    credentials, failure = await client.resolve_credentials(call, operation, drive_id)
    if failure is None:
        return credentials, None
    if failure.kind == FailureKind.AVAILABILITY:
        return None, MutationAttempt.retry(failure)
    return None, MutationAttempt.branch_result(defs.DEFECT, zero, Receipt(), failure)


def _item_payload(payload: object) -> bytes:
    return json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()


async def _invoke_item_patch(
    client: Client,
    call: Call,
    operation: str,
    drive_id: str,
    item_id: str,
    payload: object,
    success_branch: str,
    zero: T,
    output: Callable[[DriveItem], T],
) -> MutationAttempt[T]:
    credential, failed = await _resolve_item_write(client, call, operation, drive_id, zero)
    if failed is not None:
        return failed
    assert credential is not None
    exchange = await client.send(
        call,
        credential,
        "PATCH",
        client.item_url(drive_id, item_id),
        body=_item_payload(payload),
        content_type="application/json",
    )
    received = receipt(call, exchange.request_id, item_id, client.now())
    if not exchange.error and exchange.status == 200:
        try:
            item = _response_item(exchange)
            if item.id != item_id:
                raise ValueError("unexpected item ID")
        except (ValueError, TypeError, UnicodeError):
            return MutationAttempt.retry(
                graph_failure(FailureKind.PROTOCOL, operation, "item update response is invalid")
            )
        return MutationAttempt.branch_result(success_branch, output(item), received)
    return _item_write_failure(client, operation, exchange, zero, received, has_not_found=True)


def _item_write_failure(
    client: Client, operation: str, exchange: Exchange, zero: T, received: Receipt, *, has_not_found: bool
) -> MutationAttempt[T]:
    if exchange.error == "defect":
        return MutationAttempt.branch_result(
            defs.DEFECT,
            zero,
            received,
            graph_failure(FailureKind.LOCAL_DEFECT, operation, "provider request could not be built"),
        )
    if exchange.error:
        return MutationAttempt.retry(
            graph_failure(FailureKind.TRANSPORT, operation, "item write outcome is unknown")
        )
    codes = read_error_tokens(exchange.body, ERROR_POINTERS)
    kind = status_failure_kind(exchange.status, codes)
    if retryable_status(exchange.status, codes):
        return MutationAttempt.retry(
            graph_failure(kind, operation, "provider temporarily rejected item write"),
            _item_retry_delay(client, exchange),
        )
    if not _is_definite_item_refusal(exchange.status, codes):
        return MutationAttempt.retry(graph_failure(kind, operation, "item write outcome is unknown"))
    if has_not_found and exchange.status == 404:
        return MutationAttempt.branch_result(
            defs.NOT_FOUND,
            zero,
            received,
            graph_failure(FailureKind.NOT_FOUND, operation, "item or destination folder was not found"),
        )
    return MutationAttempt.branch_result(
        defs.PROVIDER_REJECTED, zero, received, graph_failure(kind, operation, "provider rejected item write")
    )


def _is_definite_item_refusal(status: int, codes: tuple[str, ...]) -> bool:
    return bool(codes) and status in (400, 401, 403, 404, 411, 413, 414, 415, 422)


def _item_retry_delay(client: Client, exchange: Exchange) -> float:
    return parse_retry_after((exchange.headers or httpx.Headers()).get("Retry-After", ""), client.now())


def _uncertain_copy(output: CopyFileOutput, message: str) -> MutationAttempt[CopyFileOutput]:
    return MutationAttempt.uncertain(
        output, graph_failure(FailureKind.TRANSPORT, "copyFile", message), Receipt()
    )
