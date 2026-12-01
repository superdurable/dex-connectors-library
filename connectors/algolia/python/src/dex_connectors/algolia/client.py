# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Algolia index search and record replacement with Go-compatible classification."""

import json
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import Any, TypeGuard, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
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
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.projectconfig.broker import ConnectionNotSelectedError, CredentialBrokerRejectedError
from dex_connectors.sdk.projectconfig.storage import ObjectNotFoundError
from dex_connectors.sdk.providerhttp import (
    MAX_ERROR_BODY_BYTES,
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    DELETE_OBJECT_DEFINITION,
    DELETE_OBJECT_OPERATION_ID,
    DELETED,
    FOUND,
    GET_OBJECT_DEFINITION,
    GET_OBJECT_OPERATION_ID,
    LIST_INDICES_DEFINITION,
    LIST_INDICES_OPERATION_ID,
    LISTED,
    MISSING,
    PARTIAL_UPDATE_OBJECT_DEFINITION,
    PARTIAL_UPDATE_OBJECT_OPERATION_ID,
    UPDATED,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from ._generated.definitions import (
    SAVE_OBJECT_DEFINITION as SAVE_OBJECT_DEFINITION,
)
from ._generated.definitions import (
    SAVE_OBJECT_OPERATION_ID as SAVE_OBJECT_OPERATION_ID,
)
from ._generated.definitions import (
    SAVED as SAVED,
)
from ._generated.definitions import (
    SEARCH_DEFINITION as SEARCH_DEFINITION,
)
from ._generated.definitions import (
    SEARCH_OPERATION_ID as SEARCH_OPERATION_ID,
)
from ._generated.definitions import (
    SEARCHED as SEARCHED,
)
from .models import (
    IndexPage,
    IndexSummary,
    ListIndicesInput,
    ObjectInput,
    ObjectRecord,
    PartialUpdateObjectInput,
    SavedObject,
    SaveObjectInput,
    SearchHit,
    SearchInput,
    SearchPage,
)

PUBLIC_HOST_TEMPLATE = "https://algolia.net/1"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152
_MAX_RECORD_PAYLOAD_BYTES = 1 << 20
_MAX_HITS_PER_PAGE = 1000
_APPLICATION_ID = re.compile(r"[A-Z0-9]+")
_PATH_SEGMENT_SAFE = "$&+:=@"


@dataclass(frozen=True, slots=True)
class _ProviderReply:
    """A successful HTTP 200 body, or the non-200 status that selects providerRejected."""

    status: int
    body: bytes


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Algolia configuration is required")
        if credentials is None:
            raise ValueError("Algolia credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("Algolia timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or PUBLIC_HOST_TEMPLATE)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def search(self) -> "SearchOperation":
        """Bind the index search Query to this client."""
        return SearchOperation(self)

    def save_object(self) -> "SaveObjectOperation":
        """Bind the record replacement Mutation to this client."""
        return SaveObjectOperation(self)

    def get_object(self) -> "GetObjectOperation":
        """Bind the get object operation to this client."""
        return GetObjectOperation(self)

    def list_indices(self) -> "ListIndicesOperation":
        """Bind the list indices operation to this client."""
        return ListIndicesOperation(self)

    def partial_update_object(self) -> "PartialUpdateObjectOperation":
        """Bind the partial update object operation to this client."""
        return PartialUpdateObjectOperation(self)

    def delete_object(self) -> "DeleteObjectOperation":
        """Bind the delete object operation to this client."""
        return DeleteObjectOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def send(
        self, call: Call, operation: str, method: str, path: str, body: bytes | None = None
    ) -> _ProviderReply | Failure | tuple[Failure, float]:
        """Send one request; a tuple means retry, an AUTHENTICATION or LOCAL_DEFECT
        Failure means defect, and any other Failure means invalidResponse."""
        try:
            credentials = await self.credentials.resolve(call)
        except Exception as error:
            if not _is_terminal_credential_error(error):
                return (
                    _failure(
                        operation,
                        FailureKind.AVAILABILITY,
                        "Algolia credentials are temporarily unavailable; nothing was sent",
                    ),
                    0.0,
                )
            credentials = None
        application_id = "" if credentials is None else credentials.application_id
        api_key = "" if credentials is None else credentials.api_key.reveal()
        if (
            not isinstance(application_id, str)
            or _APPLICATION_ID.fullmatch(application_id) is None
            or not api_key
            or not is_header_safe_credential(api_key)
        ):
            return _failure(
                operation, FailureKind.AUTHENTICATION, "Algolia credentials are unavailable or invalid"
            )
        base_url = self.base_url
        if base_url == PUBLIC_HOST_TEMPLATE:
            base_url = f"https://{application_id}.algolia.net/1"
        try:
            request = self.http_client.build_request(
                method,
                base_url + path,
                content=body,
                headers={
                    "x-algolia-api-key": api_key,
                    "x-algolia-application-id": application_id,
                    "Accept": "application/json",
                    "Content-Type": "application/json",
                },
            )
        except (httpx.HTTPError, ValueError, TypeError):
            return _failure(operation, FailureKind.LOCAL_DEFECT, "Algolia request could not be built")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _failure(operation, FailureKind.TRANSPORT, "Algolia response is unavailable"), 0.0
        try:
            status = response.status_code
            if status in (408, 409, 429) or status >= 500:
                return (
                    _failure(operation, FailureKind.AVAILABILITY, "Algolia is temporarily unavailable"),
                    parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC)),
                )
            limit = self.max_response_bytes if status == 200 else MAX_ERROR_BODY_BYTES
            try:
                return _ProviderReply(status, await read_bounded_body(response, limit))
            except (BodyTooLargeError, ProviderTransportError) as error:
                if status != 200:
                    return (
                        _failure(operation, FailureKind.TRANSPORT, "Algolia error response is inconclusive"),
                        0.0,
                    )
                if isinstance(error, BodyTooLargeError):
                    return _failure(
                        operation, FailureKind.RESPONSE_TOO_LARGE, "Algolia response exceeded the limit"
                    )
                return _failure(operation, FailureKind.AVAILABILITY, "Algolia response was interrupted"), 0.0
        finally:
            await response.aclose()


