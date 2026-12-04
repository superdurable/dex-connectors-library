# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Kit subscriber, tag, form, custom field, and sequence operations."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from datetime import datetime
from ipaddress import ip_address
from typing import Any, Generic, TypeVar
from urllib.parse import urlencode, urlsplit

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
from .client import (
    Client,
    _cursor_and_size,
    _Exchange,
    _is_positive_kit_id,
    _Outcome,
    _subscriber_metadata,
    _subscribers_page,
    _valid_subscriber,
)

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSALS = {400, 401, 403, 404, 411, 413, 414, 415, 422}


class _Operation(Generic[_Input, _Output]):
    def __init__(self, client: Client) -> None:
        self.client = client


class _Query(_Operation[_Input, _Output]):
    contract: QueryDefinition

    def definition(self) -> QueryDefinition:
        """Return the generated query contract."""
        return self.contract


class _Mutation(_Operation[_Input, _Output]):
    contract: MutationDefinition

    def definition(self) -> MutationDefinition:
        """Return the generated mutation contract."""
        return self.contract

    def idempotency_key(self, call_id: CallID, _input: _Input) -> IdempotencyKey:
        """Use the stable Dex invocation ID for every attempt."""
        return IdempotencyKey(call_id)


class UpsertSubscriberOperation(_Mutation[models.UpsertSubscriberInput, models.SubscriberMetadata]):
    """Create or update a subscriber by email address."""

    contract = contracts.UPSERT_SUBSCRIBER_DEFINITION

    async def invoke(
        self, call: Call, input: models.UpsertSubscriberInput
    ) -> MutationAttempt[models.SubscriberMetadata]:
        """Validate and write the subscriber, returning only metadata."""
        empty = models.SubscriberMetadata()
        if not _valid_email(input.email_address) or not 0 <= _size(input.first_name) <= 255:
            return _mutation_defect(call, empty, "valid email and bounded first name are required")
        return await _write(
            self.client,
            call,
            "POST",
            "/subscribers",
            "upserted",
            empty,
            _decode_subscriber,
            payload={"email_address": input.email_address, "first_name": input.first_name},
        )


class CreateTagOperation(_Mutation[models.CreateTagInput, models.TagMetadata]):
    """Create or reuse a named Kit tag."""

    contract = contracts.CREATE_TAG_DEFINITION

    async def invoke(self, call: Call, input: models.CreateTagInput) -> MutationAttempt[models.TagMetadata]:
        """Return the tag accepted by Kit."""
        empty = models.TagMetadata()
        if not _bounded_label(input.name):
            return _mutation_defect(call, empty, "bounded tag name is required")
        return await _write(
            self.client,
            call,
            "POST",
            "/tags",
            "created",
            empty,
            lambda value: _tag(_object(value).get("tag")),
            payload={"name": input.name},
        )


class TagSubscriberOperation(_Mutation[models.TagSubscriberInput, models.SubscriberMetadata]):
    """Apply a tag to an existing subscriber."""

    contract = contracts.TAG_SUBSCRIBER_DEFINITION

    async def invoke(
        self, call: Call, input: models.TagSubscriberInput
    ) -> MutationAttempt[models.SubscriberMetadata]:
        """Return the subscriber identified by Kit."""
        empty = models.SubscriberMetadata()
        if not _valid_ids(input.tag_id, input.subscriber_id):
            return _mutation_defect(call, empty, "positive tag and subscriber IDs are required")
        path = f"/tags/{input.tag_id}/subscribers/{input.subscriber_id}"
        return await _write(
            self.client, call, "POST", path, "tagged", empty, _decode_subscriber, has_not_found=True
        )


