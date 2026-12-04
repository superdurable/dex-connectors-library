# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Square resource queries."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.square import (
    CatalogObject,
    CatalogPage,
    Connection,
    Customer,
    CustomerPage,
    GetCatalogObjectInput,
    GetCustomerInput,
    GetInvoiceInput,
    GetLocationInput,
    GetOrderInput,
    GetRefundInput,
    InventoryCounts,
    Invoice,
    InvoicePage,
    ListCatalogObjectsInput,
    ListCustomersInput,
    ListInvoicesInput,
    ListLocationsInput,
    ListRefundsInput,
    Location,
    LocationList,
    Order,
    OrderPage,
    Refund,
    RefundPage,
    RetrieveInventoryCountInput,
    SearchCatalogObjectsInput,
    SearchCustomersInput,
    SearchOrdersInput,
    new_get_catalog_object_step,
    new_get_customer_step,
    new_get_invoice_step,
    new_get_location_step,
    new_get_order_step,
    new_get_refund_step,
    new_list_catalog_objects_step,
    new_list_customers_step,
    new_list_invoices_step,
    new_list_locations_step,
    new_list_refunds_step,
    new_retrieve_inventory_count_step,
    new_search_catalog_objects_step,
    new_search_customers_step,
    new_search_orders_step,
)

