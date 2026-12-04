# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Stored spreadsheet, tab, and row operations."""

import hashlib
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from datetime import UTC
from functools import partial
from typing import TypeVar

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

from ._generated.definitions import (
    APPEND_ROW_DEFINITION,
    CLEAR_VALUES_DEFINITION,
    CREATE_SHEET_DEFINITION,
    CREATE_SPREADSHEET_DEFINITION,
    DELETE_SHEET_DEFINITION,
    DELETE_SPREADSHEET_DEFINITION,
    GET_SPREADSHEET_DEFINITION,
    UPDATE_ROW_DEFINITION,
)
from .client import Client, Credentials, ProviderResponse, RequestError, escape_path, failure
from .json_values import strict_json_loads
from .models import (
    AppendRowInput,
    ClearedValues,
    ClearValuesInput,
    CreateSheetInput,
    CreateSpreadsheetInput,
    DeletedSheet,
    DeletedSpreadsheet,
    DeleteSheetInput,
    DeleteSpreadsheetInput,
    GetSpreadsheetInput,
    RowWriteResult,
    SpreadsheetInfo,
    SpreadsheetTab,
    UpdateRowInput,
)
from .operations import _DEFINITE_REFUSAL_STATUSES, _decode_values, _first_row, _sheet_range


class GetSpreadsheetOperation:
    """Read the title and tab identities of a spreadsheet."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest-generated operation definition."""
        return GET_SPREADSHEET_DEFINITION

    async def invoke(self, call: Call, input: GetSpreadsheetInput) -> QueryAttempt[SpreadsheetInfo]:
        """Read the title and tab identities of a spreadsheet."""
        return await _get_spreadsheet(self._client, call, input)


class CreateSpreadsheetOperation:
    """Create a spreadsheet with the supplied title."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_SPREADSHEET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateSpreadsheetInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateSpreadsheetInput) -> MutationAttempt[SpreadsheetInfo]:
        """Create a spreadsheet with the supplied title."""
        return await _create_spreadsheet(self._client, call, input)


class DeleteSpreadsheetOperation:
    """Delete an app-accessible spreadsheet."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_SPREADSHEET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteSpreadsheetInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteSpreadsheetInput) -> MutationAttempt[DeletedSpreadsheet]:
        """Delete an app-accessible spreadsheet."""
        return await _delete_spreadsheet(self._client, call, input)


class CreateSheetOperation:
    """Create a tab with a stable numeric identity."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CREATE_SHEET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateSheetInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: CreateSheetInput) -> MutationAttempt[SpreadsheetTab]:
        """Create a tab with a stable numeric identity."""
        return await _create_sheet(self._client, call, input)


class DeleteSheetOperation:
    """Delete a tab by its stable numeric identity."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return DELETE_SHEET_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteSheetInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: DeleteSheetInput) -> MutationAttempt[DeletedSheet]:
        """Delete a tab by its stable numeric identity."""
        return await _delete_sheet(self._client, call, input)


class ClearValuesOperation:
    """Clear the cell values in one spreadsheet range."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return CLEAR_VALUES_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ClearValuesInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ClearValuesInput) -> MutationAttempt[ClearedValues]:
        """Clear the cell values in one spreadsheet range."""
        return await _clear_values(self._client, call, input)


class AppendRowOperation:
    """Append a row of raw cell values."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return APPEND_ROW_DEFINITION

    def idempotency_key(self, call_id: CallID, input: AppendRowInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: AppendRowInput) -> MutationAttempt[RowWriteResult]:
        """Append a row of raw cell values."""
        return await _append_row(self._client, call, input)


class UpdateRowOperation:
    """Replace cell values at a known row position."""

    def __init__(self, client: Client) -> None:
        self._client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest-generated operation definition."""
        return UPDATE_ROW_DEFINITION

    def idempotency_key(self, call_id: CallID, input: UpdateRowInput) -> IdempotencyKey:
        """Correlate retries through the stable Dex call ID."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: UpdateRowInput) -> MutationAttempt[RowWriteResult]:
        """Replace cell values at a known row position."""
        return await _update_row(self._client, call, input)


