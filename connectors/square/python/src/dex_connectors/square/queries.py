# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Square reads for refunds, customers, orders, catalog, inventory, invoices and locations."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, Generic, TypeVar
from urllib.parse import quote

from dex_connectors.sdk import Call, FailureKind, QueryAttempt, QueryDefinition

from ._generated import definitions, models
from .client import Client, _failed, _object, _string, is_valid_path_segment

_Input = TypeVar("_Input")
_Output = TypeVar("_Output")


class _SquareQuery(Generic[_Input, _Output]):
    def __init__(
        self,
        client: Client,
        definition: QueryDefinition,
        empty: Callable[[], _Output],
        decoder: Callable[[object], _Output],
    ) -> None:
        branches = definition.branches
        if not branches:
            raise ValueError("Square Query requires a generated success branch")
        self._success = branches[0].id
        self._not_found = (
            "notFound" if any(branch.id == "notFound" for branch in branches) else "providerRejected"
        )
        self._client = client
        self._definition = definition
        self._empty = empty
        self._decoder = decoder

    def definition(self) -> QueryDefinition:
        """Return the generated Query contract."""
        return self._definition

    async def _read(
        self,
        call: Call,
        path: str,
        query: dict[str, str] | None = None,
        payload: dict[str, object] | None = None,
    ) -> QueryAttempt[_Output]:
        return await self._client.execute_read(
            call,
            self._definition.operation.operation_id,
            path,
            query or {},
            self._empty(),
            self._success,
            self._decoder,
            not_found=self._not_found,
            payload=payload,
        )

    def _invalid(self, message: str) -> QueryAttempt[_Output]:
        return _failed(
            self._definition.operation.operation_id, "defect", self._empty(), FailureKind.VALIDATION, message
        )


def _path(segment: str) -> str:
    return quote(segment, safe="$&+=:@")


def _items(row: dict[str, Any], name: str, decode: Callable[[object], _Output]) -> tuple[_Output, ...]:
    items = row.get(name)
    if items is None:
        return ()
    if not isinstance(items, list):
        raise ValueError("Square page collection must be an array")
    return tuple(decode(item) for item in items)


def _nullable_object(value: object) -> dict[str, Any] | None:
    return None if value is None else _object(value)


def _record(value: object) -> dict[str, Any]:
    return {} if value is None else _object(value)


def _integer(value: object) -> int:
    if value is None:
        return 0
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise ValueError("Square returned an invalid signed 64-bit integer")
    return value


def _identified(value: object, name: str) -> dict[str, Any]:
    resource = _object(_object(value).get(name))
    if resource.get("id") is None:
        raise ValueError("Square resource ID is missing")
    return resource


def _typed_resource(value: object, name: str, decode: Callable[[object], _Output]) -> _Output:
    resource = _object(_object(value).get(name))
    if not _string(resource, "id"):
        raise ValueError("Square resource ID is missing")
    return decode(resource)


def _money(value: object) -> models.Money:
    row = _record(value)
    return models.Money(_integer(row.get("amount")), _string(row, "currency"))


def _refund(value: object) -> models.Refund:
    row = _record(value)
    return models.Refund(
        _string(row, "id"),
        _string(row, "payment_id"),
        _string(row, "status"),
        _money(row.get("amount_money")),
    )


def _customer(value: object) -> models.Customer:
    row = _record(value)
    return models.Customer(
        _string(row, "id"),
        _string(row, "given_name"),
        _string(row, "family_name"),
        _string(row, "email_address"),
        _string(row, "reference_id"),
    )


def _order(value: object) -> models.Order:
    row = _record(value)
    return models.Order(
        _string(row, "id"),
        _string(row, "location_id"),
        _string(row, "state"),
        _integer(row.get("version")),
        _string(row, "reference_id"),
    )


def _count(value: object) -> models.InventoryCount:
    row = _record(value)
    return models.InventoryCount(
        _string(row, "catalog_object_id"),
        _string(row, "location_id"),
        _string(row, "state"),
        _string(row, "quantity"),
    )


def _refund_page(value: object) -> models.RefundPage:
    row = _record(value)
    return models.RefundPage(_items(row, "refunds", _refund), _string(row, "cursor"))


def _customer_page(value: object) -> models.CustomerPage:
    row = _record(value)
    return models.CustomerPage(_items(row, "customers", _customer), _string(row, "cursor"))


def _order_page(value: object) -> models.OrderPage:
    row = _record(value)
    return models.OrderPage(_items(row, "orders", _order), _string(row, "cursor"))


def _catalog_page(value: object) -> models.CatalogPage:
    row = _record(value)
    return models.CatalogPage(_items(row, "objects", _nullable_object), _string(row, "cursor"))


