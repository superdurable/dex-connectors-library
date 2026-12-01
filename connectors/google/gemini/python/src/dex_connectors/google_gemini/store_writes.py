# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Gemini File Search store creation and deletion."""

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from functools import partial
from typing import TYPE_CHECKING

from dex_connectors.sdk import (
    Call,
    CallID,
    Failure,
    FailureKind,
    IdempotencyKey,
    MutationAttempt,
    MutationDefinition,
    Receipt,
)
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    read_bounded_body,
    send_traced,
)
from dex_connectors.sdk.singledispatch import (
    CheckpointError,
    DecisionKind,
    Fence,
    InsufficientAttemptTimeError,
)

from ._generated.definitions import CREATE_FILE_SEARCH_STORE_DEFINITION, DELETE_FILE_SEARCH_STORE_DEFINITION
from .file_search import _STORE_NAME, _failure, _store
from .models import (
    CreateFileSearchStoreInput,
    DeleteFileSearchStoreInput,
    DeleteFileSearchStoreOutput,
    FileSearchStore,
)

if TYPE_CHECKING:
    from .client import Client


@dataclass(frozen=True)
class _StoreResponse:
    status: int = 0
    body: bytes = b""
    failure: Failure | None = None
    not_sent: bool = False

    def confirms_refusal(self) -> bool:
        if self.status not in (400, 401, 403, 404, 411, 413, 414, 415, 422):
            return False
        try:
            document = json.loads(self.body)
            if not isinstance(document, dict) or set(document) != {"error"}:
                return False
            error = document["error"]
            return (
                isinstance(error, dict)
                and type(error.get("code")) is int
                and error["code"] == self.status
                and isinstance(error.get("status"), str)
                and bool(error["status"])
            )
        except ValueError:
            return False


async def _exchange(
    client: "Client",
    call: Call,
    method: str,
    path: str,
    body: bytes | None = None,
    deadline: datetime | None = None,
) -> _StoreResponse:
    request = await client.build_provider_request(call, method, client.endpoint + path, body)
    if isinstance(request, Failure):
        return _StoreResponse(failure=_failure(request.kind, request.message), not_sent=True)
    try:
        response, _ = await send_traced(client.http_client, request)
        try:
            status = response.status_code
            if status in (429, 503):
                return _StoreResponse(status)
            limit = client.max_response_bytes if 200 <= status < 300 else 65536
            try:
                return _StoreResponse(status, await read_bounded_body(response, limit))
            except BodyTooLargeError:
                if 200 <= status < 300:
                    return _StoreResponse(
                        status,
                        failure=_failure(FailureKind.RESPONSE_TOO_LARGE, "Store response exceeded limit"),
                    )
                return _StoreResponse(status)
            except ProviderTransportError:
                return _StoreResponse(
                    status, failure=_failure(FailureKind.TRANSPORT, "Store response interrupted")
                )
        finally:
            await response.aclose()
    except ProviderTransportError as error:
        return _StoreResponse(
            failure=_failure(FailureKind.TRANSPORT, "Store request failed"), not_sent=error.provably_not_sent
        )


def _receipt(call: Call, name: str) -> Receipt:
    return Receipt(call_id=call.id, provider="google", provider_object_id=name, observed_at=datetime.now(UTC))


class DeleteFileSearchStoreOperation:
    """Delete a named store. A provider-confirmed absence completes the operation."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest's safe delete definition."""
        return DELETE_FILE_SEARCH_STORE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: DeleteFileSearchStoreInput) -> IdempotencyKey:
        """Identify this logical delete across retries."""
        return IdempotencyKey(call_id)

    async def invoke(
        self, call: Call, input: DeleteFileSearchStoreInput
    ) -> MutationAttempt[DeleteFileSearchStoreOutput]:
        """Delete the store, including documents only when force is explicitly enabled."""
        empty = DeleteFileSearchStoreOutput()
        if (
            not isinstance(input.name, str)
            or not _STORE_NAME.fullmatch(input.name)
            or type(input.force) is not bool
        ):
            return MutationAttempt.branch_result(
                "defect", empty, Receipt(), _failure(FailureKind.VALIDATION, "Invalid store deletion input")
            )
        result = await _exchange(
            self.client, call, "DELETE", "/" + input.name + ("?force=true" if input.force else "")
        )
        if result.failure:
            if result.failure.kind == FailureKind.AUTHENTICATION:
                return MutationAttempt.branch_result("defect", empty, Receipt(), result.failure)
            return MutationAttempt.retry(result.failure)
        if result.status not in (200, 204):
            if not result.confirms_refusal():
                return MutationAttempt.retry(
                    _failure(FailureKind.AVAILABILITY, "Gemini delete outcome is unconfirmed")
                )
            if result.status != 404:
                return MutationAttempt.branch_result(
                    "providerRejected",
                    empty,
                    Receipt(),
                    _failure(FailureKind.PROVIDER_REJECTION, "Gemini refused the delete"),
                )
        elif result.body:
            try:
                document = json.loads(result.body)
                if result.status == 204 or not isinstance(document, dict) or "error" in document:
                    raise ValueError
            except ValueError:
                return MutationAttempt.retry(_failure(FailureKind.PROTOCOL, "Invalid Gemini delete response"))
        return MutationAttempt.branch_result(
            "deleted", DeleteFileSearchStoreOutput(input.name), _receipt(call, input.name)
        )


