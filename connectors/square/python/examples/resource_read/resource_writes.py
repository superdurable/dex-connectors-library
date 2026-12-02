# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Square customer, order, catalog, inventory, and invoice writes."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.square import (
    CancelInvoiceInput,
    CatalogObject,
    Connection,
    CreateCustomerInput,
    CreateInvoiceInput,
    CreateOrderInput,
    Customer,
    DeleteCatalogObjectInput,
    DeleteCustomerInput,
    DeletedCatalogObjects,
    DeletedCustomer,
    DeletedInvoice,
    DeleteInvoiceInput,
    InventoryCounts,
    Invoice,
    Order,
    PublishInvoiceInput,
    SetInventoryPhysicalCountInput,
    UpdateCustomerInput,
    UpdateInvoiceInput,
    UpdateOrderInput,
    UpsertCatalogObjectInput,
    new_cancel_invoice_step,
    new_create_customer_step,
    new_create_invoice_step,
    new_create_order_step,
    new_delete_catalog_object_step,
    new_delete_customer_step,
    new_delete_invoice_step,
    new_publish_invoice_step,
    new_set_inventory_physical_count_step,
    new_update_customer_step,
    new_update_invoice_step,
    new_update_order_step,
    new_upsert_catalog_object_step,
)

CONNECTION_NAME = "square"


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CreateCustomerCompleted(dex.Step[MutationResult[Customer]]):
    def get_step_type(self) -> str:
        return "SquareCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Create a Square customer with a stable idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="SquareCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Create a Square customer with a stable idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[Customer]]):
    def get_step_type(self) -> str:
        return "SquareUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Customer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Update a Square customer profile with absolute field values."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="SquareUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Update a Square customer profile with absolute field values.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _DeleteCustomerCompleted(dex.Step[MutationResult[DeletedCustomer]]):
    def get_step_type(self) -> str:
        return "SquareDeleteCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomerFlow(dex.Flow[DeleteCustomerInput]):
    """Delete a Square customer profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomerCompleted()
        self._operation = new_delete_customer_step(
            step_type="SquareDeleteCustomer",
            step_input_type=DeleteCustomerInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Delete a Square customer profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareDeleteCustomerPython"

    def get_steps(self) -> dex.StepList[DeleteCustomerInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CreateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "SquareCreateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateOrderFlow(dex.Flow[CreateOrderInput]):
    """Create a Square order with a stable idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateOrderCompleted()
        self._operation = new_create_order_step(
            step_type="SquareCreateOrder",
            step_input_type=CreateOrderInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Create a Square order with a stable idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCreateOrderPython"

    def get_steps(self) -> dex.StepList[CreateOrderInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _UpdateOrderCompleted(dex.Step[MutationResult[Order]]):
    def get_step_type(self) -> str:
        return "SquareUpdateOrderCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Order]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateOrderFlow(dex.Flow[UpdateOrderInput]):
    """Update an open Square order."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateOrderCompleted()
        self._operation = new_update_order_step(
            step_type="SquareUpdateOrder",
            step_input_type=UpdateOrderInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Update an open Square order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareUpdateOrderPython"

    def get_steps(self) -> dex.StepList[UpdateOrderInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _UpsertCatalogObjectCompleted(dex.Step[MutationResult[CatalogObject]]):
    def get_step_type(self) -> str:
        return "SquareUpsertCatalogObjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CatalogObject]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpsertCatalogObjectFlow(dex.Flow[UpsertCatalogObjectInput]):
    """Create or fully replace one Square catalog item."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpsertCatalogObjectCompleted()
        self._operation = new_upsert_catalog_object_step(
            step_type="SquareUpsertCatalogObject",
            step_input_type=UpsertCatalogObjectInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Create or fully replace one Square catalog item.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            upserted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareUpsertCatalogObjectPython"

    def get_steps(self) -> dex.StepList[UpsertCatalogObjectInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _DeleteCatalogObjectCompleted(dex.Step[MutationResult[DeletedCatalogObjects]]):
    def get_step_type(self) -> str:
        return "SquareDeleteCatalogObjectCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCatalogObjects]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCatalogObjectFlow(dex.Flow[DeleteCatalogObjectInput]):
    """Delete one Square catalog item and its dependent variations."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCatalogObjectCompleted()
        self._operation = new_delete_catalog_object_step(
            step_type="SquareDeleteCatalogObject",
            step_input_type=DeleteCatalogObjectInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Delete one Square catalog item and its dependent variations.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareDeleteCatalogObjectPython"

    def get_steps(self) -> dex.StepList[DeleteCatalogObjectInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CreateInvoiceCompleted(dex.Step[MutationResult[Invoice]]):
    def get_step_type(self) -> str:
        return "SquareCreateInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Invoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInvoiceFlow(dex.Flow[CreateInvoiceInput]):
    """Create a draft email invoice for an open order."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateInvoiceCompleted()
        self._operation = new_create_invoice_step(
            step_type="SquareCreateInvoice",
            step_input_type=CreateInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Create a draft email invoice for an open order.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCreateInvoicePython"

    def get_steps(self) -> dex.StepList[CreateInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _UpdateInvoiceCompleted(dex.Step[MutationResult[Invoice]]):
    def get_step_type(self) -> str:
        return "SquareUpdateInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Invoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInvoiceFlow(dex.Flow[UpdateInvoiceInput]):
    """Update the description of a Square invoice by version."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateInvoiceCompleted()
        self._operation = new_update_invoice_step(
            step_type="SquareUpdateInvoice",
            step_input_type=UpdateInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Update the description of a Square invoice by version.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareUpdateInvoicePython"

    def get_steps(self) -> dex.StepList[UpdateInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _PublishInvoiceCompleted(dex.Step[MutationResult[Invoice]]):
    def get_step_type(self) -> str:
        return "SquarePublishInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Invoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class PublishInvoiceFlow(dex.Flow[PublishInvoiceInput]):
    """Publish a draft Square invoice using a stable idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _PublishInvoiceCompleted()
        self._operation = new_publish_invoice_step(
            step_type="SquarePublishInvoice",
            step_input_type=PublishInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Publish a draft Square invoice using a stable idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            published=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquarePublishInvoicePython"

    def get_steps(self) -> dex.StepList[PublishInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _CancelInvoiceCompleted(dex.Step[MutationResult[Invoice]]):
    def get_step_type(self) -> str:
        return "SquareCancelInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[Invoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelInvoiceFlow(dex.Flow[CancelInvoiceInput]):
    """Cancel a published Square invoice."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelInvoiceCompleted()
        self._operation = new_cancel_invoice_step(
            step_type="SquareCancelInvoice",
            step_input_type=CancelInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Cancel a published Square invoice.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            canceled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareCancelInvoicePython"

    def get_steps(self) -> dex.StepList[CancelInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _DeleteInvoiceCompleted(dex.Step[MutationResult[DeletedInvoice]]):
    def get_step_type(self) -> str:
        return "SquareDeleteInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInvoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInvoiceFlow(dex.Flow[DeleteInvoiceInput]):
    """Delete a draft Square invoice."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteInvoiceCompleted()
        self._operation = new_delete_invoice_step(
            step_type="SquareDeleteInvoice",
            step_input_type=DeleteInvoiceInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Delete a draft Square invoice.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareDeleteInvoicePython"

    def get_steps(self) -> dex.StepList[DeleteInvoiceInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:square group-label:"Square"
# dex:explanation text:"Return the successful result."
class _SetInventoryPhysicalCountCompleted(dex.Step[MutationResult[InventoryCounts]]):
    def get_step_type(self) -> str:
        return "SquareSetInventoryPhysicalCountCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InventoryCounts]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SetInventoryPhysicalCountFlow(dex.Flow[SetInventoryPhysicalCountInput]):
    """Reconcile one variation's physical count with a UUID idempotency key."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SetInventoryPhysicalCountCompleted()
        self._operation = new_set_inventory_physical_count_step(
            step_type="SquareSetInventoryPhysicalCount",
            step_input_type=SetInventoryPhysicalCountInput,
            annotations={
                "groupId": "square",
                "groupLabel": "Square",
                "explanation": "Reconcile one variation's physical count with a UUID idempotency key.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            reconciled=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "SquareSetInventoryPhysicalCountPython"

    def get_steps(self) -> dex.StepList[SetInventoryPhysicalCountInput]:
        """Register the Square operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