class SearchOperation:
    """Search one Algolia index by query phrase."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return SEARCH_DEFINITION

    async def invoke(self, call: Call, input: SearchInput) -> QueryAttempt[SearchPage]:
        """Validate, search once, then select a branch or safe retry."""
        operation = SEARCH_OPERATION_ID
        if (
            not isinstance(input, SearchInput)
            or not _is_valid_path_part(input.index_name)
            or not isinstance(input.query, str)
            or type(input.hits_per_page) is not int
            or not 0 <= input.hits_per_page <= _MAX_HITS_PER_PAGE
        ):
            return _query_branch(DEFECT, FailureKind.VALIDATION, "indexName or hitsPerPage is invalid")
        parameters = {"query": input.query}
        if input.hits_per_page > 0:
            parameters["hitsPerPage"] = str(input.hits_per_page)
        payload = json.dumps({"params": urlencode(sorted(parameters.items()))}).encode()
        path = "/indexes/" + quote(input.index_name, safe=_PATH_SEGMENT_SAFE) + "/query"
        reply = await self.client.send(call, operation, "POST", path, payload)
        if isinstance(reply, tuple):
            return QueryAttempt.retry(reply[0], reply[1])
        if isinstance(reply, Failure):
            branch = DEFECT if _is_local_failure(reply) else INVALID_RESPONSE
            return QueryAttempt.branch_result(branch, SearchPage(), Receipt(), reply)
        if reply.status != 200:
            return _query_branch(
                PROVIDER_REJECTED,
                _rejection_kind(reply.status),
                f"Algolia rejected search with HTTP {reply.status}",
            )
        try:
            page = _decode_search_page(json.loads(reply.body))
        except (ValueError, TypeError, UnicodeDecodeError):
            return _query_branch(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "Algolia returned an invalid search page"
            )
        if any(not hit.object_id for hit in page.hits):
            return _query_branch(
                INVALID_RESPONSE, FailureKind.PROTOCOL, "Algolia returned a hit without objectID"
            )
        return QueryAttempt.branch_result(SEARCHED, page, Receipt())


class SaveObjectOperation:
    """Replace one record by stable objectID; Algolia queues indexing asynchronously."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return SAVE_OBJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: SaveObjectInput) -> IdempotencyKey:
        """Use Dex's call ID; a stable object ID and absolute replacement make retries safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: SaveObjectInput) -> MutationAttempt[SavedObject]:
        """Validate, replace the record once, then select a branch or safe retry."""
        operation = SAVE_OBJECT_OPERATION_ID
        if (
            not isinstance(input, SaveObjectInput)
            or not _is_valid_path_part(input.index_name)
            or not _is_valid_path_part(input.object_id)
            or not isinstance(input.attributes, dict)
        ):
            return _mutation_branch(
                DEFECT, FailureKind.VALIDATION, "indexName, objectID, and attributes are required"
            )
        if "objectID" in input.attributes:
            return _mutation_branch(DEFECT, FailureKind.VALIDATION, "objectID belongs in its dedicated field")
        if any(not isinstance(key, str) or not key.strip() for key in input.attributes):
            return _mutation_branch(DEFECT, FailureKind.VALIDATION, "attribute names must be nonblank")
        payload = _encode_attributes({**input.attributes, "objectID": input.object_id})
        if payload is None:
            return _mutation_branch(DEFECT, FailureKind.VALIDATION, "record payload is invalid or too large")
        path = _object_path(input.index_name, input.object_id)
        reply = await self.client.send(call, operation, "PUT", path, payload)
        return _task_attempt(call, reply, operation, input.object_id, SAVED, "record replacement")


class GetObjectOperation:
    """Retrieve the selected record's identity and display name."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition."""
        return GET_OBJECT_DEFINITION

    async def invoke(self, call: Call, input: ObjectInput) -> QueryAttempt[ObjectRecord]:
        """Retrieve once, selecting missing when Algolia returns HTTP 404."""
        operation = GET_OBJECT_OPERATION_ID
        empty = ObjectRecord()
        if not _is_valid_path_part(input.index_name) or not _is_valid_path_part(input.object_id):
            failure = _failure(operation, FailureKind.VALIDATION, "indexName and objectID are required")
            return QueryAttempt.branch_result(DEFECT, empty, Receipt(), failure)
        reply = await self.client.send(
            call, operation, "GET", _object_path(input.index_name, input.object_id)
        )
        if isinstance(reply, _ProviderReply) and reply.status == 404:
            return QueryAttempt.branch_result(MISSING, empty, Receipt())
        if not isinstance(reply, _ProviderReply) or reply.status != 200:
            return _query_failure(reply, operation, "record retrieval", empty)
        record = _object_body(reply.body)
        object_id = record.get("objectID")
        name = record.get("name")
        if object_id != input.object_id or (name is not None and not isinstance(name, str)):
            failure = _failure(operation, FailureKind.PROTOCOL, "Algolia returned an invalid record")
            return QueryAttempt.branch_result(INVALID_RESPONSE, empty, Receipt(), failure)
        return QueryAttempt.branch_result(FOUND, ObjectRecord(input.object_id, name or ""), Receipt())