class RemoveTagFromSubscriberOperation(_Mutation[models.TagSubscriberInput, models.TagRemoval]):
    """Remove a tag from an existing subscriber."""

    contract = contracts.REMOVE_TAG_FROM_SUBSCRIBER_DEFINITION

    async def invoke(
        self, call: Call, input: models.TagSubscriberInput
    ) -> MutationAttempt[models.TagRemoval]:
        """Return the identities after Kit acknowledges removal."""
        empty = models.TagRemoval()
        if not _valid_ids(input.tag_id, input.subscriber_id):
            return _mutation_defect(call, empty, "positive tag and subscriber IDs are required")
        path = f"/tags/{input.tag_id}/subscribers/{input.subscriber_id}"
        return await _delete(
            self.client,
            call,
            path,
            "removed",
            empty,
            models.TagRemoval(input.tag_id, input.subscriber_id, True),
            "Kit tag-removal response did not confirm the result",
        )


class CreateCustomFieldOperation(_Mutation[models.CreateCustomFieldInput, models.CustomFieldMetadata]):
    """Create or reuse a subscriber custom field."""

    contract = contracts.CREATE_CUSTOM_FIELD_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.CreateCustomFieldInput,
    ) -> MutationAttempt[models.CustomFieldMetadata]:
        """Return the field accepted by Kit."""
        empty = models.CustomFieldMetadata()
        if not _bounded_label(input.label):
            return _mutation_defect(call, empty, "bounded field label is required")
        return await _write(
            self.client,
            call,
            "POST",
            "/custom_fields",
            "created",
            empty,
            _decode_custom_field,
            payload={"label": input.label},
        )


class UpdateCustomFieldOperation(_Mutation[models.UpdateCustomFieldInput, models.CustomFieldMetadata]):
    """Replace a custom field's label."""

    contract = contracts.UPDATE_CUSTOM_FIELD_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.UpdateCustomFieldInput,
    ) -> MutationAttempt[models.CustomFieldMetadata]:
        """Return the field after Kit acknowledges the update."""
        empty = models.CustomFieldMetadata()
        if not _is_positive_kit_id(input.custom_field_id) or not _bounded_label(input.label):
            return _mutation_defect(call, empty, "positive field ID and bounded label are required")
        return await _write(
            self.client,
            call,
            "PUT",
            f"/custom_fields/{input.custom_field_id}",
            "updated",
            empty,
            _decode_custom_field,
            payload={"label": input.label},
            has_not_found=True,
        )


class DeleteCustomFieldOperation(_Mutation[models.CustomFieldIDInput, models.CustomFieldDeletion]):
    """Delete a custom field by its Kit ID."""

    contract = contracts.DELETE_CUSTOM_FIELD_DEFINITION

    async def invoke(
        self, call: Call, input: models.CustomFieldIDInput
    ) -> MutationAttempt[models.CustomFieldDeletion]:
        """Return the field identity when Kit acknowledges deletion."""
        empty = models.CustomFieldDeletion()
        if not _is_positive_kit_id(input.custom_field_id):
            return _mutation_defect(call, empty, "field ID must be positive")
        return await _delete(
            self.client,
            call,
            f"/custom_fields/{input.custom_field_id}",
            "deleted",
            empty,
            models.CustomFieldDeletion(input.custom_field_id, True),
            "Kit deletion response did not confirm the result",
        )


class AddSubscriberToFormOperation(_Mutation[models.AddSubscriberToFormInput, models.SubscriberMetadata]):
    """Attach a subscriber to a Kit form with its signup referrer."""

    contract = contracts.ADD_SUBSCRIBER_TO_FORM_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.AddSubscriberToFormInput,
    ) -> MutationAttempt[models.SubscriberMetadata]:
        """Return the subscriber after Kit acknowledges form membership."""
        empty = models.SubscriberMetadata()
        if not _valid_ids(input.form_id, input.subscriber_id) or not _valid_referrer(input.referrer):
            return _mutation_defect(call, empty, "positive IDs and an absolute HTTP(S) referrer are required")
        path = f"/forms/{input.form_id}/subscribers/{input.subscriber_id}"
        return await _write(
            self.client,
            call,
            "POST",
            path,
            "added",
            empty,
            _decode_subscriber,
            payload={"referrer": input.referrer},
            has_not_found=True,
        )


