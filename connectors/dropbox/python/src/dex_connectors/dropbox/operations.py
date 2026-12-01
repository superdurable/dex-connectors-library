# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Dropbox operation validation and Go-compatible provider decisions."""

from __future__ import annotations

import base64
import binascii
import json
from collections.abc import Callable
from datetime import datetime, timedelta
from functools import partial
from typing import TYPE_CHECKING, Any, TypeVar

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
    Decision,
    DecisionKind,
    DispatchNotAllowedError,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated import definitions as defs
from .client import Exchange
from .models import (
    ContinueFolderInput,
    DeletedPath,
    DeletePathInput,
    DownloadedFile,
    DownloadFileInput,
    EnsuredFolder,
    EnsureFolderInput,
    EntryMetadata,
    FolderPage,
    GetMetadataInput,
    ListFolderInput,
    SearchFilesInput,
    SearchFilesPage,
    TransferPathInput,
    UploadedFile,
    UploadFileInput,
)

if TYPE_CHECKING:
    from .client import Client

Output = TypeVar("Output")


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "dropbox", operation, message)


def _query_branch(
    operation: str,
    branch: str,
    empty: Output,
    kind: FailureKind,
    message: str,
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, empty, Receipt(), _failure(operation, kind, message))


def _query_retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[Output]:
    return QueryAttempt.retry(_failure(operation, kind, message), delay)


def _mutation_branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[UploadedFile]:
    return MutationAttempt.branch_result(
        branch, UploadedFile(), Receipt(), _failure("uploadFile", kind, message)
    )