class ListIndicesOperation:
    """List one bounded page of index names and record counts."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return the manifest definition."""
        return LIST_INDICES_DEFINITION

    async def invoke(self, call: Call, input: ListIndicesInput) -> QueryAttempt[IndexPage]:
        """List one page; zero page size uses Algolia's configured default."""
        operation = LIST_INDICES_OPERATION_ID
        empty = IndexPage()
        if (
            not _is_nonnegative_int64(input.page)
            or type(input.hits_per_page) is not int
            or not 0 <= input.hits_per_page <= _MAX_HITS_PER_PAGE
        ):
            failure = _failure(operation, FailureKind.VALIDATION, "page or hitsPerPage is invalid")
            return QueryAttempt.branch_result(DEFECT, empty, Receipt(), failure)
        params = {"page": str(input.page)}
        if input.hits_per_page:
            params["hitsPerPage"] = str(input.hits_per_page)
        reply = await self.client.send(
            call, operation, "GET", "/indexes?" + urlencode(sorted(params.items()))
        )
        if not isinstance(reply, _ProviderReply) or reply.status != 200:
            return _query_failure(reply, operation, "index listing", empty)
        page = _object_body(reply.body)
        items = page.get("items")
        nb_pages = _value_or_default(page.get("nbPages"), 0)
        if not isinstance(items, list) or not _is_nonnegative_int64(nb_pages):
            failure = _failure(operation, FailureKind.PROTOCOL, "Algolia returned an invalid index page")
            return QueryAttempt.branch_result(INVALID_RESPONSE, empty, Receipt(), failure)
        summaries = []
        for item in items:
            name = item.get("name") if isinstance(item, dict) else None
            entries = _value_or_default(item.get("entries"), 0) if isinstance(item, dict) else 0
            if not isinstance(name, str) or not name or not _is_nonnegative_int64(entries):
                failure = _failure(operation, FailureKind.PROTOCOL, "Algolia returned an invalid index")
                return QueryAttempt.branch_result(INVALID_RESPONSE, empty, Receipt(), failure)
            summaries.append(IndexSummary(name, entries))
        return QueryAttempt.branch_result(LISTED, IndexPage(tuple(summaries), nb_pages), Receipt())


