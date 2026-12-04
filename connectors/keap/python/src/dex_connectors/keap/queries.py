# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Keap CRM lookups and bounded pages."""

from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING, Generic, TypeVar, cast

from dex_connectors.sdk import Call, Failure, FailureKind, QueryAttempt, QueryDefinition, Receipt
from dex_connectors.sdk.providerhttp import encode_query_values

from ._generated import definitions, models
from .client import _valid_contact_id

if TYPE_CHECKING:
    from .client import Client

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")
_Item = TypeVar("_Item")


class _Query(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        empty: Callable[[], _Output],
        path: Callable[[_Input], str],
        decode: Callable[[object, _Input], _Output],
        branch: str,
        has_not_found: bool = False,
    ) -> None:
        self._client = client
        self._definition = definition
        self._empty = empty
        self._path = path
        self._decode = decode
        self._branch = branch
        self._has_not_found = has_not_found

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def invoke(self, call: Call, input: _Input) -> QueryAttempt[_Output]:
        """Validate inputs and return the selected Keap fields."""
        try:
            path = self._path(input)
        except ValueError:
            return self._terminal("defect", FailureKind.VALIDATION, "Keap query input is invalid")
        response = await self._client._get_path(call, path)
        if response.error == "credential":
            return self._terminal("defect", FailureKind.AUTHENTICATION, "Keap credentials are unavailable")
        if response.error == "request":
            return self._retry(FailureKind.TRANSPORT, "Keap request failed")
        if response.status in (408, 429) or response.status >= 500:
            return self._retry(
                FailureKind.AVAILABILITY, "Keap is temporarily unavailable", response.retry_after
            )
        if response.status == 404 and self._has_not_found:
            return self._terminal("notFound", FailureKind.NOT_FOUND, "Keap did not find the resource")
        if response.status != 200:
            return self._terminal(
                "providerRejected", FailureKind.PROVIDER_REJECTION, "Keap rejected the query"
            )
        if response.error == "too_large":
            return self._terminal(
                "invalidResponse", FailureKind.RESPONSE_TOO_LARGE, "Keap response exceeded its limit"
            )
        if response.error:
            return self._retry(FailureKind.TRANSPORT, "Keap response was interrupted")
        try:
            result = self._decode(json.loads(response.body), input)
        except ValueError:
            return self._terminal(
                "invalidResponse", FailureKind.PROTOCOL, "Keap returned an invalid query result"
            )
        return QueryAttempt.branch_result(self._branch, result, Receipt())

    def _terminal(self, branch: str, kind: FailureKind, message: str) -> QueryAttempt[_Output]:
        return QueryAttempt.branch_result(branch, self._empty(), Receipt(), self._failure(kind, message))

    def _retry(self, kind: FailureKind, message: str, delay: float = 0) -> QueryAttempt[_Output]:
        return QueryAttempt.retry(self._failure(kind, message), delay)

    def _failure(self, kind: FailureKind, message: str) -> Failure:
        return Failure(kind, "keap", self._definition.operation.operation_id, message)


def _resource_id(value: object) -> str:
    if not isinstance(value, str) or not _valid_contact_id(value):
        raise ValueError("Keap resource ID is invalid")
    return value


def _page_path(path: str, page_size: int, page_token: str, fields: str = "") -> str:
    if type(page_size) is not int or not 0 <= page_size <= 100 or len(page_token.encode()) > 2048:
        raise ValueError("Keap pagination input is invalid")
    values = {"page_size": [str(page_size or 20)]}
    if page_token:
        values["page_token"] = [page_token]
    if fields:
        values["fields"] = [fields]
    return f"{path}?{encode_query_values(values)}"


def _object(raw: object) -> dict[str, object]:
    if not isinstance(raw, dict):
        raise ValueError("Keap response is not an object")
    return cast(dict[str, object], raw)


def _text(row: dict[str, object], key: str) -> str:
    value = row.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError("Keap text field is invalid")
    return value