class AddSubscriberToSequenceOperation(
    _Mutation[models.AddSubscriberToSequenceInput, models.SubscriberMetadata]
):
    """Enroll a subscriber in a sequence with a bounded number of sends."""

    contract = contracts.ADD_SUBSCRIBER_TO_SEQUENCE_DEFINITION

    async def invoke(
        self,
        call: Call,
        input: models.AddSubscriberToSequenceInput,
    ) -> MutationAttempt[models.SubscriberMetadata]:
        """Return the acknowledged subscriber or an uncertain result after ambiguous sends."""
        empty = models.SubscriberMetadata()
        if not _valid_ids(input.sequence_id, input.subscriber_id):
            return _mutation_defect(call, empty, "positive sequence and subscriber IDs are required")
        return await _enroll(
            self.client,
            call,
            self.contract,
            f"/sequences/{input.sequence_id}/subscribers/{input.subscriber_id}",
        )


class ListTagsOperation(_Query[models.ListTagsInput, models.TagsPage]):
    """List one cursor page of tag IDs and names."""

    contract = contracts.LIST_TAGS_DEFINITION

    async def invoke(self, call: Call, input: models.ListTagsInput) -> QueryAttempt[models.TagsPage]:
        """Return the page and its continuation cursor."""
        empty = models.TagsPage()
        return await _read_page(
            self.client,
            call,
            "/tags",
            input.after,
            input.per_page,
            empty,
            lambda value, _: models.TagsPage(*_page(value, "tags", _tag)),
        )


class ListCustomFieldsOperation(_Query[models.ListCustomFieldsInput, models.CustomFieldsPage]):
    """List one cursor page of subscriber custom fields."""

    contract = contracts.LIST_CUSTOM_FIELDS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListCustomFieldsInput
    ) -> QueryAttempt[models.CustomFieldsPage]:
        """Return the page and its continuation cursor."""
        empty = models.CustomFieldsPage()
        return await _read_page(
            self.client,
            call,
            "/custom_fields",
            input.after,
            input.per_page,
            empty,
            lambda value, _: models.CustomFieldsPage(*_page(value, "custom_fields", _custom_field)),
        )


class ListFormsOperation(_Query[models.ListFormsInput, models.FormsPage]):
    """List one cursor page of Kit forms and landing pages."""

    contract = contracts.LIST_FORMS_DEFINITION

    async def invoke(self, call: Call, input: models.ListFormsInput) -> QueryAttempt[models.FormsPage]:
        """Return the page and its continuation cursor."""
        empty = models.FormsPage()
        return await _read_page(
            self.client,
            call,
            "/forms",
            input.after,
            input.per_page,
            empty,
            lambda value, _: models.FormsPage(*_page(value, "forms", _form)),
        )


class ListFormSubscribersOperation(_Query[models.ListFormSubscribersInput, models.SubscribersPage]):
    """List one cursor page of a form's subscribers."""

    contract = contracts.LIST_FORM_SUBSCRIBERS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListFormSubscribersInput
    ) -> QueryAttempt[models.SubscribersPage]:
        """Return the page and its continuation cursor."""
        empty = models.SubscribersPage()
        if not _is_positive_kit_id(input.form_id):
            return _query_defect(call, empty, "form ID, cursor, or perPage is invalid")
        path = f"/forms/{input.form_id}/subscribers"
        return await _read_page(
            self.client,
            call,
            path,
            input.after,
            input.per_page,
            empty,
            _subscribers_page,
            has_not_found=True,
            slim=True,
        )