class PartialUpdateObjectOperation:
    """Set absolute string attributes on an existing record."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest definition."""
        return PARTIAL_UPDATE_OBJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: PartialUpdateObjectInput) -> IdempotencyKey:
        """Use the Dex call identity; setting the same values again is safe."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: PartialUpdateObjectInput) -> MutationAttempt[SavedObject]:
        """Queue an update without creating a missing record."""
        operation = PARTIAL_UPDATE_OBJECT_OPERATION_ID
        attributes = input.attributes
        if (
            not _is_valid_path_part(input.index_name)
            or not _is_valid_path_part(input.object_id)
            or not attributes
        ):
            return _invalid_mutation(operation, "indexName, objectID, and attributes are required")
        if "objectID" in attributes:
            return _invalid_mutation(operation, "objectID belongs in its dedicated field")
        if any(not isinstance(key, str) or not key.strip() for key in attributes):
            return _invalid_mutation(operation, "attribute names must be nonblank")
        payload = _encode_attributes(attributes)
        if payload is None:
            return _invalid_mutation(operation, "attribute payload is invalid or too large")
        path = _object_path(input.index_name, input.object_id) + "/partial?createIfNotExists=false"
        reply = await self.client.send(call, operation, "POST", path, payload)
        return _task_attempt(call, reply, operation, input.object_id, UPDATED, "attribute update")


class DeleteObjectOperation:
    """Queue removal of a record by its stable object ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Algolia client is required")
        self.client = client

    def definition(self) -> MutationDefinition:
        """Return the manifest definition."""
        return DELETE_OBJECT_DEFINITION

    def idempotency_key(self, call_id: CallID, input: ObjectInput) -> IdempotencyKey:
        """Use the Dex call identity; repeated removal reaches the same final state."""
        return IdempotencyKey(str(call_id))

    async def invoke(self, call: Call, input: ObjectInput) -> MutationAttempt[SavedObject]:
        """Queue deletion once and return the input ID with Algolia's task ID."""
        operation = DELETE_OBJECT_OPERATION_ID
        if not _is_valid_path_part(input.index_name) or not _is_valid_path_part(input.object_id):
            return _invalid_mutation(operation, "indexName and objectID are required")
        reply = await self.client.send(
            call, operation, "DELETE", _object_path(input.index_name, input.object_id)
        )
        return _task_attempt(call, reply, operation, input.object_id, DELETED, "record deletion")