def _nonnegative_int(row: dict[str, object], key: str) -> int:
    value = row.get(key)
    if value is None:
        return 0
    if type(value) is not int or not 0 <= value <= (1 << 63) - 1:
        raise ValueError("Keap count or amount is invalid")
    return value


def _bool(row: dict[str, object], key: str) -> bool:
    value = row.get(key)
    if value is None:
        return False
    if not isinstance(value, bool):
        raise ValueError("Keap boolean field is invalid")
    return value


def _page(raw: object, key: str, decode: Callable[[object], _Item]) -> tuple[tuple[_Item, ...], str]:
    row = _object(raw)
    values = row.get(key)
    if not isinstance(values, list):
        raise ValueError("Keap result list is missing")
    return tuple(decode(item) for item in values), _text(row, "next_page_token")


def _matching_id(row: dict[str, object], key: str, expected: str | None = None) -> str:
    value = _resource_id(row.get(key))
    if expected is not None and value != expected:
        raise ValueError("Keap returned a different resource")
    return value


def _contact(raw: object) -> models.ContactProfile:
    row = _object(raw)
    return models.ContactProfile(_matching_id(row, "id"), _text(row, "given_name"), _text(row, "family_name"))


def _company(raw: object, company_id: str | None = None) -> models.CompanyProfile:
    row = _object(raw)
    return models.CompanyProfile(_matching_id(row, "id", company_id), _text(row, "company_name"))


def _note(raw: object, contact_id: str | None = None, note_id: str | None = None) -> models.ContactNote:
    row = _object(raw)
    return models.ContactNote(
        _matching_id(row, "id", note_id),
        _matching_id(row, "contact_id", contact_id),
        _text(row, "title"),
        _text(row, "text"),
    )


def _tag(raw: object) -> models.ContactTag:
    row = _object(_object(raw).get("tag"))
    return models.ContactTag(_matching_id(row, "id"), _text(row, "name"))


def _order(raw: object, order_id: str | None = None) -> models.OrderProfile:
    row = _object(raw)
    return models.OrderProfile(_matching_id(row, "id", order_id), _text(row, "title"), _text(row, "status"))


def _product(raw: object, product_id: str | None = None) -> models.ProductProfile:
    row = _object(raw)
    name = _text(row, "name")
    if not name.strip() or len(name.encode()) > 256:
        raise ValueError("Keap product name is invalid")
    return models.ProductProfile(
        _matching_id(row, "id", product_id),
        name,
        _text(row, "sku"),
        _nonnegative_int(_object(row.get("price")), "amount"),
    )


def _email(raw: object) -> models.EmailRecord:
    row = _object(raw)
    return models.EmailRecord(
        _matching_id(row, "id"),
        _text(row, "subject"),
        _text(row, "contact_id"),
        _text(row, "sent_to_address"),
    )


def _file(raw: object) -> models.FileMetadata:
    row = _object(raw)
    return models.FileMetadata(
        _matching_id(row, "id"),
        _text(row, "file_name"),
        _nonnegative_int(row, "file_size"),
        _bool(row, "is_public"),
    )


class ListContactsOperation(_Query[models.ListContactsInput, models.ContactsPage]):
    """List one bounded page of Keap CRM v2 contacts."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CONTACTS_DEFINITION,
            models.ContactsPage,
            lambda input: _page_path(
                "/rest/v2/contacts", input.page_size, input.page_token, "id,given_name,family_name"
            ),
            lambda raw, _: models.ContactsPage(*_page(raw, "contacts", _contact)),
            "listed",
            False,
        )


class GetCompanyOperation(_Query[models.CompanyIDInput, models.CompanyProfile]):
    """Read one Keap company by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_COMPANY_DEFINITION,
            models.CompanyProfile,
            lambda input: f"/rest/v2/companies/{_resource_id(input.company_id)}?fields=id%2Ccompany_name",
            lambda raw, input: _company(raw, input.company_id),
            "found",
            True,
        )