Output = TypeVar("Output")
_Exchange = tuple[ProviderResponse, Credentials]
_MAX_SHEET_ID = (1 << 31) - 1
_MAX_GO_INTEGER = (1 << 63) - 1


async def _get_spreadsheet(
    client: Client, call: Call, input: GetSpreadsheetInput
) -> QueryAttempt[SpreadsheetInfo]:
    operation = "getSpreadsheet"
    empty = SpreadsheetInfo()
    identifier = input.spreadsheet_id
    if not _valid_spreadsheet_id(identifier):
        return _query_branch(operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet ID is invalid")
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return (
            QueryAttempt.branch_result("defect", empty, Receipt(), credential_failure)
            if terminal
            else QueryAttempt.retry(credential_failure)
        )
    assert credential is not None
    try:
        response, _ = await client.request(call, credential, "GET", identifier, "", {})
    except RequestError:
        return QueryAttempt.retry(failure(operation, FailureKind.TRANSPORT, "Google request failed"))
    if response.too_large:
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.RESPONSE_TOO_LARGE,
            "Google response exceeded the limit",
        )
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return QueryAttempt.retry(failure(operation, retry_kind, "Google is temporarily unavailable"))
    if response.status == 404:
        return _query_branch(operation, "notFound", empty, FailureKind.NOT_FOUND, "spreadsheet was not found")
    if response.status != 200:
        return _query_branch(
            operation,
            "providerRejected",
            empty,
            FailureKind.PROVIDER_REJECTION,
            f"Google rejected HTTP {response.status}",
        )
    info = _spreadsheet_info(response)
    if info is None or info.spreadsheet_id != identifier:
        return _query_branch(
            operation,
            "invalidResponse",
            empty,
            FailureKind.PROTOCOL,
            "Google returned invalid spreadsheet metadata",
        )
    return QueryAttempt.branch_result("found", info, Receipt())


async def _create_spreadsheet(
    client: Client, call: Call, input: CreateSpreadsheetInput
) -> MutationAttempt[SpreadsheetInfo]:
    operation = "createSpreadsheet"
    empty = SpreadsheetInfo()
    if not _valid_text(input.title, 255, "\r\n"):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet title is invalid"
        )
    try:
        fence = Fence(
            call, CREATE_SPREADSHEET_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return _mutation_branch(
            operation,
            "defect",
            empty,
            FailureKind.LOCAL_DEFECT,
            "spreadsheet create checkpoint could not be initialized",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.TRANSPORT, "spreadsheet create checkpoint is unavailable")
    marker_id = decision.marker.provider_id if decision.marker else ""
    if marker_id:
        credential, _, _ = await client.resolve(call, operation)
        if credential is not None:
            metadata = await _read_metadata(client, call, credential, marker_id)
            if metadata is not None and metadata.spreadsheet_id == marker_id:
                return _success(client, call, "created", metadata, marker_id)
        if decision.kind != DecisionKind.READ_BACK_REQUIRED:
            return _retry(operation, FailureKind.TRANSPORT, "created spreadsheet ID requires confirmation")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation, empty, "spreadsheet creation could not be confirmed before the send cap")
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        if terminal and not decision.prior_send_upper_bound:
            return MutationAttempt.branch_result("defect", empty, Receipt(), credential_failure)
        return MutationAttempt.retry(credential_failure)
    assert credential is not None
    dispatch = partial(
        client._request_url,
        call,
        credential,
        "POST",
        client.endpoint + "/spreadsheets",
        {},
        {"properties": {"title": input.title}},
        refresh=False,
        write=True,
    )
    return await _limited_dispatch(
        client,
        call,
        fence,
        dispatch,
        operation,
        decision.prior_send_upper_bound,
        empty,
        "created",
        _spreadsheet_info,
        lambda info: (info.spreadsheet_id, info.spreadsheet_id),
    )