QueryOutput = TypeVar("QueryOutput")


def _query_failure(
    reply: _ProviderReply | Failure | tuple[Failure, float],
    operation: str,
    action: str,
    empty: QueryOutput,
) -> QueryAttempt[QueryOutput]:
    if isinstance(reply, tuple):
        return QueryAttempt.retry(reply[0], reply[1])
    if isinstance(reply, Failure):
        branch = DEFECT if _is_local_failure(reply) else INVALID_RESPONSE
        return QueryAttempt.branch_result(branch, empty, Receipt(), reply)
    failure = _failure(
        operation, _rejection_kind(reply.status), f"Algolia rejected {action} with HTTP {reply.status}"
    )
    return QueryAttempt.branch_result(PROVIDER_REJECTED, empty, Receipt(), failure)


def _task_attempt(
    call: Call,
    reply: _ProviderReply | Failure | tuple[Failure, float],
    operation: str,
    object_id: str,
    branch: str,
    action: str,
) -> MutationAttempt[SavedObject]:
    first_attempt = call.context is None or call.context.attempt == 1
    if isinstance(reply, tuple):
        return MutationAttempt.retry(reply[0], reply[1])
    if isinstance(reply, Failure):
        if first_attempt and _is_local_failure(reply):
            return MutationAttempt.branch_result(DEFECT, SavedObject(), Receipt(), reply)
        return MutationAttempt.retry(reply)
    response = _object_body(reply.body)
    if reply.status != 200:
        if first_attempt and _is_definite_refusal(reply.status, response):
            failure = _failure(
                operation,
                _rejection_kind(reply.status),
                f"Algolia rejected {action} with HTTP {reply.status}",
            )
            return MutationAttempt.branch_result(PROVIDER_REJECTED, SavedObject(), Receipt(), failure)
        if operation == SAVE_OBJECT_OPERATION_ID:
            return MutationAttempt.retry(
                _failure(
                    operation,
                    FailureKind.AVAILABILITY,
                    f"Algolia answered record replacement with HTTP {reply.status}; outcome unknown",
                )
            )
        return MutationAttempt.retry(
            _failure(operation, FailureKind.TRANSPORT, f"Algolia {action} outcome is unknown")
        )
    response_id = response.get("objectID")
    task_id = response.get("taskID")
    is_deletion = operation == DELETE_OBJECT_OPERATION_ID
    has_matching_id = response_id == object_id or (is_deletion and response_id in (None, ""))
    if not has_matching_id or not _is_nonnegative_int64(task_id) or task_id == 0:
        task = "deletion" if is_deletion else "indexing"
        return MutationAttempt.retry(
            _failure(operation, FailureKind.PROTOCOL, f"Algolia returned an invalid {task} task")
        )
    return MutationAttempt.branch_result(branch, SavedObject(object_id, task_id), Receipt())


def _is_definite_refusal(status: int, response: dict[str, Any]) -> bool:
    message = response.get("message")
    task_id = _value_or_default(response.get("taskID"), 0)
    return (
        status in (400, 401, 403, 404, 411, 413, 414, 415, 422)
        and isinstance(message, str)
        and bool(message)
        and type(response.get("status")) is int
        and response["status"] == status
        and type(task_id) is int
        and task_id == 0
        and response.get("objectID") in (None, "")
    )


def _invalid_mutation(operation: str, message: str) -> MutationAttempt[SavedObject]:
    failure = _failure(operation, FailureKind.VALIDATION, message)
    return MutationAttempt.branch_result(DEFECT, SavedObject(), Receipt(), failure)