CONNECTION_NAME = "square"


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _ListRefundsCompleted(dex.Step[QueryResult[RefundPage]]):
    def get_step_type(self) -> str:
        return "SquareListRefundsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RefundPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListRefundsFlow(dex.Flow[ListRefundsInput]):
    """List one page of Square payment refunds."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListRefundsCompleted()
        self._operation = new_list_refunds_step(
            step_type="SquareListRefunds",
            step_input_type=ListRefundsInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "List one page of Square payment refunds.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareListRefundsPython"

    def get_steps(self) -> dex.StepList[ListRefundsInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetRefundCompleted(dex.Step[QueryResult[Refund]]):
    def get_step_type(self) -> str:
        return "SquareGetRefundCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Refund]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRefundFlow(dex.Flow[GetRefundInput]):
    """Read one Square payment refund."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRefundCompleted()
        self._operation = new_get_refund_step(
            step_type="SquareGetRefund",
            step_input_type=GetRefundInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one Square payment refund.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetRefundPython"

    def get_steps(self) -> dex.StepList[GetRefundInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _ListCustomersCompleted(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "SquareListCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomersFlow(dex.Flow[ListCustomersInput]):
    """List one page of Square customers."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomersCompleted()
        self._operation = new_list_customers_step(
            step_type="SquareListCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "List one page of Square customers.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareListCustomersPython"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _SearchCustomersCompleted(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "SquareSearchCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchCustomersFlow(dex.Flow[SearchCustomersInput]):
    """Search Square customers by email or reference ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchCustomersCompleted()
        self._operation = new_search_customers_step(
            step_type="SquareSearchCustomers",
            step_input_type=SearchCustomersInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Search Square customers by email or reference ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareSearchCustomersPython"

    def get_steps(self) -> dex.StepList[SearchCustomersInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetCustomerCompleted(dex.Step[QueryResult[Customer]]):
    def get_step_type(self) -> str:
        return "SquareGetCustomerCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCustomerFlow(dex.Flow[GetCustomerInput]):
    """Read one Square customer."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCustomerCompleted()
        self._operation = new_get_customer_step(
            step_type="SquareGetCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one Square customer.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetCustomerPython"

    def get_steps(self) -> dex.StepList[GetCustomerInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _SearchOrdersCompleted(dex.Step[QueryResult[OrderPage]]):
    def get_step_type(self) -> str:
        return "SquareSearchOrdersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[OrderPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchOrdersFlow(dex.Flow[SearchOrdersInput]):
    """Search one page of Square orders for a location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchOrdersCompleted()
        self._operation = new_search_orders_step(
            step_type="SquareSearchOrders",
            step_input_type=SearchOrdersInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Search one page of Square orders for a location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareSearchOrdersPython"

    def get_steps(self) -> dex.StepList[SearchOrdersInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetOrderCompleted(dex.Step[QueryResult[Order]]):
    def get_step_type(self) -> str:
        return "SquareGetOrderCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetOrderFlow(dex.Flow[GetOrderInput]):
    """Read one Square order."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetOrderCompleted()
        self._operation = new_get_order_step(
            step_type="SquareGetOrder",
            step_input_type=GetOrderInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one Square order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetOrderPython"

    def get_steps(self) -> dex.StepList[GetOrderInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _ListCatalogObjectsCompleted(dex.Step[QueryResult[CatalogPage]]):
    def get_step_type(self) -> str:
        return "SquareListCatalogObjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CatalogPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCatalogObjectsFlow(dex.Flow[ListCatalogObjectsInput]):
    """List one page of Square catalog items."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCatalogObjectsCompleted()
        self._operation = new_list_catalog_objects_step(
            step_type="SquareListCatalogObjects",
            step_input_type=ListCatalogObjectsInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "List one page of Square catalog items.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareListCatalogObjectsPython"

    def get_steps(self) -> dex.StepList[ListCatalogObjectsInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _SearchCatalogObjectsCompleted(dex.Step[QueryResult[CatalogPage]]):
    def get_step_type(self) -> str:
        return "SquareSearchCatalogObjectsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CatalogPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchCatalogObjectsFlow(dex.Flow[SearchCatalogObjectsInput]):
    """Search Square catalog items by text."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchCatalogObjectsCompleted()
        self._operation = new_search_catalog_objects_step(
            step_type="SquareSearchCatalogObjects",
            step_input_type=SearchCatalogObjectsInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Search Square catalog items by text.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareSearchCatalogObjectsPython"

    def get_steps(self) -> dex.StepList[SearchCatalogObjectsInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetCatalogObjectCompleted(dex.Step[QueryResult[CatalogObject]]):
    def get_step_type(self) -> str:
        return "SquareGetCatalogObjectCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CatalogObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCatalogObjectFlow(dex.Flow[GetCatalogObjectInput]):
    """Read one Square catalog object."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCatalogObjectCompleted()
        self._operation = new_get_catalog_object_step(
            step_type="SquareGetCatalogObject",
            step_input_type=GetCatalogObjectInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one Square catalog object.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetCatalogObjectPython"

    def get_steps(self) -> dex.StepList[GetCatalogObjectInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _RetrieveInventoryCountCompleted(dex.Step[QueryResult[InventoryCounts]]):
    def get_step_type(self) -> str:
        return "SquareRetrieveInventoryCountCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InventoryCounts]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RetrieveInventoryCountFlow(dex.Flow[RetrieveInventoryCountInput]):
    """Read inventory counts for one catalog variation and optional location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RetrieveInventoryCountCompleted()
        self._operation = new_retrieve_inventory_count_step(
            step_type="SquareRetrieveInventoryCount",
            step_input_type=RetrieveInventoryCountInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read inventory counts for one catalog variation and optional location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareRetrieveInventoryCountPython"

    def get_steps(self) -> dex.StepList[RetrieveInventoryCountInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _ListInvoicesCompleted(dex.Step[QueryResult[InvoicePage]]):
    def get_step_type(self) -> str:
        return "SquareListInvoicesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InvoicePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInvoicesFlow(dex.Flow[ListInvoicesInput]):
    """List one page of invoices at a Square location."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInvoicesCompleted()
        self._operation = new_list_invoices_step(
            step_type="SquareListInvoices",
            step_input_type=ListInvoicesInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "List one page of invoices at a Square location.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareListInvoicesPython"

    def get_steps(self) -> dex.StepList[ListInvoicesInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetInvoiceCompleted(dex.Step[QueryResult[Invoice]]):
    def get_step_type(self) -> str:
        return "SquareGetInvoiceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Invoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInvoiceFlow(dex.Flow[GetInvoiceInput]):
    """Read one Square invoice."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInvoiceCompleted()
        self._operation = new_get_invoice_step(
            step_type="SquareGetInvoice",
            step_input_type=GetInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one Square invoice.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetInvoicePython"

    def get_steps(self) -> dex.StepList[GetInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _ListLocationsCompleted(dex.Step[QueryResult[LocationList]]):
    def get_step_type(self) -> str:
        return "SquareListLocationsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[LocationList]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListLocationsFlow(dex.Flow[ListLocationsInput]):
    """List seller locations and their IDs."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListLocationsCompleted()
        self._operation = new_list_locations_step(
            step_type="SquareListLocations",
            step_input_type=ListLocationsInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "List seller locations and their IDs.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareListLocationsPython"

    def get_steps(self) -> dex.StepList[ListLocationsInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _GetLocationCompleted(dex.Step[QueryResult[Location]]):
    def get_step_type(self) -> str:
        return "SquareGetLocationCompleted"

    def execute(self, context: dex.Context, input: QueryResult[Location]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetLocationFlow(dex.Flow[GetLocationInput]):
    """Read one seller location and its details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetLocationCompleted()
        self._operation = new_get_location_step(
            step_type="SquareGetLocation",
            step_input_type=GetLocationInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Read one seller location and its details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareGetLocationPython"

    def get_steps(self) -> dex.StepList[GetLocationInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