def _unknown(failure: Failure, exhausted: bool) -> MutationAttempt[FileSearchStore]:
    if exhausted:
        return MutationAttempt.uncertain(FileSearchStore(), failure, Receipt())
    return MutationAttempt.retry(failure)


class CreateFileSearchStoreOperation:
    """Create a store under a bounded dispatch fence and recover by provider ID when known."""

    def __init__(self, client: "Client") -> None:
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest's bounded send policy."""
        return CREATE_FILE_SEARCH_STORE_DEFINITION

    def idempotency_key(self, call_id: CallID, input: CreateFileSearchStoreInput) -> IdempotencyKey:
        """Identify the logical creation across retries."""
        return IdempotencyKey(call_id)

    async def invoke(self, call: Call, input: CreateFileSearchStoreInput) -> MutationAttempt[FileSearchStore]:
        """Dispatch once per attempt and reconcile a previously checkpointed resource before resending."""
        name = input.display_name
        model = input.embedding_model
        if (
            not isinstance(name, str)
            or not 0 < len(name.encode()) <= 512
            or "\r" in name
            or "\n" in name
            or not isinstance(model, str)
            or (model and not model.startswith("models/"))
        ):
            return MutationAttempt.branch_result(
                "defect",
                FileSearchStore(),
                Receipt(),
                _failure(FailureKind.VALIDATION, "Invalid store creation input"),
            )
        try:
            fence = Fence(
                call, self.definition().step_defaults.execute_method_timeout, max_sends=call.max_sends
            )
        except ValueError:
            return MutationAttempt.branch_result(
                "defect",
                FileSearchStore(),
                Receipt(),
                _failure(FailureKind.LOCAL_DEFECT, "Invalid creation checkpoint"),
            )
        decision = await fence.decide()
        if decision.kind == DecisionKind.FAIL_CLOSED:
            return MutationAttempt.retry(
                _failure(FailureKind.TRANSPORT, "Store dispatch checkpoint is unavailable")
            )
        prior = decision.prior_send_upper_bound
        exhausted = decision.kind == DecisionKind.READ_BACK_REQUIRED
        store_id = decision.marker.provider_id if decision.marker else ""
        if decision.kind != DecisionKind.SEND_ALLOWED and store_id and _STORE_NAME.fullmatch(store_id):
            result = await _exchange(self.client, call, "GET", "/" + store_id)
            if result.failure:
                return _unknown(
                    _failure(FailureKind.AVAILABILITY, "Store read-back failed")
                    if exhausted
                    else result.failure,
                    exhausted,
                )
            if result.status != 200:
                return _unknown(
                    _failure(
                        FailureKind.NOT_FOUND if result.status == 404 else FailureKind.AVAILABILITY,
                        "Store creation is unconfirmed",
                    ),
                    exhausted,
                )
            try:
                store = _store(json.loads(result.body))
                if store.name != store_id:
                    raise ValueError
            except ValueError:
                return _unknown(_failure(FailureKind.PROTOCOL, "Invalid store read-back"), exhausted)
            return MutationAttempt.branch_result("created", store, _receipt(call, store.name))
        if exhausted:
            return _unknown(
                _failure(FailureKind.AVAILABILITY, "Gemini store creation could not be confirmed"), True
            )

        payload = {"displayName": name}
        if model:
            payload["embeddingModel"] = model
        exhausted = prior + 1 >= call.max_sends
        try:
            result = await fence.dispatch(
                partial(
                    _exchange, self.client, call, "POST", "/fileSearchStores", json.dumps(payload).encode()
                )
            )
        except (CheckpointError, InsufficientAttemptTimeError):
            return MutationAttempt.retry(
                _failure(FailureKind.AVAILABILITY, "Store dispatch checkpoint unavailable")
            )
        except TimeoutError:
            return _unknown(_failure(FailureKind.TRANSPORT, "Store creation timed out"), exhausted)
        refused = prior == 0 and result.confirms_refusal()
        if result.not_sent or refused or result.status in (429, 503):
            try:
                await fence.record_can_resend()
            except Exception:
                return MutationAttempt.retry(
                    _failure(FailureKind.AVAILABILITY, "Store resend checkpoint unavailable")
                )
            if result.status in (429, 503):
                return MutationAttempt.retry(
                    _failure(
                        FailureKind.RATE_LIMIT if result.status == 429 else FailureKind.AVAILABILITY,
                        "Gemini temporarily refused creation",
                    )
                )
            if refused:
                return MutationAttempt.branch_result(
                    "providerRejected",
                    FileSearchStore(),
                    Receipt(),
                    _failure(FailureKind.PROVIDER_REJECTION, "Gemini refused creation"),
                )
            if (
                result.failure
                and not prior
                and result.failure.kind in (FailureKind.AUTHENTICATION, FailureKind.LOCAL_DEFECT)
            ):
                return MutationAttempt.branch_result("defect", FileSearchStore(), Receipt(), result.failure)
        if result.failure:
            return _unknown(result.failure, exhausted and not result.not_sent)
        if not 200 <= result.status < 300:
            return _unknown(_failure(FailureKind.AVAILABILITY, "Gemini create outcome is unknown"), exhausted)
        try:
            store = _store(json.loads(result.body))
        except ValueError:
            return _unknown(_failure(FailureKind.PROTOCOL, "Invalid Gemini creation response"), exhausted)
        try:
            await fence.record_provider_id(store.name)
        except Exception:
            pass  # The successful provider response confirms this creation.
        return MutationAttempt.branch_result("created", store, _receipt(call, store.name))