class ListSequencesOperation(_Query[models.ListSequencesInput, models.SequencesPage]):
    """List one cursor page of Kit email sequences."""

    contract = contracts.LIST_SEQUENCES_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListSequencesInput
    ) -> QueryAttempt[models.SequencesPage]:
        """Return the page and its continuation cursor."""
        empty = models.SequencesPage()
        return await _read_page(
            self.client,
            call,
            "/sequences",
            input.after,
            input.per_page,
            empty,
            lambda value, _: models.SequencesPage(*_page(value, "sequences", _sequence)),
        )


class ListSequenceSubscribersOperation(_Query[models.ListSequenceSubscribersInput, models.SubscribersPage]):
    """List one cursor page of a sequence's subscribers."""

    contract = contracts.LIST_SEQUENCE_SUBSCRIBERS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListSequenceSubscribersInput
    ) -> QueryAttempt[models.SubscribersPage]:
        """Return the page and its continuation cursor."""
        empty = models.SubscribersPage()
        if not _is_positive_kit_id(input.sequence_id):
            return _query_defect(call, empty, "sequence ID, cursor, or perPage is invalid")
        path = f"/sequences/{input.sequence_id}/subscribers"
        return await _read_page(
            self.client,
            call,
            path,
            input.after,
            input.per_page,
            empty,
            _subscribers_page,
            has_not_found=True,
            slim=False,
        )


class ListTagSubscribersOperation(_Query[models.ListTagSubscribersInput, models.SubscribersPage]):
    """List one cursor page of subscribers who have a tag."""

    contract = contracts.LIST_TAG_SUBSCRIBERS_DEFINITION

    async def invoke(
        self, call: Call, input: models.ListTagSubscribersInput
    ) -> QueryAttempt[models.SubscribersPage]:
        """Return the page and its continuation cursor."""
        empty = models.SubscribersPage()
        if not _is_positive_kit_id(input.tag_id):
            return _query_defect(call, empty, "tag ID, cursor, or perPage is invalid")
        path = f"/tags/{input.tag_id}/subscribers"
        return await _read_page(
            self.client,
            call,
            path,
            input.after,
            input.per_page,
            empty,
            _subscribers_page,
            has_not_found=True,
            slim=True,
        )


async def _read_page(
    client: Client,
    call: Call,
    path: str,
    after: str,
    per_page: int,
    empty: _Output,
    decode: Callable[[object, int], _Output],
    *,
    has_not_found: bool = False,
    slim: bool = False,
) -> QueryAttempt[_Output]:
    operation = call.operation.operation_id
    pagination = _cursor_and_size(after, per_page)
    if pagination is None:
        return _query_defect(call, empty, "cursor or perPage is invalid")
    cursor, page_size = pagination
    query = {"per_page": str(page_size)}
    if cursor:
        query["after"] = cursor
    if slim:
        query["slim"] = "true"
    value = await client.get(call, operation, path + "?" + urlencode(sorted(query.items())), has_not_found)
    if isinstance(value, _Outcome):
        return value.with_empty(empty)
    try:
        return QueryAttempt.branch_result("listed", decode(value, page_size), Receipt())
    except ValueError:
        return QueryAttempt.branch_result(
            "invalidResponse",
            empty,
            Receipt(),
            _failure(call, FailureKind.PROTOCOL, "Kit returned invalid JSON"),
        )


async def _write(
    client: Client,
    call: Call,
    method: str,
    path: str,
    branch: str,
    empty: _Output,
    decode: Callable[[object], _Output],
    *,
    payload: dict[str, str] | None = None,
    has_not_found: bool = False,
) -> MutationAttempt[_Output]:
    encoded = json.dumps(payload).encode() if payload is not None else None
    result = await client._request(call, method, path, encoded)
    handled = _classify_write(call, result, empty, has_not_found)
    if handled is not None:
        return handled
    if result.status not in (200, 201):
        return _retry(call, FailureKind.TRANSPORT, "Kit write outcome is unknown", result.retry_after)
    try:
        return MutationAttempt.branch_result(branch, decode(json.loads(result.body)), Receipt())
    except ValueError:
        return _retry(call, FailureKind.PROTOCOL, "Kit write response did not confirm the result")