def _object_path(index_name: str, object_id: str) -> str:
    return (
        f"/indexes/{quote(index_name, safe=_PATH_SEGMENT_SAFE)}/{quote(object_id, safe=_PATH_SEGMENT_SAFE)}"
    )


def _encode_attributes(attributes: dict[str, str]) -> bytes | None:
    if not all(isinstance(value, str) for value in attributes.values()):
        return None
    document = json.dumps(attributes, separators=(",", ":"), ensure_ascii=False, sort_keys=True)
    for character in "<>&\u2028\u2029":
        document = document.replace(character, f"\\u{ord(character):04x}")
    try:
        payload = document.encode()
    except UnicodeEncodeError:
        return None
    return payload if len(payload) <= _MAX_RECORD_PAYLOAD_BYTES else None


def _object_body(body: bytes) -> dict[str, Any]:
    try:
        document = json.loads(body)
    except (ValueError, UnicodeDecodeError):
        return {}
    return document if isinstance(document, dict) else {}


def _value_or_default(value: Any, default: int) -> Any:
    return default if value is None else value


def _is_nonnegative_int64(value: object) -> TypeGuard[int]:
    return type(value) is int and 0 <= value < 1 << 63


def _decode_search_page(document: Any) -> SearchPage:
    if not isinstance(document, dict):
        raise ValueError
    nb_hits = document.get("nbHits", 0)
    hits = document.get("hits")
    if type(nb_hits) is not int or nb_hits < 0 or not isinstance(hits, list):
        raise ValueError
    return SearchPage(nb_hits, tuple(_decode_search_hit(hit) for hit in hits))


def _decode_search_hit(document: Any) -> SearchHit:
    if not isinstance(document, dict):
        raise ValueError
    object_id = document.get("objectID") or ""
    name = document.get("name") or ""
    if not isinstance(object_id, str) or not isinstance(name, str):
        raise ValueError
    return SearchHit(object_id, name)


def _is_valid_path_part(value: object) -> bool:
    return (
        isinstance(value, str) and bool(value.strip()) and not any(character in value for character in "/?&#")
    )


def _is_local_failure(failure: Failure) -> bool:
    return failure.kind in (FailureKind.AUTHENTICATION, FailureKind.LOCAL_DEFECT)


def _rejection_kind(status: int) -> FailureKind:
    if status == 401:
        return FailureKind.AUTHENTICATION
    if status == 403:
        return FailureKind.AUTHORIZATION
    return FailureKind.PROVIDER_REJECTION


def _is_terminal_credential_error(error: Exception) -> bool:
    """Report a credential failure that no later attempt resolves without a person."""
    # The generated connection module imports this module, so its predicate loads lazily.
    from ._generated.connection import is_credential_material_error

    return is_credential_material_error(error) or isinstance(
        error,
        (
            ReauthorizationRequiredError,
            ObjectNotFoundError,
            ConnectionNotSelectedError,
            CredentialBrokerRejectedError,
        ),
    )


def _failure(operation: str, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, CONNECTOR_ID, operation, message)


def _query_branch(branch: str, kind: FailureKind, message: str) -> QueryAttempt[SearchPage]:
    return QueryAttempt.branch_result(
        branch, SearchPage(), Receipt(), _failure(SEARCH_OPERATION_ID, kind, message)
    )


def _mutation_branch(branch: str, kind: FailureKind, message: str) -> MutationAttempt[SavedObject]:
    return MutationAttempt.branch_result(
        branch, SavedObject(), Receipt(), _failure(SAVE_OBJECT_OPERATION_ID, kind, message)
    )


Config.__doc__ = (
    "Algolia HTTP settings; zero or blank values use manifest defaults.\n\nThe"
    " default base URL is a host template: each call prefixes the application ID.\n"
)
Credentials.__doc__ = (
    "Public Algolia application ID and secret API key, resolved anew for every provider attempt."
)
