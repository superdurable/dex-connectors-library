# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Keap CRM writes that safely repeat."""

from __future__ import annotations

import json
from collections.abc import Callable
from ipaddress import ip_address
from typing import TYPE_CHECKING, Generic, TypeVar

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

from ._generated import definitions, models
from .client import _valid_contact_id
from .queries import _company, _contact, _note, _object, _order, _product

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_REFUSAL_STATUSES = {400, 401, 403, 404, 411, 413, 414, 415, 422}
_ADDRESS_SPECIALS = r"()<>[]:;@\","


class _Mutation(Generic[_Input, _Output]):
    def __init__(
        self, client: Client, definition: MutationDefinition, empty: Callable[[], _Output], branch: str
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._branch = branch

    def definition(self) -> MutationDefinition:
        """Return the generated Mutation contract."""
        return self._definition

    def idempotency_key(self, call_id: CallID, input: _Input) -> IdempotencyKey:
        """Use the same Dex call identity for every attempt."""
        return IdempotencyKey(call_id)

    async def _write(
        self,
        call: Call,
        method: str,
        path: str,
        decode: Callable[[object], _Output],
        *,
        payload: dict[str, object] | None = None,
        statuses: tuple[int, ...] = (200,),
        contact_deletion: bool = False,
    ) -> MutationAttempt[_Output]:
        response = await self._client._request(call, method, path, payload)
        status = response.status
        refused = status >= 400 and not response.error and _definite_refusal(status, response.body)
        if status == 404 and (contact_deletion or refused):
            if self._definition.operation.operation_id != "upsertContact":
                return self._terminal("notFound", FailureKind.NOT_FOUND, "Keap did not find the resource")
        if response.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Keap credentials are unavailable")
        if response.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Keap request failed")
        if status in (408, 429) or status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Keap is temporarily unavailable", response.retry_after
            )
        if status >= 400 and status != 404:
            if refused:
                return self._terminal(
                    "providerRejected", FailureKind.PROVIDER_REJECTION, "Keap rejected the write"
                )
            return self._retry(FailureKind.TRANSPORT, "Keap write outcome is unknown", response.retry_after)
        if response.error == "too_large":
            return self._retry(FailureKind.RESPONSE_TOO_LARGE, "Keap write response exceeded its limit")
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Keap response was interrupted")
        if status not in statuses:
            return self._retry(FailureKind.TRANSPORT, "Keap write outcome is unknown", response.retry_after)
        try:
            raw = _json(response.body) if status != 204 and response.body else None
            confirmed = decode(raw)
        except ValueError:
            return self._retry(FailureKind.PROTOCOL, "Keap write confirmation is invalid")
        return MutationAttempt.branch_result(self._branch, confirmed, Receipt())

    def _invalid(self) -> MutationAttempt[_Output]:
        return self._terminal("defect", FailureKind.VALIDATION, "Keap write input is invalid")

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> MutationAttempt[_Output]:
        return MutationAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> MutationAttempt[_Output]:
        return MutationAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "keap", self._definition.operation.operation_id, message)


def _reject_json_constant(token: str) -> object:
    raise ValueError("Keap returned an invalid JSON number")


def _json(body: bytes) -> object:
    return json.loads(body, parse_constant=_reject_json_constant)


def _definite_refusal(status: int, body: bytes) -> bool:
    if status not in _REFUSAL_STATUSES:
        return False
    try:
        record = _object(_json(body))
    except ValueError:
        return False
    return (
        all(record.get(key) is not True for key in ("success", "accepted"))
        and all(record.get(key) in (None, {}) for key in ("id", "content", "data"))
        and any(record.get(key) not in (None, "", [], {}) for key in ("error", "errors", "message"))
    )


def _valid_ids(*values: str) -> bool:
    return all(_valid_contact_id(value) for value in values)


def _required_text(text: str, max_bytes: int = 256) -> bool:
    return bool(text.strip()) and len(text.encode()) <= max_bytes


def _valid_upsert_email(value: str) -> bool:
    local, separator, domain = value.partition("@")
    if not separator or not _dot_atom(local):
        return False
    if domain.startswith("[") and domain.endswith("]"):
        literal = domain[1:-1]
        if "%" in literal:
            return False
        try:
            ip_address(literal)
        except ValueError:
            return False
        return True
    return _dot_atom(domain)


def _dot_atom(value: str) -> bool:
    return all(
        part and all(ord(ch) >= 128 or ("!" <= ch <= "~" and ch not in _ADDRESS_SPECIALS) for ch in part)
        for part in value.split(".")
    )


def _confirmed(value: _Output, matches: Callable[[_Output], bool]) -> _Output:
    if not matches(value):
        raise ValueError("Keap returned a different resource or state")
    return value