class ListCompaniesOperation(_Query[models.ListCompaniesInput, models.CompaniesPage]):
    """List one bounded page of Keap companies."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_COMPANIES_DEFINITION,
            models.CompaniesPage,
            lambda input: _page_path(
                "/rest/v2/companies", input.page_size, input.page_token, "id,company_name"
            ),
            lambda raw, _: models.CompaniesPage(*_page(raw, "companies", _company)),
            "listed",
            False,
        )


class GetContactNoteOperation(_Query[models.ContactNoteIDInput, models.ContactNote]):
    """Read one note attached to a Keap contact."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_CONTACT_NOTE_DEFINITION,
            models.ContactNote,
            lambda input: (
                f"/rest/v2/contacts/{_resource_id(input.contact_id)}/notes/{_resource_id(input.note_id)}"
            ),
            lambda raw, input: _note(raw, input.contact_id, input.note_id),
            "found",
            True,
        )


class ListContactNotesOperation(_Query[models.ListContactNotesInput, models.ContactNotesPage]):
    """List one page of notes attached to a Keap contact."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CONTACT_NOTES_DEFINITION,
            models.ContactNotesPage,
            lambda input: _page_path(
                f"/rest/v2/contacts/{_resource_id(input.contact_id)}/notes", input.page_size, input.page_token
            ),
            lambda raw, input: models.ContactNotesPage(
                *_page(raw, "notes", lambda item: _note(item, input.contact_id))
            ),
            "listed",
            True,
        )


class ListContactTagsOperation(_Query[models.ListContactTagsInput, models.ContactTagsPage]):
    """List one page of tags applied to a Keap contact."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_CONTACT_TAGS_DEFINITION,
            models.ContactTagsPage,
            lambda input: _page_path(
                f"/rest/v2/contacts/{_resource_id(input.contact_id)}/tags", input.page_size, input.page_token
            ),
            lambda raw, _: models.ContactTagsPage(*_page(raw, "tags", _tag)),
            "listed",
            True,
        )


class GetOrderOperation(_Query[models.OrderIDInput, models.OrderProfile]):
    """Read one Keap order by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_ORDER_DEFINITION,
            models.OrderProfile,
            lambda input: f"/rest/v2/orders/{_resource_id(input.order_id)}",
            lambda raw, input: _order(raw, input.order_id),
            "found",
            True,
        )


class ListOrdersOperation(_Query[models.ListOrdersInput, models.OrdersPage]):
    """List one bounded page of Keap orders."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_ORDERS_DEFINITION,
            models.OrdersPage,
            lambda input: _page_path("/rest/v2/orders", input.page_size, input.page_token),
            lambda raw, _: models.OrdersPage(*_page(raw, "orders", _order)),
            "listed",
            False,
        )


class GetProductOperation(_Query[models.ProductIDInput, models.ProductProfile]):
    """Read one Keap product by ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_PRODUCT_DEFINITION,
            models.ProductProfile,
            lambda input: f"/rest/v2/products/{_resource_id(input.product_id)}",
            lambda raw, input: _product(raw, input.product_id),
            "found",
            True,
        )


class ListProductsOperation(_Query[models.ListProductsInput, models.ProductsPage]):
    """List one bounded page of Keap products."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_PRODUCTS_DEFINITION,
            models.ProductsPage,
            lambda input: _page_path("/rest/v2/products", input.page_size, input.page_token),
            lambda raw, _: models.ProductsPage(*_page(raw, "products", _product)),
            "listed",
            False,
        )


class ListEmailsOperation(_Query[models.ListEmailsInput, models.EmailsPage]):
    """List one bounded page of Keap sent-email records."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_EMAILS_DEFINITION,
            models.EmailsPage,
            lambda input: _page_path("/rest/v2/emails", input.page_size, input.page_token),
            lambda raw, _: models.EmailsPage(*_page(raw, "emails", _email)),
            "listed",
            False,
        )


class ListFilesOperation(_Query[models.ListFilesInput, models.FilesPage]):
    """List one bounded page of Keap file metadata."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.LIST_FILES_DEFINITION,
            models.FilesPage,
            lambda input: _page_path("/rest/v2/files", input.page_size, input.page_token),
            lambda raw, _: models.FilesPage(*_page(raw, "files", _file)),
            "listed",
            False,
        )