async def _append_row(client: Client, call: Call, input: AppendRowInput) -> MutationAttempt[RowWriteResult]:
    operation = "appendRow"
    empty = RowWriteResult()
    if not _valid_row(input.spreadsheet_id, input.sheet_name, input.values):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet, tab, or values are invalid"
        )
    try:
        fence = Fence(
            call, APPEND_ROW_DEFINITION.step_defaults.execute_method_timeout, max_sends=call.max_sends
        )
    except ValueError:
        return _mutation_branch(
            operation, "defect", empty, FailureKind.LOCAL_DEFECT, "append checkpoint could not be initialized"
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(operation, FailureKind.TRANSPORT, "append checkpoint is unavailable")
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        if terminal and not decision.prior_send_upper_bound:
            return MutationAttempt.branch_result("defect", empty, Receipt(), credential_failure)
        return MutationAttempt.retry(credential_failure)
    assert credential is not None
    locator = decision.marker.provider_id if decision.marker else ""
    if locator and decision.kind in (
        DecisionKind.READ_BACK_REQUIRED,
        DecisionKind.READ_BACK_THEN_RESEND_ALLOWED,
    ):
        result = await _read_appended_row(client, call, credential, input, locator)
        if result is not None:
            return _success(client, call, "appended", result, f"{input.spreadsheet_id}#{locator}")
        if decision.kind != DecisionKind.READ_BACK_REQUIRED:
            return _retry(operation, FailureKind.TRANSPORT, "appended row locator requires confirmation")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(operation, empty, "append could not be confirmed before the send cap")

    target = _sheet_range(input.sheet_name)
    dispatch = partial(
        client.request,
        call,
        credential,
        "POST",
        input.spreadsheet_id,
        "/values/" + escape_path(target) + ":append",
        {"valueInputOption": "RAW", "insertDataOption": "INSERT_ROWS"},
        _row_payload(target, input.values),
    )
    return await _limited_dispatch(
        client,
        call,
        fence,
        dispatch,
        operation,
        decision.prior_send_upper_bound,
        empty,
        "appended",
        _decode_append_result,
        lambda row: (row.updated_range, f"{input.spreadsheet_id}#{row.updated_range}"),
    )


@dataclass(frozen=True, slots=True)
class _LimitedResponse:
    response: ProviderResponse
    error: RequestError | None = None


async def _limited_dispatch(
    client: Client,
    call: Call,
    fence: Fence,
    dispatch: Callable[[], Awaitable[_Exchange]],
    operation: str,
    prior_sends: int,
    empty: Output,
    happy_branch: str,
    decode: Callable[[ProviderResponse], Output | None],
    identifiers: Callable[[Output], tuple[str, str]],
) -> MutationAttempt[Output]:
    async def exchange(_deadline: object) -> _LimitedResponse:
        try:
            response, _ = await dispatch()
        except RequestError as error:
            return _LimitedResponse(ProviderResponse(status=error.status), error)
        return _LimitedResponse(response)

    final_send = prior_sends + 1 >= call.max_sends
    try:
        exchange_result = await fence.dispatch(exchange)
        response, request_error = exchange_result.response, exchange_result.error
        if response.status in (429, 503):
            await fence.record_can_resend()
            return _retry(
                operation,
                FailureKind.RATE_LIMIT if response.status == 429 else FailureKind.AVAILABILITY,
                "Google temporarily refused the write",
            )
        if (
            operation == "createSpreadsheet"
            and request_error is not None
            and request_error.not_sent
            and not response.status
        ):
            await fence.record_can_resend()
            return _retry(operation, FailureKind.TRANSPORT, "Google write request was not sent")
        if request_error is not None or response.too_large:
            return _unknown_write(operation, empty, final_send, "Google write outcome is unknown")
        if response.status != 200:
            if prior_sends or not _definite_refusal(response):
                return _unknown_write(operation, empty, final_send, "Google write outcome is unknown")
            await fence.record_can_resend()
            if operation == "appendRow" and response.status == 404:
                return _mutation_branch(
                    operation, "notFound", empty, FailureKind.NOT_FOUND, "spreadsheet or tab was not found"
                )
            return _mutation_branch(
                operation,
                "providerRejected",
                empty,
                FailureKind.PROVIDER_REJECTION,
                f"Google rejected HTTP {response.status}",
            )
        result = decode(response)
        if result is None:
            return _unknown_write(
                operation, empty, final_send, "Google accepted the write but returned invalid metadata"
            )
        marker_id, object_id = identifiers(result)
        try:
            await fence.record_provider_id(marker_id)
        except CheckpointError:
            # Google already confirmed the write.
            pass
        return _success(client, call, happy_branch, result, object_id)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError, TimeoutError):
        return _retry(operation, FailureKind.AVAILABILITY, "Google write checkpoint is unavailable")