def _inventory_counts(value: object) -> models.InventoryCounts:
    row = _record(value)
    return models.InventoryCounts(_items(row, "counts", _count), _string(row, "cursor"))


def _invoice_page(value: object) -> models.InvoicePage:
    row = _record(value)
    return models.InvoicePage(_items(row, "invoices", _nullable_object), _string(row, "cursor"))


def _location_list(value: object) -> models.LocationList:
    row = _record(value)
    return models.LocationList(_items(row, "locations", _nullable_object))


class ListRefundsOperation(_SquareQuery[models.ListRefundsInput, models.RefundPage]):
    """List one page of Square payment refunds."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_REFUNDS_DEFINITION, models.RefundPage, _refund_page)

    async def invoke(self, call: Call, input: models.ListRefundsInput) -> QueryAttempt[models.RefundPage]:
        """Send the validated Square query."""
        return await self._read(call, "/refunds", {"cursor": input.cursor})


class GetRefundOperation(_SquareQuery[models.GetRefundInput, models.Refund]):
    """Read one Square payment refund."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_REFUND_DEFINITION,
            models.Refund,
            lambda value: _typed_resource(value, "refund", _refund),
        )

    async def invoke(self, call: Call, input: models.GetRefundInput) -> QueryAttempt[models.Refund]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.refund_id):
            return self._invalid("refundId must be a path segment")
        return await self._read(call, "/refunds/" + _path(input.refund_id))


class ListCustomersOperation(_SquareQuery[models.ListCustomersInput, models.CustomerPage]):
    """List one page of Square customers."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_CUSTOMERS_DEFINITION, models.CustomerPage, _customer_page)

    async def invoke(self, call: Call, input: models.ListCustomersInput) -> QueryAttempt[models.CustomerPage]:
        """Send the validated Square query."""
        return await self._read(call, "/customers", {"cursor": input.cursor})


class SearchCustomersOperation(_SquareQuery[models.SearchCustomersInput, models.CustomerPage]):
    """Search Square customers by email or reference ID."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.SEARCH_CUSTOMERS_DEFINITION, models.CustomerPage, _customer_page)

    async def invoke(
        self, call: Call, input: models.SearchCustomersInput
    ) -> QueryAttempt[models.CustomerPage]:
        """Send the validated Square query."""
        if not (input.email_address or input.reference_id):
            return self._invalid("emailAddress or referenceId is required")
        criteria = {
            key: {"exact": value}
            for key, value in (("email_address", input.email_address), ("reference_id", input.reference_id))
            if value
        }
        payload: dict[str, object] = {"query": {"filter": criteria}}
        path = "/customers/search"
        if input.cursor:
            payload["cursor"] = input.cursor
        return await self._read(call, path, payload=payload)


class GetCustomerOperation(_SquareQuery[models.GetCustomerInput, models.Customer]):
    """Read one Square customer."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_CUSTOMER_DEFINITION,
            models.Customer,
            lambda value: _typed_resource(value, "customer", _customer),
        )

    async def invoke(self, call: Call, input: models.GetCustomerInput) -> QueryAttempt[models.Customer]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.customer_id):
            return self._invalid("customerId must be a path segment")
        return await self._read(call, "/customers/" + _path(input.customer_id))


class SearchOrdersOperation(_SquareQuery[models.SearchOrdersInput, models.OrderPage]):
    """Search one page of Square orders for a location."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.SEARCH_ORDERS_DEFINITION, models.OrderPage, _order_page)

    async def invoke(self, call: Call, input: models.SearchOrdersInput) -> QueryAttempt[models.OrderPage]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.location_id):
            return self._invalid("locationId is required")
        payload: dict[str, object] = {"location_ids": [input.location_id]}
        path = "/orders/search"
        if input.cursor:
            payload["cursor"] = input.cursor
        return await self._read(call, path, payload=payload)


class GetOrderOperation(_SquareQuery[models.GetOrderInput, models.Order]):
    """Read one Square order."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_ORDER_DEFINITION,
            models.Order,
            lambda value: _typed_resource(value, "order", _order),
        )

    async def invoke(self, call: Call, input: models.GetOrderInput) -> QueryAttempt[models.Order]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.order_id):
            return self._invalid("orderId must be a path segment")
        return await self._read(call, "/orders/" + _path(input.order_id))


class ListCatalogObjectsOperation(_SquareQuery[models.ListCatalogObjectsInput, models.CatalogPage]):
    """List one page of Square catalog items."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.LIST_CATALOG_OBJECTS_DEFINITION, models.CatalogPage, _catalog_page
        )

    async def invoke(
        self, call: Call, input: models.ListCatalogObjectsInput
    ) -> QueryAttempt[models.CatalogPage]:
        """Send the validated Square query."""
        return await self._read(call, "/catalog/list", {"cursor": input.cursor, "types": "ITEM"})