def _applied_tag(raw: object, contact_id: str, tag_id: str) -> models.ContactTagChange:
    results = _object(_object(raw).get("results"))
    if any(value is not None and not isinstance(value, str) for value in results.values()):
        raise ValueError("Keap tag results are invalid")
    status = results.get(tag_id)
    if not isinstance(status, str) or status.lower() != "successfully applied tag":
        raise ValueError("Keap did not confirm the tag application")
    return models.ContactTagChange(contact_id, tag_id, True)


class UpsertContactOperation(_Mutation[models.UpsertContactInput, models.ContactProfile]):
    """Create or update a contact by email using Keap duplicate matching."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPSERT_CONTACT_DEFINITION, models.ContactProfile, "upserted")

    async def invoke(
        self, call: Call, input: models.UpsertContactInput
    ) -> MutationAttempt[models.ContactProfile]:
        """Validate inputs and send the Keap write."""
        if (
            len(input.email.encode()) > 75
            or not _valid_upsert_email(input.email)
            or len(input.given_name.encode()) > 128
            or len(input.family_name.encode()) > 128
        ):
            return self._invalid()
        return await self._write(
            call,
            "POST",
            "/rest/v2/contacts?duplicate_option=Email&fields=id%2Cgiven_name%2Cfamily_name",
            _contact,
            payload={
                "email_addresses": [{"email": input.email, "field": "EMAIL1"}],
                "given_name": input.given_name,
                "family_name": input.family_name,
            },
            statuses=(200, 201),
        )


class DeleteContactOperation(_Mutation[models.GetContactInput, models.ContactDeletion]):
    """Delete one Keap CRM v2 contact by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_CONTACT_DEFINITION, models.ContactDeletion, "deleted")

    async def invoke(
        self, call: Call, input: models.GetContactInput
    ) -> MutationAttempt[models.ContactDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.contact_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/contacts/{input.contact_id}",
            lambda _: models.ContactDeletion(input.contact_id, True),
            statuses=(200, 204),
            contact_deletion=True,
        )


class UpdateCompanyOperation(_Mutation[models.UpdateCompanyInput, models.CompanyProfile]):
    """Replace a Keap company's name by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_COMPANY_DEFINITION, models.CompanyProfile, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateCompanyInput
    ) -> MutationAttempt[models.CompanyProfile]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.company_id) or not _required_text(input.name):
            return self._invalid()
        return await self._write(
            call,
            "PATCH",
            f"/rest/v2/companies/{input.company_id}",
            lambda raw: _confirmed(_company(raw, input.company_id), lambda value: value.name == input.name),
            payload={"company_name": input.name},
        )


class DeleteCompanyOperation(_Mutation[models.CompanyIDInput, models.CompanyDeletion]):
    """Delete one Keap company by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_COMPANY_DEFINITION, models.CompanyDeletion, "deleted")

    async def invoke(
        self, call: Call, input: models.CompanyIDInput
    ) -> MutationAttempt[models.CompanyDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.company_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/companies/{input.company_id}",
            lambda _: models.CompanyDeletion(input.company_id, True),
            statuses=(200, 204),
        )


class UpdateContactNoteOperation(_Mutation[models.UpdateContactNoteInput, models.ContactNote]):
    """Replace a Keap contact note's title and text."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_CONTACT_NOTE_DEFINITION, models.ContactNote, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateContactNoteInput
    ) -> MutationAttempt[models.ContactNote]:
        """Validate inputs and send the Keap write."""
        if (
            not _valid_ids(input.contact_id, input.note_id)
            or not _required_text(input.title)
            or len(input.text.encode()) > 16_384
        ):
            return self._invalid()
        return await self._write(
            call,
            "PATCH",
            f"/rest/v2/contacts/{input.contact_id}/notes/{input.note_id}?update_mask=title%2Ctext",
            lambda raw: _confirmed(
                _note(raw, input.contact_id, input.note_id),
                lambda value: value.title == input.title and value.text == input.text,
            ),
            payload={"title": input.title, "text": input.text},
        )


class DeleteContactNoteOperation(_Mutation[models.ContactNoteIDInput, models.ContactNoteDeletion]):
    """Delete a Keap contact note."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.DELETE_CONTACT_NOTE_DEFINITION, models.ContactNoteDeletion, "deleted"
        )

    async def invoke(
        self, call: Call, input: models.ContactNoteIDInput
    ) -> MutationAttempt[models.ContactNoteDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.contact_id, input.note_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/contacts/{input.contact_id}/notes/{input.note_id}",
            lambda _: models.ContactNoteDeletion(input.contact_id, input.note_id, True),
            statuses=(200, 204),
        )