async def _read_appended_row(
    client: Client,
    call: Call,
    credential: Credentials,
    input: AppendRowInput,
    locator: str,
) -> RowWriteResult | None:
    row_number = _row_number(locator)
    if not row_number:
        return None
    try:
        response, _ = await client.request(
            call, credential, "GET", input.spreadsheet_id, "/values/" + escape_path(locator), {}
        )
    except RequestError:
        return None
    if response.status != 200:
        return None
    values, decode_failure = _decode_values(response, client.config.max_rows)
    if (
        decode_failure is not None
        or values is None
        or len(values.values) != 1
        or values.values[0] != tuple(input.values)
    ):
        return None
    return RowWriteResult(row_number, locator)


async def _delete_spreadsheet(
    client: Client, call: Call, input: DeleteSpreadsheetInput
) -> MutationAttempt[DeletedSpreadsheet]:
    operation = "deleteSpreadsheet"
    empty = DeletedSpreadsheet()
    identifier = input.spreadsheet_id
    if not _valid_spreadsheet_id(identifier):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet ID is invalid"
        )
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return _mutation_credentials(empty, credential_failure, terminal)
    assert credential is not None
    target = f"{client.drive_base_url}/drive/v3/files/{escape_path(identifier)}"
    try:
        response, _ = await client._request_url(call, credential, "DELETE", target, {})
    except RequestError:
        return _retry(operation, FailureKind.TRANSPORT, "Drive deletion request failed")
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return _retry(operation, retry_kind, "Drive deletion outcome is unknown")
    if response.status in (200, 204) or (response.status == 404 and _definite_refusal(response)):
        return _success(client, call, "deleted", DeletedSpreadsheet(identifier), identifier)
    return _safe_refusal(operation, empty, response, not_found=False)


async def _create_sheet(
    client: Client, call: Call, input: CreateSheetInput
) -> MutationAttempt[SpreadsheetTab]:
    operation = "createSheet"
    empty = SpreadsheetTab()
    identifier = input.spreadsheet_id
    if not _valid_spreadsheet_id(identifier) or not _valid_sheet_title(input.title):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet ID or tab title is invalid"
        )
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return _mutation_credentials(empty, credential_failure, terminal)
    assert credential is not None
    sheet_id = int.from_bytes(hashlib.sha256(str(call.id).encode()).digest()[:4], "big") & _MAX_SHEET_ID
    target_id = f"{identifier}#{sheet_id}"
    payload = {"requests": [{"addSheet": {"properties": {"sheetId": sheet_id, "title": input.title}}}]}
    response, updated_credential = await _safe_request(
        client, call, credential, "POST", identifier, ":batchUpdate", {}, payload
    )
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return _retry(operation, retry_kind, "tab creation outcome is unknown")
    if response.status in (400, 409):
        metadata, _ = await _safe_request(client, call, updated_credential, "GET", identifier, "", {})
        retry_kind = _retry_status(metadata)
        if retry_kind is not None:
            return _retry(operation, retry_kind, "Google tab read-back is unavailable")
        if metadata.status == 200:
            info = _spreadsheet_info(metadata)
            if info is None:
                return _retry(operation, FailureKind.PROTOCOL, "Google returned invalid tab metadata")
            for tab in info.sheets:
                if tab.sheet_id == sheet_id and tab.title == input.title:
                    return _success(client, call, "created", tab, target_id)
    if response.status != 200:
        return _safe_refusal(operation, empty, response)
    document = _object(response)
    replies = document.get("replies")
    if isinstance(replies, list) and len(replies) == 1:
        decoded_tab = _decode_tab(_field(_field(replies[0], "addSheet"), "properties"))
        if decoded_tab is not None and decoded_tab.sheet_id == sheet_id and decoded_tab.title == input.title:
            return _success(client, call, "created", decoded_tab, target_id)
    return _retry(operation, FailureKind.PROTOCOL, "Google returned invalid created tab metadata")