class SearchCatalogObjectsOperation(_SquareQuery[models.SearchCatalogObjectsInput, models.CatalogPage]):
    """Search Square catalog items by text."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.SEARCH_CATALOG_OBJECTS_DEFINITION, models.CatalogPage, _catalog_page
        )

    async def invoke(
        self, call: Call, input: models.SearchCatalogObjectsInput
    ) -> QueryAttempt[models.CatalogPage]:
        """Send the validated Square query."""
        if not input.keyword:
            return self._invalid("keyword is required")
        payload: dict[str, object] = {
            "object_types": ["ITEM"],
            "query": {"text_query": {"keywords": [input.keyword]}},
        }
        path = "/catalog/search"
        if input.cursor:
            payload["cursor"] = input.cursor
        return await self._read(call, path, payload=payload)


class GetCatalogObjectOperation(_SquareQuery[models.GetCatalogObjectInput, models.CatalogObject]):
    """Read one Square catalog object."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_CATALOG_OBJECT_DEFINITION,
            lambda: models.CatalogObject({}),
            lambda value: models.CatalogObject(_identified(value, "object")),
        )

    async def invoke(
        self, call: Call, input: models.GetCatalogObjectInput
    ) -> QueryAttempt[models.CatalogObject]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.object_id):
            return self._invalid("objectId must be a path segment")
        return await self._read(call, "/catalog/object/" + _path(input.object_id))


class RetrieveInventoryCountOperation(
    _SquareQuery[models.RetrieveInventoryCountInput, models.InventoryCounts]
):
    """Read inventory counts for one catalog variation and optional location."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client, definitions.RETRIEVE_INVENTORY_COUNT_DEFINITION, models.InventoryCounts, _inventory_counts
        )

    async def invoke(
        self, call: Call, input: models.RetrieveInventoryCountInput
    ) -> QueryAttempt[models.InventoryCounts]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.catalog_object_id) or (
            input.location_id and not is_valid_path_segment(input.location_id)
        ):
            return self._invalid("valid catalogObjectId and locationId are required")
        query = {"cursor": input.cursor, "location_ids": input.location_id}
        return await self._read(call, "/inventory/" + _path(input.catalog_object_id), query)


class ListInvoicesOperation(_SquareQuery[models.ListInvoicesInput, models.InvoicePage]):
    """List one page of invoices at a Square location."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_INVOICES_DEFINITION, models.InvoicePage, _invoice_page)

    async def invoke(self, call: Call, input: models.ListInvoicesInput) -> QueryAttempt[models.InvoicePage]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.location_id):
            return self._invalid("locationId is required")
        return await self._read(call, "/invoices", {"cursor": input.cursor, "location_id": input.location_id})


class GetInvoiceOperation(_SquareQuery[models.GetInvoiceInput, models.Invoice]):
    """Read one Square invoice."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_INVOICE_DEFINITION,
            lambda: models.Invoice({}),
            lambda value: models.Invoice(_identified(value, "invoice")),
        )

    async def invoke(self, call: Call, input: models.GetInvoiceInput) -> QueryAttempt[models.Invoice]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.invoice_id):
            return self._invalid("invoiceId must be a path segment")
        return await self._read(call, "/invoices/" + _path(input.invoice_id))


class ListLocationsOperation(_SquareQuery[models.ListLocationsInput, models.LocationList]):
    """List seller locations and their IDs."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(client, definitions.LIST_LOCATIONS_DEFINITION, models.LocationList, _location_list)

    async def invoke(
        self, call: Call, _input: models.ListLocationsInput
    ) -> QueryAttempt[models.LocationList]:
        """Send the validated Square query."""
        return await self._read(call, "/locations")


class GetLocationOperation(_SquareQuery[models.GetLocationInput, models.Location]):
    """Read one seller location and its details."""

    def __init__(self, client: Client) -> None:
        """Bind the provider client."""
        super().__init__(
            client,
            definitions.GET_LOCATION_DEFINITION,
            lambda: models.Location({}),
            lambda value: models.Location(_identified(value, "location")),
        )

    async def invoke(self, call: Call, input: models.GetLocationInput) -> QueryAttempt[models.Location]:
        """Send the validated Square query."""
        if not is_valid_path_segment(input.location_id):
            return self._invalid("locationId must be a path segment")
        return await self._read(call, "/locations/" + _path(input.location_id))