async def _delete(
    client: Client,
    call: Call,
    path: str,
    branch: str,
    empty: _Output,
    value: _Output,
    message: str,
) -> MutationAttempt[_Output]:
    result = await client._request(call, "DELETE", path)
    handled = _classify_write(call, result, empty, True)
    if handled is not None:
        return handled
    if result.status != 204:
        return _retry(call, FailureKind.PROTOCOL, message, result.retry_after)
    return MutationAttempt.branch_result(branch, value, Receipt())


def _classify_write(
    call: Call,
    result: _Exchange,
    empty: _Output,
    has_not_found: bool,
) -> MutationAttempt[_Output] | None:
    if result.error == "credential":
        return _mutation_branch(
            call, empty, "defect", FailureKind.AUTHENTICATION, "Kit credentials are unavailable"
        )
    if result.error == "request":
        return _retry(call, FailureKind.TRANSPORT, "Kit request failed")
    if result.status == 429:
        return _retry(call, FailureKind.RATE_LIMIT, "Kit rate limited the request", result.retry_after)
    if result.status == 408 or result.status >= 500:
        return _retry(call, FailureKind.AVAILABILITY, "Kit temporarily unavailable", result.retry_after)
    if result.status >= 400:
        if not _definite_refusal(result):
            return _retry(call, FailureKind.TRANSPORT, "Kit write outcome is unknown", result.retry_after)
        if result.status == 404 and has_not_found:
            return _mutation_branch(
                call, empty, "notFound", FailureKind.NOT_FOUND, "Kit did not find the resource"
            )
        return _mutation_branch(
            call,
            empty,
            "providerRejected",
            FailureKind.PROVIDER_REJECTION,
            f"Kit rejected HTTP {result.status}",
        )
    if result.error == "too_large":
        return _retry(call, FailureKind.RESPONSE_TOO_LARGE, "Kit write response exceeded configured limit")
    if result.error == "echoed_credential":
        return _retry(call, FailureKind.PROTOCOL, "Kit write response did not confirm the result")
    if result.error:
        return _retry(call, FailureKind.TRANSPORT, "Kit response was interrupted")
    return None


async def _enroll(
    client: Client,
    call: Call,
    contract: MutationDefinition,
    path: str,
) -> MutationAttempt[models.SubscriberMetadata]:
    empty = models.SubscriberMetadata()
    try:
        fence = Fence(call, contract.step_defaults.execute_method_timeout, max_sends=call.max_sends)
    except ValueError:
        return _mutation_branch(
            call,
            empty,
            "defect",
            FailureKind.LOCAL_DEFECT,
            "sequence dispatch fence could not be constructed",
        )
    decision = await fence.decide()
    if decision.kind == DecisionKind.FAIL_CLOSED:
        return _retry(call, FailureKind.TRANSPORT, "an earlier sequence enrollment may have succeeded")
    if decision.kind == DecisionKind.READ_BACK_REQUIRED:
        return _uncertain(call, FailureKind.TRANSPORT, "an earlier sequence enrollment may have succeeded")
    can_resend = decision.prior_send_upper_bound + 1 < call.max_sends

    async def dispatch(_: datetime) -> _Exchange:
        return await client._request(call, "POST", path, b"{}")

    try:
        result = await fence.dispatch(dispatch)
    except (CheckpointError, DispatchNotAllowedError, InsufficientAttemptTimeError):
        return _retry(call, FailureKind.AVAILABILITY, "sequence dispatch could not start")
    except TimeoutError:
        result = _Exchange(error="request")
    if result.error == "credential":
        if decision.prior_send_upper_bound:
            return _uncertain(
                call, FailureKind.AUTHENTICATION, "earlier sequence enrollment may have succeeded"
            )
        return _mutation_branch(
            call, empty, "defect", FailureKind.AUTHENTICATION, "Kit credentials are unavailable"
        )
    if result.status in (429, 503):
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY, "retry checkpoint failed")
        return _retry(
            call, FailureKind.AVAILABILITY, "Kit did not process sequence enrollment", result.retry_after
        )
    if result.error or result.status == 408 or result.status >= 500:
        return _unknown_enrollment(call, can_resend, FailureKind.TRANSPORT, result.retry_after)
    if result.status not in (200, 201):
        if not _definite_refusal(result):
            return _unknown_enrollment(call, can_resend, FailureKind.TRANSPORT, result.retry_after)
        is_missing = result.status == 404
        kind = FailureKind.NOT_FOUND if is_missing else FailureKind.PROVIDER_REJECTION
        if decision.prior_send_upper_bound:
            return _uncertain(call, kind, "earlier enrollment may have succeeded")
        try:
            await fence.record_can_resend()
        except (CheckpointError, DispatchNotAllowedError):
            return _retry(call, FailureKind.AVAILABILITY, "rejection checkpoint failed")
        branch = "notFound" if is_missing else "providerRejected"
        message = (
            "Kit did not find the sequence or subscriber"
            if is_missing
            else "Kit rejected sequence enrollment"
        )
        return _mutation_branch(call, empty, branch, kind, message)
    try:
        subscriber = _decode_subscriber(json.loads(result.body))
        return MutationAttempt.branch_result("added", subscriber, Receipt())
    except ValueError:
        return _unknown_enrollment(call, can_resend, FailureKind.PROTOCOL)