def _mutation_retry(kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[UploadedFile]:
    return MutationAttempt.retry(_failure("uploadFile", kind, message), delay)


def _valid_path(path: str, *, allow_root: bool) -> bool:
    if path == "":
        return allow_root
    try:
        if len(path.encode("utf-8")) > 4096:
            return False
    except UnicodeError:
        return False
    if any(ord(character) < 32 or ord(character) == 127 for character in path):
        return False
    return path.startswith(("/", "id:", "ns:", "rev:"))


def _field(value: dict[str, Any], key: str) -> str:
    result = value.get(key, "")
    if result is None:
        return ""
    if not isinstance(result, str):
        raise ValueError("Dropbox metadata field has an invalid type")
    return result


def _entry(raw: object, *, upload: bool = False) -> EntryMetadata:
    if not isinstance(raw, dict):
        raise ValueError("Dropbox entry is not an object")
    kind = "file" if upload else _field(raw, ".tag")
    if kind not in ("file", "folder"):
        raise ValueError("Dropbox entry kind is invalid")
    result = EntryMetadata(
        id=_field(raw, "id"),
        name=_field(raw, "name"),
        path_display=_field(raw, "path_display"),
        kind=kind,
    )
    if not result.id or not result.name or not result.path_display:
        raise ValueError("Dropbox entry identity is incomplete")
    return result


def _json_body(body: bytes) -> object:
    return json.loads(body)


def _folder_page(body: bytes) -> FolderPage:
    wire = _json_body(body)
    if not isinstance(wire, dict):
        raise ValueError("Dropbox folder page is not an object")
    entries = wire.get("entries")
    has_more = wire.get("has_more")
    cursor = _field(wire, "cursor")
    if not isinstance(entries, list) or not isinstance(has_more, bool) or not cursor:
        raise ValueError("Dropbox folder page is incomplete")
    return FolderPage(tuple(_entry(item) for item in entries), cursor, has_more)


def _entry_body(body: bytes) -> EntryMetadata:
    return _entry(_json_body(body))


def _error_summary(body: bytes) -> str:
    try:
        wire = _json_body(body)
        return _field(wire, "error_summary") if isinstance(wire, dict) else ""
    except (ValueError, UnicodeError):
        return ""


def _query_result(
    operation: str,
    exchange: Exchange,
    empty: Output,
    happy: str,
    decode: Callable[[bytes], Output],
    *,
    not_found: str = "",
    cursor_expired: str = "",
) -> QueryAttempt[Output]:
    if exchange.error == "credential":
        return _query_branch(
            operation,
            defs.DEFECT,
            empty,
            FailureKind.AUTHENTICATION,
            "connection credentials are unavailable or invalid",
        )
    if exchange.error == "refresh":
        return _query_retry(operation, FailureKind.AVAILABILITY, "Dropbox credentials could not be refreshed")
    if exchange.error == "request":
        return _query_retry(operation, FailureKind.TRANSPORT, "Dropbox request failed")
    if exchange.status == 429:
        return _query_retry(
            operation, FailureKind.RATE_LIMIT, "Dropbox rate limited the request", exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return _query_retry(
            operation, FailureKind.AVAILABILITY, "Dropbox is temporarily unavailable", exchange.retry_after
        )
    if exchange.status == 409:
        summary = _error_summary(exchange.body)
        if not_found and summary.startswith("path/not_found"):
            return _query_branch(
                operation, not_found, empty, FailureKind.NOT_FOUND, "Dropbox did not find the resource"
            )
        if cursor_expired and summary.startswith("reset/"):
            return _query_branch(
                operation,
                cursor_expired,
                empty,
                FailureKind.PROVIDER_REJECTION,
                "Dropbox folder cursor expired",
            )
    if exchange.status != 200:
        return _query_branch(
            operation,
            defs.PROVIDER_REJECTED,
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Dropbox rejected HTTP {exchange.status}",
        )
    if exchange.error == "too_large":
        return _query_branch(
            operation,
            defs.INVALID_RESPONSE,
            empty,
            FailureKind.RESPONSE_TOO_LARGE,
            "Dropbox response exceeded the configured limit",
        )
    if exchange.error:
        return _query_retry(operation, FailureKind.TRANSPORT, "Dropbox response was interrupted")
    try:
        result = decode(exchange.body)
    except (ValueError, TypeError, UnicodeError):
        return _query_branch(
            operation, defs.INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "Dropbox returned invalid JSON"
        )
    return QueryAttempt.branch_result(happy, result, Receipt())


class ListFolderOperation:
    """List one bounded page of direct child entries."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated folder Query contract."""
        return defs.LIST_FOLDER_DEFINITION

    async def invoke(self, call: Call, input: ListFolderInput) -> QueryAttempt[FolderPage]:
        """Validate a folder path and list one provider page."""
        if not _valid_path(input.path, allow_root=True) or not 1 <= input.limit <= 2000:
            return _query_branch(
                "listFolder",
                defs.DEFECT,
                FolderPage(),
                FailureKind.VALIDATION,
                "folder path or page limit is invalid",
            )
        exchange = await self.client.post_json(
            call, "/2/files/list_folder", {"path": input.path, "limit": input.limit}
        )
        return _query_result(
            "listFolder", exchange, FolderPage(), defs.LISTED, _folder_page, not_found=defs.NOT_FOUND
        )


class GetMetadataOperation:
    """Read one Dropbox file or folder identity."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated metadata Query contract."""
        return defs.GET_METADATA_DEFINITION

    async def invoke(self, call: Call, input: GetMetadataInput) -> QueryAttempt[EntryMetadata]:
        """Validate a path or stable identifier and read its metadata."""
        if not _valid_path(input.path, allow_root=False):
            return _query_branch(
                "getMetadata",
                defs.DEFECT,
                EntryMetadata(),
                FailureKind.VALIDATION,
                "file or folder path is invalid",
            )
        exchange = await self.client.post_json(call, "/2/files/get_metadata", {"path": input.path})
        return _query_result(
            "getMetadata", exchange, EntryMetadata(), defs.FOUND, _entry_body, not_found=defs.NOT_FOUND
        )


class ContinueFolderOperation:
    """Read a folder continuation page or later change set."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated continuation Query contract."""
        return defs.CONTINUE_FOLDER_DEFINITION

    async def invoke(self, call: Call, input: ContinueFolderInput) -> QueryAttempt[FolderPage]:
        """Validate and send a Dropbox folder cursor."""
        try:
            is_valid = bool(input.cursor) and len(input.cursor.encode()) <= 4096
        except UnicodeError:
            is_valid = False
        if not is_valid or any(character in input.cursor for character in "\r\n\x00"):
            return _query_branch(
                "continueFolder",
                defs.DEFECT,
                FolderPage(),
                FailureKind.VALIDATION,
                "folder cursor is invalid",
            )
        exchange = await self.client.post_json(
            call, "/2/files/list_folder/continue", {"cursor": input.cursor}
        )
        return _query_result(
            "continueFolder",
            exchange,
            FolderPage(),
            defs.LISTED,
            _folder_page,
            cursor_expired=defs.CURSOR_EXPIRED,
        )


class DownloadFileOperation:
    """Read bounded file bytes with provider file identity."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated download Query contract."""
        return defs.DOWNLOAD_FILE_DEFINITION

    async def invoke(self, call: Call, input: DownloadFileInput) -> QueryAttempt[DownloadedFile]:
        """Download one file and return Base64 content."""
        empty = DownloadedFile()
        if not _valid_path(input.path, allow_root=False):
            return _query_branch(
                "downloadFile", defs.DEFECT, empty, FailureKind.VALIDATION, "file path is invalid"
            )
        exchange = await self.client.download(call, input.path)
        if exchange.error == "credential":
            return _query_branch(
                "downloadFile",
                defs.DEFECT,
                empty,
                FailureKind.AUTHENTICATION,
                "connection credentials are unavailable or invalid",
            )
        if exchange.error == "refresh":
            return _query_retry(
                "downloadFile", FailureKind.AVAILABILITY, "Dropbox credentials could not be refreshed"
            )
        if exchange.error == "request":
            return _query_retry("downloadFile", FailureKind.TRANSPORT, "Dropbox download request failed")
        if exchange.status == 429:
            return _query_retry(
                "downloadFile",
                FailureKind.RATE_LIMIT,
                "Dropbox rate limited the download",
                exchange.retry_after,
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _query_retry(
                "downloadFile",
                FailureKind.AVAILABILITY,
                "Dropbox download is temporarily unavailable",
                exchange.retry_after,
            )
        if exchange.status == 409 and _error_summary(exchange.body).startswith("path/not_found"):
            return _query_branch(
                "downloadFile", defs.NOT_FOUND, empty, FailureKind.NOT_FOUND, "Dropbox did not find the file"
            )
        if exchange.status != 200:
            return _query_branch(
                "downloadFile",
                defs.PROVIDER_REJECTED,
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"Dropbox rejected HTTP {exchange.status}",
            )
        if exchange.error == "too_large":
            return _query_branch(
                "downloadFile",
                defs.TOO_LARGE,
                empty,
                FailureKind.RESPONSE_TOO_LARGE,
                "Dropbox file exceeds the configured download limit",
            )
        if exchange.error:
            return _query_retry(
                "downloadFile", FailureKind.TRANSPORT, "Dropbox download response was interrupted"
            )
        try:
            file = _entry(json.loads(exchange.metadata))
            if file.kind != "file":
                raise ValueError("Dropbox download metadata is not a file")
        except (ValueError, TypeError, UnicodeError):
            return _query_branch(
                "downloadFile",
                defs.INVALID_RESPONSE,
                empty,
                FailureKind.PROTOCOL,
                "Dropbox returned invalid file metadata",
            )
        output = DownloadedFile(file, base64.b64encode(exchange.body).decode(), len(exchange.body))
        return QueryAttempt.branch_result(defs.DOWNLOADED, output, Receipt())


class UploadFileOperation:
    """Replace a bounded Dropbox file with repeatable content."""

    def __init__(self, client: Client) -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated upload Mutation contract."""
        return defs.UPLOAD_FILE_DEFINITION

    def idempotency_key(self, call_id: CallID, _input: UploadFileInput) -> IdempotencyKey:
        """Record stable call identity while Dropbox deduplicates by absolute replacement."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UploadFileInput) -> MutationAttempt[UploadedFile]:
        """Send the same bytes to the same path on every safe retry."""
        if not input.path.startswith("/") or not _valid_path(input.path, allow_root=False):
            return _mutation_branch(defs.DEFECT, FailureKind.VALIDATION, "upload path must be absolute")
        if len(input.content_base64) * 3 // 4 > self.client.max_upload_bytes:
            return _mutation_branch(
                defs.DEFECT, FailureKind.VALIDATION, "upload exceeds the configured byte limit"
            )
        try:
            content = base64.b64decode(input.content_base64, validate=True)
        except (ValueError, binascii.Error):
            return _mutation_branch(
                defs.DEFECT, FailureKind.VALIDATION, "upload content must be bounded Base64"
            )
        if len(content) > self.client.max_upload_bytes:
            return _mutation_branch(
                defs.DEFECT, FailureKind.VALIDATION, "upload content must be bounded Base64"
            )
        exchange = await self.client.upload(call, input.path, content)
        if exchange.error == "credential" and exchange.status == 0:
            if call.context is not None and call.context.attempt > 1:
                # An earlier attempt may have stored the file, so defect would misreport it.
                return _mutation_retry(
                    FailureKind.AUTHENTICATION,
                    "connection credentials are unavailable or invalid after a possible earlier upload",
                )
            return _mutation_branch(
                defs.DEFECT, FailureKind.AUTHENTICATION, "connection credentials are unavailable or invalid"
            )
        if exchange.error == "credential":
            return _mutation_retry(
                FailureKind.PROTOCOL,
                "Dropbox echoed the access token, so the overwrite is repeated",
                exchange.retry_after,
            )
        if exchange.error == "refresh":
            return _mutation_retry(FailureKind.AVAILABILITY, "Dropbox credentials could not be refreshed")
        if exchange.error == "request":
            return _mutation_retry(FailureKind.TRANSPORT, "Dropbox upload request failed")
        if exchange.status == 429:
            return _mutation_retry(
                FailureKind.RATE_LIMIT, "Dropbox rate limited the upload", exchange.retry_after
            )
        if exchange.status == 408 or exchange.status >= 500:
            return _mutation_retry(
                FailureKind.AVAILABILITY, "Dropbox upload is temporarily unavailable", exchange.retry_after
            )
        if exchange.status != 200 and _is_definite_upload_refusal(exchange):
            return _mutation_branch(
                defs.PROVIDER_REJECTED,
                FailureKind.PROVIDER_REJECTION,
                f"Dropbox rejected HTTP {exchange.status}",
            )
        if exchange.status != 200:
            return _mutation_retry(
                FailureKind.PROTOCOL,
                f"Dropbox answered the overwrite with unsettled HTTP {exchange.status}",
                exchange.retry_after,
            )
        # The overwrite is absolute, so an unusable 2xx body repeats it instead of selecting invalidResponse.
        if exchange.error == "too_large":
            return _mutation_retry(
                FailureKind.RESPONSE_TOO_LARGE, "Dropbox upload metadata exceeded the configured limit"
            )
        if exchange.error:
            return _mutation_retry(FailureKind.TRANSPORT, "Dropbox upload response was interrupted")
        try:
            file = _entry(_json_body(exchange.body), upload=True)
        except (ValueError, TypeError, UnicodeError):
            return _mutation_retry(FailureKind.PROTOCOL, "Dropbox returned invalid upload metadata")
        return MutationAttempt.branch_result(defs.UPLOADED, UploadedFile(file), Receipt())


_DEFINITE_REFUSAL_STATUSES = frozenset((400, 401, 403, 404, 411, 413, 414, 415, 422))


def _is_definite_upload_refusal(exchange: Exchange) -> bool:
    """Accept an allowlisted status or Dropbox's documented 409 error, when no stored file is described."""
    if exchange.error:
        return False
    try:
        wire: Any = json.loads(exchange.body)
    except (ValueError, UnicodeDecodeError):
        wire = None
    is_object = isinstance(wire, dict)
    if is_object and wire.get("id") not in (None, ""):
        return False
    if exchange.status in _DEFINITE_REFUSAL_STATUSES:
        return True
    return (
        exchange.status == 409
        and is_object
        and isinstance(wire.get("error_summary"), str)
        and bool(wire["error_summary"])
    )


class SearchFilesOperation:
    """Read a bounded page of files and folders matching a name fragment."""

    def __init__(self, client: Client) -> None:
        """Bind the Dropbox client."""
        if client is None:
            raise TypeError("Dropbox client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the generated search contract."""
        return defs.SEARCH_FILES_DEFINITION

    async def invoke(self, call: Call, input: SearchFilesInput) -> QueryAttempt[SearchFilesPage]:
        """Validate the search before posting it to Dropbox."""
        operation = "searchFiles"
        empty = SearchFilesPage()
        query = input.query
        if (
            not _valid_search_query(query)
            or not _valid_path(input.path, allow_root=True)
            or not 0 <= input.max_results <= 1000
        ):
            return _query_branch(
                operation,
                defs.DEFECT,
                empty,
                FailureKind.VALIDATION,
                "search query, path, or page size is invalid",
            )
        options: dict[str, object] = {"max_results": input.max_results or 20}
        if input.path:
            options["path"] = input.path
        exchange = await self.client.post_json(
            call, "/2/files/search_v2", {"query": query, "options": options}
        )
        return _query_result(operation, exchange, empty, defs.FOUND, _decode_search_page)


class EnsureFolderOperation:
    """Create an absolute folder path or accept an existing folder."""

    def __init__(self, client: Client) -> None:
        """Bind the Dropbox client."""
        if client is None:
            raise TypeError("Dropbox client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated folder contract."""
        return defs.ENSURE_FOLDER_DEFINITION

    def idempotency_key(self, call_id: CallID, _: EnsureFolderInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: EnsureFolderInput) -> MutationAttempt[EnsuredFolder]:
        """Ensure the folder without autorenaming."""
        operation = "ensureFolder"
        if not _absolute_path(input.path):
            return _file_branch(
                operation,
                defs.DEFECT,
                EnsuredFolder(),
                FailureKind.VALIDATION,
                "folder path must be absolute",
            )
        exchange = await self.client.post_json(
            call, "/2/files/create_folder_v2", {"path": input.path, "autorename": False}
        )
        return _file_write(
            operation,
            exchange,
            EnsuredFolder(),
            defs.ENSURED,
            EnsuredFolder(input.path),
            "path/conflict/folder",
            "folder",
        )


class DeletePathOperation:
    """Delete a file or folder, accepting a provider-confirmed absence."""

    def __init__(self, client: Client) -> None:
        """Bind the Dropbox client."""
        if client is None:
            raise TypeError("Dropbox client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated deletion contract."""
        return defs.DELETE_PATH_DEFINITION

    def idempotency_key(self, call_id: CallID, _: DeletePathInput) -> IdempotencyKey:
        """Use the stable call ID for the receipt."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: DeletePathInput) -> MutationAttempt[DeletedPath]:
        """Delete the selected path or ID."""
        operation = "deletePath"
        if not _valid_path(input.path, allow_root=False) or input.path.startswith("rev:"):
            return _file_branch(
                operation, defs.DEFECT, DeletedPath(), FailureKind.VALIDATION, "delete path is invalid"
            )
        exchange = await self.client.post_json(call, "/2/files/delete_v2", {"path": input.path})
        return _file_write(
            operation, exchange, DeletedPath(), defs.DELETED, DeletedPath(input.path), "path_lookup/not_found"
        )


class CopyPathOperation:
    """Copy to a fixed destination, checking it before a permitted resend."""

    def __init__(self, client: Client) -> None:
        """Bind the Dropbox client."""
        if client is None:
            raise TypeError("Dropbox client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated copy contract."""
        return defs.COPY_PATH_DEFINITION

    def idempotency_key(self, call_id: CallID, _: TransferPathInput) -> IdempotencyKey:
        """Use the stable call ID for dispatch checkpoints and receipts."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: TransferPathInput) -> MutationAttempt[EntryMetadata]:
        """Copy without autorenaming the destination."""
        return await _transfer_path(
            self.client,
            call,
            input,
            "copyPath",
            "/2/files/copy_v2",
            self.definition().step_defaults.execute_method_timeout,
            defs.COPIED,
        )


class MovePathOperation:
    """Move to a fixed destination, checking it before a permitted resend."""

    def __init__(self, client: Client) -> None:
        """Bind the Dropbox client."""
        if client is None:
            raise TypeError("Dropbox client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the generated move contract."""
        return defs.MOVE_PATH_DEFINITION

    def idempotency_key(self, call_id: CallID, _: TransferPathInput) -> IdempotencyKey:
        """Use the stable call ID for dispatch checkpoints and receipts."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: TransferPathInput) -> MutationAttempt[EntryMetadata]:
        """Move or rename one entry without autorenaming."""
        return await _transfer_path(
            self.client,
            call,
            input,
            "movePath",
            "/2/files/move_v2",
            self.definition().step_defaults.execute_method_timeout,
            defs.MOVED,
        )


def _valid_search_query(query: str) -> bool:
    # Unicode White_Space excludes Python's extra ASCII record separators.
    whitespace = (
        "\t\n\v\f\r \x85\xa0\u1680\u2000\u2001\u2002\u2003\u2004\u2005"
        "\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"
    )
    try:
        return bool(query) and query.strip(whitespace) == query and len(query.encode()) <= 1000
    except UnicodeError:
        return False


def _decode_search_page(body: bytes) -> SearchFilesPage:
    wire = _json_body(body)
    if not isinstance(wire, dict):
        raise ValueError("Dropbox search page is not an object")
    matches = wire.get("matches")
    has_more = wire.get("has_more")
    cursor = _field(wire, "cursor")
    if not isinstance(matches, list) or not isinstance(has_more, bool) or has_more and not cursor:
        raise ValueError("Dropbox search page is incomplete")
    entries = []
    for match in matches:
        wrapper = match.get("metadata") if isinstance(match, dict) else None
        if not isinstance(wrapper, dict):
            raise ValueError("Dropbox search match is invalid")
        entries.append(_entry(wrapper.get("metadata")))
    return SearchFilesPage(tuple(entries), cursor, has_more)


def _absolute_path(path: str) -> bool:
    return path.startswith("/") and not path.endswith("/") and _valid_path(path, allow_root=False)


def _file_branch(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, value, Receipt(), _failure(operation, kind, message))


def _file_retry(operation: str, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[Output]:
    return MutationAttempt.retry(_failure(operation, kind, message), delay)


def _wrapped_entry(body: bytes) -> EntryMetadata:
    answer = _json_body(body)
    if not isinstance(answer, dict):
        raise ValueError("Dropbox response has no entry envelope")
    return _entry(answer.get("metadata"))


def _definite_write_refusal(exchange: Exchange) -> bool:
    try:
        answer = _json_body(exchange.body)
        if not isinstance(answer, dict) or "metadata" in answer:
            return False
        summary = _field(answer, "error_summary")
    except (ValueError, UnicodeError):
        return False
    if exchange.status == 409:
        return summary.startswith("to/conflict/file/")
    return bool(summary) and exchange.status in (400, 401, 403, 404, 411, 413, 414, 415, 422)


def _file_write(
    operation: str,
    exchange: Exchange,
    zero: Output,
    success: str,
    value: Output,
    accepted_conflict: str,
    required_kind: str = "",
) -> MutationAttempt[Output]:
    status = exchange.status
    if exchange.error == "credential":
        return _file_branch(
            operation,
            defs.DEFECT,
            zero,
            FailureKind.AUTHENTICATION,
            "connection credentials are unavailable or invalid",
        )
    if exchange.error == "refresh":
        return _file_retry(operation, FailureKind.AVAILABILITY, "Dropbox credentials could not be refreshed")
    if exchange.error == "request":
        return _file_retry(operation, FailureKind.TRANSPORT, "Dropbox request failed")
    if status == 429:
        return _file_retry(
            operation, FailureKind.RATE_LIMIT, "Dropbox rate limited the request", exchange.retry_after
        )
    if status == 408 or status >= 500:
        return _file_retry(
            operation, FailureKind.AVAILABILITY, "Dropbox is temporarily unavailable", exchange.retry_after
        )
    if status == 409 and _error_summary(exchange.body).startswith(accepted_conflict):
        return MutationAttempt.branch_result(success, value, Receipt())
    if status != 200:
        if not exchange.error and _definite_write_refusal(exchange):
            return _file_branch(
                operation,
                defs.PROVIDER_REJECTED,
                zero,
                FailureKind.PROVIDER_REJECTION,
                f"Dropbox rejected HTTP {status}",
            )
        return _file_retry(
            operation, FailureKind.AVAILABILITY, "Dropbox write outcome is unknown", exchange.retry_after
        )
    if exchange.error == "too_large":
        return _file_retry(
            operation,
            FailureKind.RESPONSE_TOO_LARGE,
            "Dropbox response exceeded the configured limit",
            exchange.retry_after,
        )
    if exchange.error:
        return _file_retry(operation, FailureKind.TRANSPORT, "Dropbox response was interrupted")
    try:
        entry = _wrapped_entry(exchange.body)
        if required_kind and entry.kind != required_kind:
            raise ValueError("unexpected Dropbox entry type")
    except (ValueError, UnicodeError):
        return _file_retry(
            operation, FailureKind.PROTOCOL, "Dropbox returned invalid JSON", exchange.retry_after
        )
    return MutationAttempt.branch_result(success, value, Receipt())


def _simple_fold(character: str) -> str:
    folded = character.casefold()
    return folded if len(folded) == 1 else character.lower()


def _same_path(left: str, right: str) -> bool:
    return len(left) == len(right) and all(
        _simple_fold(a) == _simple_fold(b) for a, b in zip(left, right, strict=True)
    )


async def _transfer_path(
    client: Client,
    call: Call,
    input: TransferPathInput,
    operation: str,
    endpoint: str,
    execute_timeout: timedelta,
    success: str,
) -> MutationAttempt[EntryMetadata]:
    if (
        not _valid_path(input.from_path, allow_root=False)
        or input.from_path.startswith("rev:")
        or not _absolute_path(input.to_path)
        or _same_path(input.from_path, input.to_path)
    ):
        return _file_branch(
            operation,
            defs.DEFECT,
            EntryMetadata(),
            FailureKind.VALIDATION,
            "source or destination path is invalid",
        )
    try:
        fence = Fence(call, execute_timeout, max_sends=call.max_sends)
    except ValueError:
        return _file_branch(
            operation,
            defs.DEFECT,
            EntryMetadata(),
            FailureKind.LOCAL_DEFECT,
            "transfer dispatch fence is unavailable",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _file_retry(operation, FailureKind.AVAILABILITY, "transfer checkpoint cannot be trusted")
    prior = decision.prior_send_upper_bound
    if prior or decision.kind != DecisionKind.SEND_ALLOWED:
        read = await client.post_json(call, "/2/files/get_metadata", {"path": input.to_path})
        outcome = _transfer_read_back(operation, success, read, decision)
        if outcome is not None:
            return outcome
    payload = {"from_path": input.from_path, "to_path": input.to_path, "autorename": False}
    try:
        response = await fence.dispatch(partial(_send_transfer, client, call, endpoint, payload))
    except (CheckpointError, InsufficientAttemptTimeError, DispatchNotAllowedError):
        return _file_retry(operation, FailureKind.AVAILABILITY, "transfer was not dispatched")
    except TimeoutError:
        response = Exchange(error="request")
    return await _classify_transfer(fence, operation, success, input.to_path, response, prior, call.max_sends)


async def _send_transfer(
    client: Client, call: Call, endpoint: str, payload: object, _deadline: datetime
) -> Exchange:
    return await client.post_json(call, endpoint, payload)


def _transfer_read_back(
    operation: str, success: str, response: Exchange, decision: Decision
) -> MutationAttempt[EntryMetadata] | None:
    requires_confirmation = decision.kind == DecisionKind.READ_BACK_REQUIRED
    if not response.error and response.status == 200:
        try:
            entry = _entry_body(response.body)
        except (ValueError, UnicodeError):
            pass
        else:
            if decision.marker and decision.marker.provider_id == entry.id:
                return MutationAttempt.branch_result(success, entry, Receipt())
            if requires_confirmation:
                return _transfer_uncertain(
                    operation, "destination exists but cannot be attributed to this call"
                )
            return None
    if (
        not response.error
        and response.status == 409
        and _error_summary(response.body).startswith("path/not_found")
    ):
        if requires_confirmation:
            return _transfer_uncertain(operation, "send cap reached and destination is absent")
        return None
    return _file_retry(
        operation, FailureKind.AVAILABILITY, "destination read-back is unavailable", response.retry_after
    )


async def _classify_transfer(
    fence: Fence,
    operation: str,
    success: str,
    destination: str,
    exchange: Exchange,
    prior: int,
    max_sends: int,
) -> MutationAttempt[EntryMetadata]:
    status = exchange.status
    if exchange.error == "credential":
        if prior:
            return _file_retry(operation, FailureKind.AVAILABILITY, "earlier transfer may have succeeded")
        await _record_resend(fence)
        return _file_branch(
            operation,
            defs.DEFECT,
            EntryMetadata(),
            FailureKind.AUTHENTICATION,
            "connection credentials are unavailable or invalid",
        )
    if exchange.error == "refresh":
        await _record_resend(fence)
        return _file_retry(operation, FailureKind.AVAILABILITY, "Dropbox credentials could not be refreshed")
    if exchange.error == "request":
        return _file_retry(operation, FailureKind.TRANSPORT, "Dropbox transfer request failed")
    if status in (429, 503):
        if not await _record_resend(fence):
            return _file_retry(
                operation, FailureKind.AVAILABILITY, "transfer retry checkpoint is unavailable"
            )
        kind = FailureKind.RATE_LIMIT if status == 429 else FailureKind.AVAILABILITY
        return _file_retry(operation, kind, "Dropbox did not process the transfer", exchange.retry_after)
    if status == 408 or status >= 500:
        return _file_retry(
            operation, FailureKind.AVAILABILITY, "Dropbox transfer outcome is unknown", exchange.retry_after
        )
    if status != 200:
        if exchange.error or prior or not _definite_write_refusal(exchange):
            if prior + 1 >= max_sends:
                return _transfer_uncertain(operation, "transfer outcome cannot be confirmed")
            return _file_retry(
                operation, FailureKind.AVAILABILITY, "transfer outcome is unknown", exchange.retry_after
            )
        if not await _record_resend(fence):
            return _file_retry(operation, FailureKind.AVAILABILITY, "refusal checkpoint unavailable")
        return _file_branch(
            operation,
            defs.PROVIDER_REJECTED,
            EntryMetadata(),
            FailureKind.PROVIDER_REJECTION,
            f"Dropbox rejected transfer with HTTP {status}",
        )
    if exchange.error:
        return _file_retry(operation, FailureKind.TRANSPORT, "Dropbox transfer response was interrupted")
    try:
        entry = _wrapped_entry(exchange.body)
        if not _same_path(entry.path_display, destination):
            raise ValueError("unexpected destination")
    except (ValueError, UnicodeError):
        return _file_retry(operation, FailureKind.PROTOCOL, "Dropbox transfer identity was invalid")
    try:
        await fence.record_provider_id(entry.id)
    except CheckpointError:
        # The durable claim still counts this send.
        pass
    return MutationAttempt.branch_result(success, entry, Receipt())


async def _record_resend(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except CheckpointError:
        return False
    return True


def _transfer_uncertain(operation: str, message: str) -> MutationAttempt[EntryMetadata]:
    return MutationAttempt.uncertain(
        EntryMetadata(), _failure(operation, FailureKind.AVAILABILITY, message), Receipt()
    )
