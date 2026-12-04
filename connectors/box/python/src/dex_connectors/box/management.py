# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Box item inspection, search, updates, and bounded creation."""

from __future__ import annotations

import base64
import binascii
import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Generic, Literal, TypeVar, cast
from urllib.parse import urlencode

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

from ._generated import definitions as contracts
from ._generated import models
from .client import Exchange

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_ITEM_ID = re.compile(r"[0-9]{1,40}\Z")
_ACCESS = {"open", "company", "collaborators"}
_Destination = Literal["absent", "matched", "conflicted", "unavailable"]
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}


@dataclass(frozen=True, slots=True)
class _Problem:
    kind: FailureKind
    message: str
    branch: str = ""
    delay: float = 0

    def failure(self, operation: str) -> Failure:
        return Failure(self.kind, "box", operation, self.message)


class _Operation(Generic[_Input, _Output]):
    operation: str

    def __init__(self, client: Client) -> None:
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated Query definition."""
        return self.contract

    def _defect(self, empty: _Output, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(
            "defect", empty, Receipt(), self._failure(FailureKind.VALIDATION, message)
        )

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "box", self.operation, message)

    async def _read(
        self,
        call: Call,
        path: str,
        empty: _Output,
        branch: str,
        decode: Callable[[object], _Output],
        *,
        has_not_found: bool = True,
    ) -> QueryAttempt[_Output]:
        exchange = await self.client._item_request(call, "GET", path)
        problem = _common_problem(exchange, write=False)
        if problem is None and exchange.status != 200:
            problem = (
                _Problem(FailureKind.NOT_FOUND, "Box item was not found", "notFound")
                if exchange.status == 404 and has_not_found
                else _reject(exchange.status)
            )
        if problem is None:
            if exchange.error == "too_large":
                problem = _Problem(
                    FailureKind.RESPONSE_TOO_LARGE,
                    "Box response exceeded the configured limit",
                    "invalidResponse",
                )
            elif exchange.error:
                problem = _Problem(FailureKind.TRANSPORT, "Box response was interrupted")
            else:
                try:
                    return QueryAttempt.branch_result(branch, decode(_decode(exchange.body)), Receipt())
                except ValueError:
                    problem = _Problem(
                        FailureKind.PROTOCOL, "Box response is incomplete or malformed", "invalidResponse"
                    )
        failure = problem.failure(self.operation)
        if problem.branch:
            return QueryAttempt.branch_result(problem.branch, empty, Receipt(), failure)
        return QueryAttempt.retry(failure, problem.delay)


@dataclass(frozen=True, slots=True)
class _Creation(Generic[_Output]):
    path: str
    parent_id: str
    name: str
    branch: str
    empty: _Output
    decode: Callable[[object], _Output]
    item_type: str
    content: bytes | None = None
    digest: str = ""


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated Mutation definition."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Correlate attempts with the original Dex call."""
        return IdempotencyKey(call_id)

    def _outcome(self, empty: _Output, problem: _Problem) -> MutationAttempt[_Output]:
        failure = problem.failure(self.operation)
        if problem.branch == "uncertain":
            return MutationAttempt.uncertain(empty, failure, Receipt())
        if problem.branch:
            return MutationAttempt.branch_result(problem.branch, empty, Receipt(), failure)
        return MutationAttempt.retry(failure, problem.delay)

    def _defect(self, empty: _Output, message: str) -> MutationAttempt[_Output]:
        return self._outcome(empty, _Problem(FailureKind.VALIDATION, message, "defect"))

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        empty: _Output,
        branch: str,
        decode: Callable[[object], _Output],
        payload: object = None,
    ) -> MutationAttempt[_Output]:
        exchange = await self.client._item_request(call, method, path, payload)
        problem = _common_problem(exchange, write=True)
        expected = 204 if method == "DELETE" else 200
        if problem is None and exchange.status != expected:
            if _definite_refusal(exchange):
                problem = (
                    _Problem(FailureKind.NOT_FOUND, "Box item was not found", "notFound")
                    if exchange.status == 404
                    else _reject(exchange.status)
                )
            else:
                problem = _Problem(FailureKind.AVAILABILITY, "Box write outcome is unknown")
        if problem is None:
            if method == "DELETE" and (exchange.body or exchange.error == "too_large"):
                problem = _Problem(FailureKind.PROTOCOL, "Box returned unexpected deletion content")
            elif exchange.error == "too_large":
                problem = _Problem(
                    FailureKind.RESPONSE_TOO_LARGE, "Box response exceeded the configured limit"
                )
            elif exchange.error:
                problem = _Problem(FailureKind.TRANSPORT, "Box response was interrupted")
            else:
                try:
                    raw = None if method == "DELETE" else _decode(exchange.body)
                    return MutationAttempt.branch_result(branch, decode(raw), Receipt())
                except ValueError:
                    problem = _Problem(FailureKind.PROTOCOL, "Box response is incomplete or malformed")
        return self._outcome(empty, problem)

    async def _create(self, call: Call, request: _Creation[_Output]) -> MutationAttempt[_Output]:
        try:
            fence = Fence(call, self.contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
        except ValueError:
            return self._outcome(
                request.empty, _Problem(FailureKind.LOCAL_DEFECT, "dispatch fence is unavailable", "defect")
            )
        decision = await fence.decide()
        unavailable = _Problem(FailureKind.AVAILABILITY, "Box creation checkpoint is unavailable")
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return self._outcome(request.empty, unavailable)
        if decision.kind in {DecisionKind.READ_BACK_REQUIRED, DecisionKind.READ_BACK_THEN_RESEND_ALLOWED}:
            destination = await self._read_destination(call, request)
            if destination == "unavailable":
                return self._outcome(
                    request.empty,
                    _Problem(FailureKind.AVAILABILITY, "Box destination read-back is unavailable"),
                )
            if decision.kind == DecisionKind.READ_BACK_REQUIRED:
                message = {
                    "matched": "matching destination does not identify this Box write",
                    "conflicted": "destination name conflicts with a possible Box write",
                    "absent": "send cap reached without confirming the Box write",
                }[destination]
                return self._outcome(request.empty, _Problem(FailureKind.TRANSPORT, message, "uncertain"))

        prior_sends = decision.prior_send_upper_bound
        can_resend = prior_sends + 1 < call.max_sends
        payload = {"name": request.name, "parent": {"id": request.parent_id}}
        file = (request.name, request.content) if request.content is not None else None
        prepared = await self.client._prepare_item_request(call, "POST", request.path, payload, file=file)
        if isinstance(prepared, Exchange):
            if prior_sends:
                return self._outcome(
                    request.empty,
                    _Problem(FailureKind.AVAILABILITY, "connection unavailable after a possible create"),
                )
            try:
                await fence.record_not_sent()
            except (CheckpointError, DispatchNotAllowedError):
                return self._outcome(request.empty, unavailable)
            problem = (
                _Problem(FailureKind.AUTHENTICATION, "Box credentials are unavailable or invalid", "defect")
                if prepared.error == "credential"
                else _Problem(FailureKind.AVAILABILITY, "credential refresh unavailable")
            )
            return self._outcome(request.empty, problem)

        async def send(_: datetime) -> Exchange:
            return await prepared()

        try:
            exchange = await fence.dispatch(send)
        except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
            return self._outcome(request.empty, unavailable)
        except TimeoutError:
            exchange = Exchange(error="request")
        if exchange.status in (429, 503):
            if not await _record_refusal(fence):
                return self._outcome(request.empty, unavailable)
            kind = FailureKind.RATE_LIMIT if exchange.status == 429 else FailureKind.AVAILABILITY
            return self._outcome(
                request.empty, _Problem(kind, "Box did not process the create", delay=exchange.retry_after)
            )
        if exchange.error or exchange.status == 408 or exchange.status >= 500:
            return await self._unknown_create(call, request, can_resend, exchange.retry_after)
        if exchange.status not in (200, 201):
            if not prior_sends and _definite_refusal(exchange):
                if not await _record_refusal(fence):
                    return self._outcome(request.empty, unavailable)
                return self._outcome(request.empty, _reject(exchange.status))
            return await self._unknown_create(call, request, can_resend)
        try:
            result = request.decode(_decode(exchange.body))
        except ValueError:
            return await self._unknown_create(call, request, can_resend)
        return MutationAttempt.branch_result(request.branch, result, Receipt())

    async def _unknown_create(
        self,
        call: Call,
        request: _Creation[_Output],
        can_resend: bool,
        delay: float = 0,
    ) -> MutationAttempt[_Output]:
        if can_resend or await self._read_destination(call, request) == "unavailable":
            return self._outcome(
                request.empty,
                _Problem(FailureKind.AVAILABILITY, "Box create outcome is unknown", delay=delay),
            )
        return self._outcome(
            request.empty,
            _Problem(
                FailureKind.TRANSPORT,
                "send cap reached without a request-unique confirmation",
                "uncertain",
            ),
        )

    async def _read_destination(self, call: Call, request: _Creation[_Output]) -> _Destination:
        fields = "id,type,name,sha1,size" if request.content is not None else "id,type,name"
        for offset in range(0, 10001, 1000):
            path = f"/2.0/folders/{request.parent_id}/items?fields={fields}&limit=1000&offset={offset}"
            exchange = await self.client._item_request(call, "GET", path)
            if exchange.error or exchange.status != 200:
                return "unavailable"
            try:
                raw = _decode(exchange.body)
                if request.content is None:
                    page = _page(raw)
                    match = next((entry for entry in page.entries if entry.name == request.name), None)
                    if match is not None:
                        return "matched" if match.type == request.item_type else "conflicted"
                    count, total = len(page.entries), page.total_count
                else:
                    document = _object(raw)
                    files = [_file_fields(entry) for entry in _entries(document)]
                    count, total = len(files), _integer(document, "total_count")
                    if total < 0:
                        return "unavailable"
                    for identity, kind, name, digest, size in files:
                        if name != request.name:
                            continue
                        matches = (
                            _valid_id(identity)
                            and kind == "file"
                            and digest.upper() == request.digest
                            and size == len(request.content)
                        )
                        return "matched" if matches else "conflicted"
            except ValueError:
                return "unavailable"
            if offset + count >= total:
                return "absent"
            if not count:
                return "unavailable"
        return "unavailable"


class _ChangeItem(_Mutation[_Input, models.UpdatedBoxItem]):
    async def _update(
        self,
        call: Call,
        item_type: str,
        item_id: str,
        branch: str,
        name: str,
        parent: str,
        access: str,
    ) -> MutationAttempt[models.UpdatedBoxItem]:
        payload: dict[str, object] = {}
        if name:
            payload["name"] = name
        if parent:
            payload["parent"] = {"id": parent}
        if access:
            payload["shared_link"] = {"access": access}

        def decode(raw: object) -> models.UpdatedBoxItem:
            value = _object(raw)
            identity, kind, actual_name = _identity(value)
            actual_parent = _text(_nested(value, "parent"), "id")
            link = _nested(value, "shared_link")
            link_url, link_access = _text(link, "url"), _text(link, "access")
            if (
                identity != item_id
                or kind != item_type
                or not actual_name
                or name
                and name != actual_name
                or parent
                and parent != actual_parent
                or access
                and (not link_url or link_access != access)
            ):
                raise ValueError("Box update response differs from request")
            return models.UpdatedBoxItem(identity, kind, actual_name, actual_parent)

        path = f"/2.0/{item_type}s/{item_id}?fields=id,type,name,parent,shared_link"
        return await self._write(call, "PUT", path, models.UpdatedBoxItem(), branch, decode, payload)


class CreateFolderOperation(_Mutation[models.CreateBoxFolderInput, models.CreatedBoxItem]):
    """Create one named Box folder under a parent folder."""

    contract = contracts.CREATE_FOLDER_DEFINITION
    operation = "createFolder"

    async def invoke(
        self, call: Call, input: models.CreateBoxFolderInput
    ) -> MutationAttempt[models.CreatedBoxItem]:
        """Create one named Box folder under a parent folder."""
        empty = models.CreatedBoxItem()
        if not _valid_id(input.parent_id, root=True) or not _valid_name(input.name):
            return self._defect(empty, "Box source ID, destination ID, or name is invalid")
        return await self._create(
            call,
            _Creation(
                "/2.0/folders",
                input.parent_id,
                input.name,
                "created",
                empty,
                lambda raw: _created_item(raw, "folder", input.parent_id, input.name),
                "folder",
            ),
        )


class CopyFileOperation(_Mutation[models.CopyBoxFileInput, models.CreatedBoxItem]):
    """Copy a Box file to a parent folder under an explicit name."""

    contract = contracts.COPY_FILE_DEFINITION
    operation = "copyFile"

    async def invoke(
        self, call: Call, input: models.CopyBoxFileInput
    ) -> MutationAttempt[models.CreatedBoxItem]:
        """Copy a Box file to a parent folder under an explicit name."""
        empty = models.CreatedBoxItem()
        if (
            not _valid_id(input.file_id)
            or not _valid_id(input.parent_id, root=True)
            or not _valid_name(input.name)
        ):
            return self._defect(empty, "Box source ID, destination ID, or name is invalid")
        return await self._create(
            call,
            _Creation(
                f"/2.0/files/{input.file_id}/copy",
                input.parent_id,
                input.name,
                "copied",
                empty,
                lambda raw: _created_item(raw, "file", input.parent_id, input.name),
                "file",
            ),
        )


class CopyFolderOperation(_Mutation[models.CopyBoxFolderInput, models.CreatedBoxItem]):
    """Copy a Box folder to a parent folder under an explicit name."""

    contract = contracts.COPY_FOLDER_DEFINITION
    operation = "copyFolder"

    async def invoke(
        self, call: Call, input: models.CopyBoxFolderInput
    ) -> MutationAttempt[models.CreatedBoxItem]:
        """Copy a Box folder to a parent folder under an explicit name."""
        empty = models.CreatedBoxItem()
        if (
            not _valid_id(input.folder_id)
            or not _valid_id(input.parent_id, root=True)
            or not _valid_name(input.name)
        ):
            return self._defect(empty, "Box source ID, destination ID, or name is invalid")
        return await self._create(
            call,
            _Creation(
                f"/2.0/folders/{input.folder_id}/copy",
                input.parent_id,
                input.name,
                "copied",
                empty,
                lambda raw: _created_item(raw, "folder", input.parent_id, input.name),
                "folder",
            ),
        )


class UpdateFileOperation(_ChangeItem[models.UpdateBoxFileInput]):
    """Rename or move a file, or create or change its shared link."""

    contract = contracts.UPDATE_FILE_DEFINITION
    operation = "updateFile"

    async def invoke(
        self, call: Call, input: models.UpdateBoxFileInput
    ) -> MutationAttempt[models.UpdatedBoxItem]:
        """Rename or move a file, or create or change its shared link."""
        empty = models.UpdatedBoxItem()
        if not _valid_id(input.file_id) or not _valid_update(
            input.name, input.parent_id, input.shared_link_access
        ):
            return self._defect(empty, "Box item ID or update fields are invalid")
        return await self._update(
            call, "file", input.file_id, "updated", input.name, input.parent_id, input.shared_link_access
        )


class UpdateFolderOperation(_ChangeItem[models.UpdateBoxFolderInput]):
    """Rename or move a folder, or create or change its shared link."""

    contract = contracts.UPDATE_FOLDER_DEFINITION
    operation = "updateFolder"

    async def invoke(
        self, call: Call, input: models.UpdateBoxFolderInput
    ) -> MutationAttempt[models.UpdatedBoxItem]:
        """Rename or move a folder, or create or change its shared link."""
        empty = models.UpdatedBoxItem()
        if not _valid_id(input.folder_id) or not _valid_update(
            input.name, input.parent_id, input.shared_link_access
        ):
            return self._defect(empty, "Box item ID or update fields are invalid")
        return await self._update(
            call, "folder", input.folder_id, "updated", input.name, input.parent_id, input.shared_link_access
        )


class ShareFileOperation(_ChangeItem[models.ShareBoxFileInput]):
    """Create or replace a Box file's shared link access."""

    contract = contracts.SHARE_FILE_DEFINITION
    operation = "shareFile"

    async def invoke(
        self, call: Call, input: models.ShareBoxFileInput
    ) -> MutationAttempt[models.UpdatedBoxItem]:
        """Create or replace a Box file's shared link access."""
        empty = models.UpdatedBoxItem()
        if not _valid_id(input.file_id) or input.access not in _ACCESS:
            return self._defect(empty, "Box item ID or shared link access is invalid")
        return await self._update(call, "file", input.file_id, "shared", "", "", input.access)


class ShareFolderOperation(_ChangeItem[models.ShareBoxFolderInput]):
    """Create or replace a Box folder's shared link access."""

    contract = contracts.SHARE_FOLDER_DEFINITION
    operation = "shareFolder"

    async def invoke(
        self, call: Call, input: models.ShareBoxFolderInput
    ) -> MutationAttempt[models.UpdatedBoxItem]:
        """Create or replace a Box folder's shared link access."""
        empty = models.UpdatedBoxItem()
        if not _valid_id(input.folder_id) or input.access not in _ACCESS:
            return self._defect(empty, "Box item ID or shared link access is invalid")
        return await self._update(call, "folder", input.folder_id, "shared", "", "", input.access)


class CreateFileOperation(_Mutation[models.CreateBoxFileInput, models.CreatedBoxFile]):
    """Upload one new bounded file under a Box folder."""

    contract = contracts.CREATE_FILE_DEFINITION
    operation = "createFile"

    async def invoke(
        self, call: Call, input: models.CreateBoxFileInput
    ) -> MutationAttempt[models.CreatedBoxFile]:
        """Upload one new bounded file under a Box folder."""
        empty = models.CreatedBoxFile()
        if not _valid_id(input.parent_id, root=True) or not _valid_name(input.name):
            return self._defect(empty, "Box parent ID or file name is invalid")
        try:
            content = _bounded_upload(input.content_base64, self.client.max_upload_bytes)
        except ValueError:
            return self._defect(empty, "Box upload content must be bounded nonempty Base64")
        digest = hashlib.sha1(content, usedforsecurity=False).hexdigest().upper()
        return await self._create(
            call,
            _Creation(
                "/2.0/files/content",
                input.parent_id,
                input.name,
                "created",
                empty,
                lambda raw: _created_file(raw, input.parent_id, input.name, digest, len(content)),
                "file",
                content,
                digest,
            ),
        )


class GetFileOperation(_Query[models.GetFileInput, models.BoxFile]):
    """Retrieve one Box file's metadata."""

    contract = contracts.GET_FILE_DEFINITION
    operation = "getFile"

    async def invoke(self, call: Call, input: models.GetFileInput) -> QueryAttempt[models.BoxFile]:
        """Retrieve one Box file's metadata."""
        empty = models.BoxFile()
        if not _valid_id(input.file_id):
            return self._defect(empty, "Box file ID must contain decimal digits")
        return await self._read(
            call,
            f"/2.0/files/{input.file_id}?fields=id,type,name,sha1,size",
            empty,
            "found",
            lambda raw: _file(raw, input.file_id),
        )


class GetFolderOperation(_Query[models.GetFolderInput, models.BoxFolder]):
    """Retrieve one Box folder's metadata."""

    contract = contracts.GET_FOLDER_DEFINITION
    operation = "getFolder"

    async def invoke(self, call: Call, input: models.GetFolderInput) -> QueryAttempt[models.BoxFolder]:
        """Retrieve one Box folder's metadata."""
        empty = models.BoxFolder()
        if not _valid_id(input.folder_id, root=True):
            return self._defect(empty, "Box folder ID must contain decimal digits")
        return await self._read(
            call,
            f"/2.0/folders/{input.folder_id}?fields=id,type,name",
            empty,
            "found",
            lambda raw: _folder(raw, input.folder_id),
        )


class ListFolderItemsOperation(_Query[models.ListFolderItemsInput, models.BoxItemPage]):
    """List one page of files and folders in a Box folder."""

    contract = contracts.LIST_FOLDER_ITEMS_DEFINITION
    operation = "listFolderItems"

    async def invoke(
        self, call: Call, input: models.ListFolderItemsInput
    ) -> QueryAttempt[models.BoxItemPage]:
        """List one page of files and folders in a Box folder."""
        empty = models.BoxItemPage()
        if not _valid_id(input.folder_id, root=True) or not _valid_page(input.limit, input.offset, 1000):
            return self._defect(empty, "Box folder ID or page bounds are invalid")
        path = _path(f"/2.0/folders/{input.folder_id}/items", _page_parameters(input.limit, input.offset))
        return await self._read(call, path, empty, "listed", _page)


class SearchFilesOperation(_Query[models.SearchFilesInput, models.BoxItemPage]):
    """Search accessible Box files by a text query."""

    contract = contracts.SEARCH_FILES_DEFINITION
    operation = "searchFiles"

    async def invoke(self, call: Call, input: models.SearchFilesInput) -> QueryAttempt[models.BoxItemPage]:
        """Search accessible Box files by a text query."""
        empty = models.BoxItemPage()
        if not input.query.strip() or not _valid_page(input.limit, input.offset, 200):
            return self._defect(empty, "Box search query or page bounds are invalid")
        query = {"query": input.query, "type": "file", **_page_parameters(input.limit, input.offset)}
        return await self._read(call, _path("/2.0/search", query), empty, "found", _page, has_not_found=False)


class SearchFoldersOperation(_Query[models.SearchFoldersInput, models.BoxItemPage]):
    """Search accessible Box folders by a text query."""

    contract = contracts.SEARCH_FOLDERS_DEFINITION
    operation = "searchFolders"

    async def invoke(self, call: Call, input: models.SearchFoldersInput) -> QueryAttempt[models.BoxItemPage]:
        """Search accessible Box folders by a text query."""
        empty = models.BoxItemPage()
        if not input.query.strip() or not _valid_page(input.limit, input.offset, 200):
            return self._defect(empty, "Box search query or page bounds are invalid")
        query = {"query": input.query, "type": "folder", **_page_parameters(input.limit, input.offset)}
        return await self._read(call, _path("/2.0/search", query), empty, "found", _page, has_not_found=False)


class DeleteFileOperation(_Mutation[models.DeleteFileInput, models.DeletedBoxItem]):
    """Delete one Box file by ID."""

    contract = contracts.DELETE_FILE_DEFINITION
    operation = "deleteFile"

    async def invoke(
        self, call: Call, input: models.DeleteFileInput
    ) -> MutationAttempt[models.DeletedBoxItem]:
        """Delete one Box file by ID."""
        empty = models.DeletedBoxItem()
        if not _valid_id(input.file_id):
            return self._defect(empty, "Box item ID is invalid")
        return await self._write(
            call,
            "DELETE",
            f"/2.0/files/{input.file_id}",
            empty,
            "deleted",
            lambda _: models.DeletedBoxItem(input.file_id),
        )


class DeleteFolderOperation(_Mutation[models.DeleteFolderInput, models.DeletedBoxItem]):
    """Delete one empty Box folder by ID."""

    contract = contracts.DELETE_FOLDER_DEFINITION
    operation = "deleteFolder"

    async def invoke(
        self, call: Call, input: models.DeleteFolderInput
    ) -> MutationAttempt[models.DeletedBoxItem]:
        """Delete one empty Box folder by ID."""
        empty = models.DeletedBoxItem()
        if not _valid_id(input.folder_id):
            return self._defect(empty, "Box item ID is invalid")
        return await self._write(
            call,
            "DELETE",
            f"/2.0/folders/{input.folder_id}",
            empty,
            "deleted",
            lambda _: models.DeletedBoxItem(input.folder_id),
        )


async def _record_refusal(fence: Fence) -> bool:
    try:
        await fence.record_can_resend()
    except (CheckpointError, DispatchNotAllowedError):
        return False
    return True


def _common_problem(exchange: Exchange, *, write: bool) -> _Problem | None:
    if exchange.error == "credential":
        if write and exchange.status:
            return _Problem(FailureKind.AUTHENTICATION, "Box response contained credential material")
        return _Problem(FailureKind.AUTHENTICATION, "Box credentials are unavailable or invalid", "defect")
    if exchange.error in {"request", "refresh"}:
        return _Problem(FailureKind.AVAILABILITY, "Box provider request failed")
    if exchange.status == 429:
        return _Problem(
            FailureKind.RATE_LIMIT, "Box provider is temporarily unavailable", delay=exchange.retry_after
        )
    if exchange.status == 408 or exchange.status >= 500:
        return _Problem(
            FailureKind.AVAILABILITY, "Box provider is temporarily unavailable", delay=exchange.retry_after
        )
    return None


def _reject(status: int) -> _Problem:
    return _Problem(FailureKind.PROVIDER_REJECTION, f"Box rejected HTTP {status}", "providerRejected")


def _definite_refusal(exchange: Exchange) -> bool:
    if exchange.error or exchange.status not in _REFUSAL_STATUSES:
        return False
    try:
        root = _object(_decode(exchange.body))
        return (
            bool(_text(root, "code"))
            and not _text(root, "id")
            and _text(root, "type") not in {"file", "folder"}
        )
    except ValueError:
        return False


def _valid_id(value: str, *, root: bool = False) -> bool:
    return bool(_ITEM_ID.fullmatch(value)) and (root or value != "0")


def _valid_name(value: str) -> bool:
    return bool(value.strip()) and len(value.encode()) <= 255 and "/" not in value


def _valid_update(name: str, parent: str, access: str) -> bool:
    return (
        bool(name or parent or access)
        and (not name or bool(name.strip()))
        and (not parent or _valid_id(parent, root=True))
        and (not access or access in _ACCESS)
    )


def _valid_page(limit: int, offset: int, maximum: int) -> bool:
    return type(limit) is int and type(offset) is int and 0 <= limit <= maximum and 0 <= offset <= 10000


def _page_parameters(limit: int, offset: int) -> dict[str, str]:
    return {key: str(value) for key, value in (("limit", limit), ("offset", offset)) if value}


def _path(base: str, query: dict[str, str]) -> str:
    return base + "?" + urlencode(sorted(query.items())) if query else base


def _bounded_upload(encoded: str, maximum: int) -> bytes:
    if len(encoded.encode()) // 4 * 3 > maximum:
        raise ValueError("file exceeds byte limit")
    encoded = encoded.replace("\n", "").replace("\r", "")
    try:
        content = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as error:
        raise ValueError("invalid Base64 file") from error
    if not content or len(content) > maximum or base64.b64encode(content).decode() != encoded:
        raise ValueError("invalid or oversized Base64 file")
    return content


def _invalid_json_constant(_: str) -> object:
    raise ValueError("non-JSON constant")


def _decode(body: bytes) -> object:
    return json.loads(body, parse_constant=_invalid_json_constant)


def _object(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ValueError("expected a Box JSON object")
    return cast(dict[str, object], value)


def _nested(value: dict[str, object], key: str) -> dict[str, object]:
    nested = value.get(key)
    return {} if nested is None else _object(nested)


def _text(value: dict[str, object], key: str) -> str:
    text = value.get(key)
    if text is None:
        return ""
    if not isinstance(text, str):
        raise ValueError(f"invalid Box text field {key}")
    return text


def _integer(value: dict[str, object], key: str) -> int:
    number = value.get(key)
    if number is None:
        return 0
    if not isinstance(number, int) or isinstance(number, bool) or not -(1 << 63) <= number < (1 << 63):
        raise ValueError(f"invalid Box integer field {key}")
    return number


def _identity(raw: dict[str, object]) -> tuple[str, str, str]:
    return _text(raw, "id"), _text(raw, "type"), _text(raw, "name")


def _file_fields(value: object) -> tuple[str, str, str, str, int]:
    raw = _object(value) if value is not None else {}
    identity, kind, name = _identity(raw)
    return identity, kind, name, _text(raw, "sha1"), _integer(raw, "size")


def _file(raw: object, file_id: str) -> models.BoxFile:
    identity, kind, name, digest, size = _file_fields(raw)
    if identity != file_id or kind != "file" or not name or size < 0:
        raise ValueError("Box file metadata is invalid")
    return models.BoxFile(identity, kind, name, size, digest)


def _folder(raw: object, folder_id: str) -> models.BoxFolder:
    identity, kind, name = _identity(_object(raw))
    if identity != folder_id or kind != "folder" or not name:
        raise ValueError("Box folder metadata is invalid")
    return models.BoxFolder(identity, kind, name)


def _entries(raw: dict[str, object]) -> list[object]:
    entries = raw.get("entries")
    if not isinstance(entries, list):
        raise ValueError("Box entries are missing")
    return cast(list[object], entries)


def _page(raw: object) -> models.BoxItemPage:
    page = _object(raw)
    entries = []
    for row in _entries(page):
        identity, kind, name = _identity(_object(row))
        if not _valid_id(identity, root=True) or kind not in {"file", "folder", "web_link"} or not name:
            raise ValueError("Box page has an invalid item")
        entries.append(models.BoxItem(identity, kind, name))
    limit, offset, total = (_integer(page, key) for key in ("limit", "offset", "total_count"))
    if min(limit, offset, total) < 0:
        raise ValueError("Box page metadata is invalid")
    return models.BoxItemPage(tuple(entries), limit, offset, total)


def _created_item(raw: object, item_type: str, parent: str, name: str) -> models.CreatedBoxItem:
    item = _object(raw)
    identity, kind, actual_name = _identity(item)
    actual_parent = _text(_nested(item, "parent"), "id")
    if not _valid_id(identity) or kind != item_type or name != actual_name or parent != actual_parent:
        raise ValueError("Box created item differs from request")
    return models.CreatedBoxItem(identity, kind, actual_name, actual_parent)


def _created_file(raw: object, parent: str, name: str, digest: str, size: int) -> models.CreatedBoxFile:
    entries = _entries(_object(raw))
    if len(entries) != 1:
        raise ValueError("Box did not return one created file")
    identity, kind, actual_name, actual_digest, actual_size = _file_fields(entries[0])
    if (
        not _valid_id(identity)
        or kind != "file"
        or name != actual_name
        or digest != actual_digest.upper()
        or size != actual_size
    ):
        raise ValueError("Box created file differs from request")
    return models.CreatedBoxFile(identity, actual_name, actual_digest.upper(), parent)