async def _delete_sheet(client: Client, call: Call, input: DeleteSheetInput) -> MutationAttempt[DeletedSheet]:
    operation = "deleteSheet"
    empty = DeletedSheet()
    identifier, sheet_id = input.spreadsheet_id, input.sheet_id
    if (
        not _valid_spreadsheet_id(identifier)
        or type(sheet_id) is not int
        or not 0 <= sheet_id <= _MAX_SHEET_ID
    ):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet or tab ID is invalid"
        )
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return _mutation_credentials(empty, credential_failure, terminal)
    assert credential is not None
    target_id = f"{identifier}#{sheet_id}"
    payload = {"requests": [{"deleteSheet": {"sheetId": sheet_id}}]}
    response, updated_credential = await _safe_request(
        client, call, credential, "POST", identifier, ":batchUpdate", {}, payload
    )
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return _retry(operation, retry_kind, "tab deletion outcome is unknown")
    if response.status == 400:
        metadata, _ = await _safe_request(client, call, updated_credential, "GET", identifier, "", {})
        retry_kind = _retry_status(metadata)
        if retry_kind is not None:
            return _retry(operation, retry_kind, "Google tab read-back is unavailable")
        if metadata.status == 200:
            info = _spreadsheet_info(metadata)
            if info is None:
                return _retry(operation, FailureKind.PROTOCOL, "Google returned invalid tab metadata")
            if any(tab.sheet_id == sheet_id for tab in info.sheets):
                return _mutation_branch(
                    operation,
                    "providerRejected",
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    "Google rejected tab deletion",
                )
            return _success(client, call, "deleted", DeletedSheet(identifier, sheet_id), target_id)
    if response.status != 200:
        return _safe_refusal(operation, empty, response)
    return _success(client, call, "deleted", DeletedSheet(identifier, sheet_id), target_id)


async def _clear_values(
    client: Client, call: Call, input: ClearValuesInput
) -> MutationAttempt[ClearedValues]:
    operation = "clearValues"
    empty = ClearedValues()
    identifier = input.spreadsheet_id
    if not _valid_spreadsheet_id(identifier) or not _valid_text(input.range, 512, "\r\n"):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet ID or range is invalid"
        )
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return _mutation_credentials(empty, credential_failure, terminal)
    assert credential is not None
    response, _ = await _safe_request(
        client,
        call,
        credential,
        "POST",
        identifier,
        "/values/" + escape_path(input.range) + ":clear",
        {},
        {},
    )
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return _retry(operation, retry_kind, "range clear outcome is unknown")
    if response.status != 200:
        return _safe_refusal(operation, empty, response)
    document = _object(response)
    cleared = document.get("clearedRange")
    if document.get("spreadsheetId") != identifier or not isinstance(cleared, str) or not cleared:
        return _retry(operation, FailureKind.PROTOCOL, "Google returned invalid clear metadata")
    return _success(client, call, "cleared", ClearedValues(identifier, cleared), identifier)