class ApplyContactTagOperation(_Mutation[models.ContactTagInput, models.ContactTagChange]):
    """Apply an existing Keap tag to one contact."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.APPLY_CONTACT_TAG_DEFINITION, models.ContactTagChange, "applied")

    async def invoke(
        self, call: Call, input: models.ContactTagInput
    ) -> MutationAttempt[models.ContactTagChange]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.contact_id, input.tag_id):
            return self._invalid()
        return await self._write(
            call,
            "POST",
            f"/rest/v2/tags/{input.tag_id}/contacts:applyTags",
            lambda raw: _applied_tag(raw, input.contact_id, input.tag_id),
            payload={"contact_ids": [input.contact_id]},
        )


class RemoveContactTagOperation(_Mutation[models.ContactTagInput, models.ContactTagChange]):
    """Remove an existing Keap tag from one contact."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.REMOVE_CONTACT_TAG_DEFINITION, models.ContactTagChange, "removed"
        )

    async def invoke(
        self, call: Call, input: models.ContactTagInput
    ) -> MutationAttempt[models.ContactTagChange]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.contact_id, input.tag_id):
            return self._invalid()
        return await self._write(
            call,
            "POST",
            f"/rest/v2/tags/{input.tag_id}/contacts:removeTags",
            lambda _: models.ContactTagChange(input.contact_id, input.tag_id, True),
            payload={"contact_ids": [input.contact_id]},
            statuses=(200, 204),
        )


class UpdateOrderTitleOperation(_Mutation[models.UpdateOrderTitleInput, models.OrderProfile]):
    """Replace a Keap order's title by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_ORDER_TITLE_DEFINITION, models.OrderProfile, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateOrderTitleInput
    ) -> MutationAttempt[models.OrderProfile]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.order_id) or not _required_text(input.title):
            return self._invalid()
        return await self._write(
            call,
            "PATCH",
            f"/rest/v2/orders/{input.order_id}?update_mask=order_title",
            lambda raw: _confirmed(_order(raw, input.order_id), lambda value: value.title == input.title),
            payload={"order_title": input.title},
        )


class DeleteOrderOperation(_Mutation[models.OrderIDInput, models.OrderDeletion]):
    """Delete one Keap order by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_ORDER_DEFINITION, models.OrderDeletion, "deleted")

    async def invoke(self, call: Call, input: models.OrderIDInput) -> MutationAttempt[models.OrderDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.order_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/orders/{input.order_id}",
            lambda _: models.OrderDeletion(input.order_id, True),
            statuses=(200, 204),
        )


class UpdateProductOperation(_Mutation[models.UpdateProductInput, models.ProductProfile]):
    """Replace a Keap product's name and price."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.UPDATE_PRODUCT_DEFINITION, models.ProductProfile, "updated")

    async def invoke(
        self, call: Call, input: models.UpdateProductInput
    ) -> MutationAttempt[models.ProductProfile]:
        """Validate inputs and send the Keap write."""
        if (
            not _valid_ids(input.product_id)
            or not _required_text(input.name)
            or type(input.price_minor) is not int
            or not 0 <= input.price_minor <= (1 << 63) - 1
        ):
            return self._invalid()
        return await self._write(
            call,
            "PATCH",
            f"/rest/v2/products/{input.product_id}?update_mask=name,price",
            lambda raw: _confirmed(
                _product(raw, input.product_id),
                lambda value: value.name == input.name and value.price_minor == input.price_minor,
            ),
            payload={"name": input.name, "price": input.price_minor},
        )


class DeleteProductOperation(_Mutation[models.ProductIDInput, models.ProductDeletion]):
    """Delete one Keap product by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_PRODUCT_DEFINITION, models.ProductDeletion, "deleted")

    async def invoke(
        self, call: Call, input: models.ProductIDInput
    ) -> MutationAttempt[models.ProductDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.product_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/products/{input.product_id}",
            lambda _: models.ProductDeletion(input.product_id, True),
            statuses=(200, 204),
        )


class DeleteEmailRecordOperation(_Mutation[models.EmailRecordIDInput, models.EmailRecordDeletion]):
    """Delete one Keap sent-email record."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.DELETE_EMAIL_RECORD_DEFINITION, models.EmailRecordDeletion, "deleted"
        )

    async def invoke(
        self, call: Call, input: models.EmailRecordIDInput
    ) -> MutationAttempt[models.EmailRecordDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.email_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/emails/{input.email_id}",
            lambda _: models.EmailRecordDeletion(input.email_id, True),
            statuses=(200, 204),
        )


class DeleteFileOperation(_Mutation[models.FileIDInput, models.FileDeletion]):
    """Delete one Keap file by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.DELETE_FILE_DEFINITION, models.FileDeletion, "deleted")

    async def invoke(self, call: Call, input: models.FileIDInput) -> MutationAttempt[models.FileDeletion]:
        """Validate inputs and send the Keap write."""
        if not _valid_ids(input.file_id):
            return self._invalid()
        return await self._write(
            call,
            "DELETE",
            f"/rest/v2/files/{input.file_id}",
            lambda _: models.FileDeletion(input.file_id, True),
            statuses=(200, 204),
        )