def _unknown_enrollment(
    call: Call,
    can_resend: bool,
    kind: FailureKind,
    delay: float = 0,
) -> MutationAttempt[models.SubscriberMetadata]:
    message = (
        "sequence enrollment cannot be confirmed"
        if kind == FailureKind.PROTOCOL
        else "sequence enrollment outcome is unknown"
    )
    return _retry(call, kind, message, delay) if can_resend else _uncertain(call, kind, message)


def _uncertain(call: Call, kind: FailureKind, message: str) -> MutationAttempt[models.SubscriberMetadata]:
    return MutationAttempt.uncertain(models.SubscriberMetadata(), _failure(call, kind, message), Receipt())


def _definite_refusal(result: _Exchange) -> bool:
    if result.status not in _REFUSALS:
        return False
    try:
        value = _object(json.loads(result.body))
    except ValueError:
        return False
    return (
        value.get("success") is not True
        and value.get("accepted") is not True
        and all(value.get(key) in (None, {}) for key in ("id", "content", "data"))
        and any(value.get(key) not in (None, "", [], {}) for key in ("error", "errors", "message"))
    )


def _object(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Kit response is missing an object")
    return value


def _decode_subscriber(value: object) -> models.SubscriberMetadata:
    subscriber = _object(value).get("subscriber")
    if not _valid_subscriber(subscriber):
        raise ValueError("Kit returned invalid subscriber metadata")
    return _subscriber_metadata(subscriber)


def _page(
    value: object,
    key: str,
    decode: Callable[[object], _Output],
) -> tuple[tuple[_Output, ...], str]:
    document = _object(value)
    items = document.get(key)
    pagination = _object(document.get("pagination"))
    if not isinstance(items, list):
        raise ValueError("Kit response is missing a page")
    has_next = _optional_bool(pagination, "has_next_page")
    cursor = pagination.get("end_cursor")
    if (cursor is not None and not isinstance(cursor, str)) or (has_next and not cursor):
        raise ValueError("Kit response contains an invalid cursor")
    return tuple(decode(item) for item in items), (cursor or "") if has_next else ""


def _tag(value: object) -> models.TagMetadata:
    item = _object(value)
    return models.TagMetadata(_response_id(item), _required_text(item, "name"))


def _decode_custom_field(value: object) -> models.CustomFieldMetadata:
    return _custom_field(_object(value).get("custom_field"))


def _custom_field(value: object) -> models.CustomFieldMetadata:
    item = _object(value)
    return models.CustomFieldMetadata(
        _response_id(item),
        _required_text(item, "name"),
        _required_text(item, "key"),
        _required_text(item, "label"),
    )


def _form(value: object) -> models.FormMetadata:
    item = _object(value)
    form_type = _required_text(item, "type")
    if form_type not in ("embed", "hosted"):
        raise ValueError("Kit form type is invalid")
    return models.FormMetadata(_response_id(item), _required_text(item, "name"), form_type)


def _sequence(value: object) -> models.SequenceMetadata:
    item = _object(value)
    return models.SequenceMetadata(
        _response_id(item),
        _required_text(item, "name"),
        _optional_bool(item, "active"),
        _optional_bool(item, "repeat"),
    )


def _response_id(item: dict[str, Any]) -> int:
    value = item.get("id")
    if type(value) is not int or not _is_positive_kit_id(value):
        raise ValueError("Kit returned an invalid ID")
    return value


def _required_text(item: dict[str, Any], field: str) -> str:
    value = item.get(field)
    if not isinstance(value, str) or not value:
        raise ValueError("Kit response is missing text")
    return value


def _optional_bool(item: dict[str, Any], field: str) -> bool:
    value = item.get(field)
    if value is None:
        return False
    if type(value) is not bool:
        raise ValueError("Kit response contains an invalid boolean")
    return value


def _valid_ids(*values: int) -> bool:
    return all(_is_positive_kit_id(value) for value in values)


def _size(value: str) -> int:
    try:
        return len(value.encode())
    except UnicodeEncodeError:
        return -1


def _bounded_label(value: str) -> bool:
    return bool(value.strip()) and 0 < _size(value) <= 255


def _valid_email(value: str) -> bool:
    if not 0 < _size(value) <= 320 or value.count("@") != 1:
        return False
    local, domain = value.split("@")
    if not _email_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        try:
            return "%" not in domain and ip_address(domain[1:-1]) is not None
        except ValueError:
            return False
    return _email_atom(domain)


def _email_atom(part: str) -> bool:
    atom = r"[^\x00-\x20\x7f()<>@,;:\\\"\[\]]+"
    return (
        re.fullmatch(atom, part) is not None
        and not part.startswith(".")
        and not part.endswith(".")
        and ".." not in part
    )


def _valid_referrer(value: str) -> bool:
    if not 0 < _size(value) <= 2048 or any(
        ord(character) < 32 or ord(character) == 127 for character in value
    ):
        return False
    try:
        parsed = urlsplit(value)
    except ValueError:
        return False
    return (
        parsed.scheme in ("https", "http")
        and re.fullmatch(r"(?:\[[^\[\]]+\]|[^:\[\]@ <>\\^\`\"{}|]*)(?::[0-9]*)?", parsed.netloc) is not None
        and bool(parsed.netloc)
        and re.search(r"%(?![A-Fa-f0-9]{2})", parsed.netloc + "/" + parsed.path + "#" + parsed.fragment)
        is None
    )


def _failure(call: Call, kind: FailureKind, message: str) -> Failure:
    return Failure(kind, "kit", call.operation.operation_id, message)


def _query_defect(call: Call, empty: _Output, message: str) -> QueryAttempt[_Output]:
    return QueryAttempt.branch_result(
        "defect", empty, Receipt(), _failure(call, FailureKind.VALIDATION, message)
    )


def _mutation_defect(call: Call, empty: _Output, message: str) -> MutationAttempt[_Output]:
    return _mutation_branch(call, empty, "defect", FailureKind.VALIDATION, message)


def _mutation_branch(
    call: Call,
    empty: _Output,
    branch: str,
    kind: FailureKind,
    message: str,
) -> MutationAttempt[_Output]:
    return MutationAttempt.branch_result(branch, empty, Receipt(), _failure(call, kind, message))


def _retry(call: Call, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
    return MutationAttempt.retry(_failure(call, kind, message), delay)