async def _update_row(client: Client, call: Call, input: UpdateRowInput) -> MutationAttempt[RowWriteResult]:
    operation = "updateRow"
    empty = RowWriteResult()
    if (
        not _valid_row(input.spreadsheet_id, input.sheet_name, input.values)
        or type(input.row_number) is not int
        or input.row_number < 1
    ):
        return _mutation_branch(
            operation, "defect", empty, FailureKind.VALIDATION, "spreadsheet, tab, row, or values are invalid"
        )
    credential, credential_failure, terminal = await client.resolve(call, operation)
    if credential_failure is not None:
        return _mutation_credentials(empty, credential_failure, terminal)
    assert credential is not None
    target = f"{_sheet_range(input.sheet_name)}!A{input.row_number}"
    response, _ = await _safe_request(
        client,
        call,
        credential,
        "PUT",
        input.spreadsheet_id,
        "/values/" + escape_path(target),
        {"valueInputOption": "RAW"},
        _row_payload(target, input.values),
    )
    retry_kind = _retry_status(response)
    if retry_kind is not None:
        return _retry(operation, retry_kind, "row update outcome is unknown")
    if response.status != 200:
        return _safe_refusal(operation, empty, response)
    updated = _object(response).get("updatedRange")
    if not isinstance(updated, str) or not updated.strip():
        return _retry(operation, FailureKind.PROTOCOL, "row update response is invalid")
    return _success(
        client,
        call,
        "updated",
        RowWriteResult(input.row_number, updated),
        f"{input.spreadsheet_id}#{updated}",
    )


async def _safe_request(
    client: Client,
    call: Call,
    credential: Credentials,
    method: str,
    spreadsheet_id: str,
    suffix: str,
    query: dict[str, str],
    payload: Mapping[str, object] | None = None,
) -> _Exchange:
    try:
        return await client.request(call, credential, method, spreadsheet_id, suffix, query, payload)
    except RequestError:
        return ProviderResponse(), credential


async def _read_metadata(
    client: Client, call: Call, credential: Credentials, identifier: str
) -> SpreadsheetInfo | None:
    if not _valid_spreadsheet_id(identifier):
        return None
    response, _ = await _safe_request(client, call, credential, "GET", identifier, "", {})
    return _spreadsheet_info(response) if response.status == 200 and not response.too_large else None


def _retry_status(response: ProviderResponse) -> FailureKind | None:
    if response.too_large or not response.status:
        return FailureKind.TRANSPORT
    if response.status == 429:
        return FailureKind.RATE_LIMIT
    if response.status == 408 or response.status >= 500:
        return FailureKind.AVAILABILITY
    return None


def _safe_refusal(
    operation: str, empty: Output, response: ProviderResponse, *, not_found: bool = True
) -> MutationAttempt[Output]:
    if not _definite_refusal(response):
        return _retry(operation, FailureKind.AVAILABILITY, "Google write outcome is unknown")
    if not_found and response.status == 404:
        return _mutation_branch(
            operation, "notFound", empty, FailureKind.NOT_FOUND, "spreadsheet, tab, or range was not found"
        )
    return _mutation_branch(
        operation,
        "providerRejected",
        empty,
        FailureKind.PROVIDER_REJECTION,
        f"Google rejected HTTP {response.status}",
    )


def _definite_refusal(response: ProviderResponse) -> bool:
    if response.status not in _DEFINITE_REFUSAL_STATUSES:
        return False
    value = _object(response)
    code = _field(value.get("error"), "code")
    return len(value) == 1 and type(code) is int and code == response.status


def _query_branch(
    operation: str, branch: str, output: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(branch, output, Receipt(), failure(operation, kind, message))


def _mutation_branch(
    operation: str, branch: str, output: Output, kind: FailureKind, message: str
) -> MutationAttempt[Output]:
    return MutationAttempt.branch_result(branch, output, Receipt(), failure(operation, kind, message))


def _mutation_credentials(
    empty: Output, credential_failure: Failure, terminal: bool
) -> MutationAttempt[Output]:
    if terminal:
        return MutationAttempt.branch_result("defect", empty, Receipt(), credential_failure)
    return MutationAttempt.retry(credential_failure)


def _retry(operation: str, kind: FailureKind, message: str) -> MutationAttempt[Output]:
    return MutationAttempt.retry(failure(operation, kind, message))


def _uncertain(operation: str, empty: Output, message: str) -> MutationAttempt[Output]:
    return MutationAttempt.uncertain(empty, failure(operation, FailureKind.AVAILABILITY, message), Receipt())


def _unknown_write(operation: str, empty: Output, final_send: bool, message: str) -> MutationAttempt[Output]:
    return (
        _uncertain(operation, empty, message)
        if final_send
        else _retry(operation, FailureKind.AVAILABILITY, message)
    )


def _success(
    client: Client, call: Call, branch: str, output: Output, identifier: str
) -> MutationAttempt[Output]:
    receipt = Receipt(
        call_id=call.id,
        provider="google-sheets",
        observed_at=client.now().astimezone(UTC),
        provider_object_id=identifier,
    )
    return MutationAttempt.branch_result(branch, output, receipt)


def _object(response: ProviderResponse) -> dict[str, object]:
    try:
        value = strict_json_loads(response.body)
    except (ValueError, TypeError):
        return {}
    return value if isinstance(value, dict) else {}


def _field(value: object, name: str) -> object:
    return value.get(name) if isinstance(value, dict) else None


def _valid_text(value: object, limit: int, forbidden: str) -> bool:
    try:
        return (
            isinstance(value, str)
            and bool(value.strip())
            and len(value.encode()) <= limit
            and not any(c in value for c in forbidden)
        )
    except UnicodeEncodeError:
        return False


def _valid_spreadsheet_id(identifier: object) -> bool:
    return (
        _valid_text(identifier, 256, "/\\?&#\r\n ")
        and isinstance(identifier, str)
        and len(identifier.encode()) >= 3
    )


def _valid_sheet_title(title: str) -> bool:
    return _valid_text(title, 100, "[]:*?/\\\r\n") and not title.startswith("'") and not title.endswith("'")


def _valid_row(spreadsheet_id: str, sheet_name: str, values: tuple[str, ...]) -> bool:
    return (
        _valid_spreadsheet_id(spreadsheet_id)
        and _valid_sheet_title(sheet_name)
        and 0 < len(values) <= 1000
        and all(isinstance(cell, str) for cell in values)
    )


def _row_payload(target: str, values: tuple[str, ...]) -> dict[str, object]:
    return {"range": target, "majorDimension": "ROWS", "values": [values]}


def _decode_tab(value: object) -> SpreadsheetTab | None:
    if not isinstance(value, dict):
        return None
    sheet_id, title = value.get("sheetId"), value.get("title")
    if sheet_id is None:
        sheet_id = 0
    if (
        type(sheet_id) is not int
        or not 0 <= sheet_id <= _MAX_GO_INTEGER
        or not isinstance(title, str)
        or not title
    ):
        return None
    return SpreadsheetTab(sheet_id, title)


def _spreadsheet_info(response: ProviderResponse) -> SpreadsheetInfo | None:
    document = _object(response)
    identifier, title = document.get("spreadsheetId"), _field(document.get("properties"), "title")
    sheets = document.get("sheets")
    if (
        not isinstance(identifier, str)
        or not _valid_spreadsheet_id(identifier)
        or not isinstance(title, str)
        or not title
    ):
        return None
    if sheets is None:
        sheets = []
    if not isinstance(sheets, list):
        return None
    tabs: list[SpreadsheetTab] = []
    for sheet in sheets:
        tab = _decode_tab(_field(sheet, "properties"))
        if tab is None:
            return None
        tabs.append(tab)
    return SpreadsheetInfo(identifier, title, tuple(tabs))


def _decode_append_result(response: ProviderResponse) -> RowWriteResult | None:
    locator = _field(_object(response).get("updates"), "updatedRange")
    if not isinstance(locator, str) or not (row := _row_number(locator)):
        return None
    return RowWriteResult(row, locator)


def _row_number(locator: str) -> int:
    try:
        row = _first_row(locator)
    except ValueError:
        return 0
    return row if row <= _MAX_GO_INTEGER else 0
