# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Wave customer, invoice, and product Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.wave import (
    ApproveInvoiceInput,
    ArchiveProductInput,
    Connection,
    CreateCustomerInput,
    CreateInvoiceInput,
    CreateProductInput,
    CustomerPage,
    CustomerProfile,
    DeleteCustomerInput,
    DeletedCustomer,
    DeletedInvoice,
    DeleteInvoiceInput,
    GetInvoiceInput,
    GetProductInput,
    InvoicePage,
    InvoiceProfile,
    ListCustomersInput,
    ListInvoicesInput,
    ListProductsInput,
    ProductPage,
    ProductProfile,
    SendInvoiceInput,
    SentInvoice,
    UpdateCustomerInput,
    UpdateInvoiceInput,
    UpdateProductInput,
    new_approve_invoice_step,
    new_archive_product_step,
    new_create_customer_step,
    new_create_invoice_step,
    new_create_product_step,
    new_delete_customer_step,
    new_delete_invoice_step,
    new_get_invoice_step,
    new_get_product_step,
    new_list_customers_step,
    new_list_invoices_step,
    new_list_products_step,
    new_send_invoice_step,
    new_update_customer_step,
    new_update_invoice_step,
    new_update_product_step,
)

CONNECTION_NAME = "wave"


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the listed result."
class _ListCustomersCompleted(dex.Step[QueryResult[CustomerPage]]):
    def get_step_type(self) -> str:
        return "WaveListCustomersCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListCustomersFlow(dex.Flow[ListCustomersInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListCustomersCompleted()
        self._operation = new_list_customers_step(
            step_type="WaveListCustomers",
            step_input_type=ListCustomersInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveListCustomersPython"

    def get_steps(self) -> dex.StepList[ListCustomersInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the created result."
class _CreateCustomerCompleted(dex.Step[MutationResult[CustomerProfile]]):
    def get_step_type(self) -> str:
        return "WaveCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="WaveCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the updated result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[CustomerProfile]]):
    def get_step_type(self) -> str:
        return "WaveUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="WaveUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the deleted result."
class _DeleteCustomerCompleted(dex.Step[MutationResult[DeletedCustomer]]):
    def get_step_type(self) -> str:
        return "WaveDeleteCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedCustomer]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomerFlow(dex.Flow[DeleteCustomerInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomerCompleted()
        self._operation = new_delete_customer_step(
            step_type="WaveDeleteCustomer",
            step_input_type=DeleteCustomerInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveDeleteCustomerPython"

    def get_steps(self) -> dex.StepList[DeleteCustomerInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the listed result."
class _ListProductsCompleted(dex.Step[QueryResult[ProductPage]]):
    def get_step_type(self) -> str:
        return "WaveListProductsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListProductsFlow(dex.Flow[ListProductsInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListProductsCompleted()
        self._operation = new_list_products_step(
            step_type="WaveListProducts",
            step_input_type=ListProductsInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveListProductsPython"

    def get_steps(self) -> dex.StepList[ListProductsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the found result."
class _GetProductCompleted(dex.Step[QueryResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "WaveGetProductCompleted"

    def execute(self, context: dex.Context, input: QueryResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetProductFlow(dex.Flow[GetProductInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetProductCompleted()
        self._operation = new_get_product_step(
            step_type="WaveGetProduct",
            step_input_type=GetProductInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveGetProductPython"

    def get_steps(self) -> dex.StepList[GetProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the created result."
class _CreateProductCompleted(dex.Step[MutationResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "WaveCreateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateProductFlow(dex.Flow[CreateProductInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateProductCompleted()
        self._operation = new_create_product_step(
            step_type="WaveCreateProduct",
            step_input_type=CreateProductInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveCreateProductPython"

    def get_steps(self) -> dex.StepList[CreateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the updated result."
class _UpdateProductCompleted(dex.Step[MutationResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "WaveUpdateProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateProductFlow(dex.Flow[UpdateProductInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateProductCompleted()
        self._operation = new_update_product_step(
            step_type="WaveUpdateProduct",
            step_input_type=UpdateProductInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveUpdateProductPython"

    def get_steps(self) -> dex.StepList[UpdateProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the archived result."
class _ArchiveProductCompleted(dex.Step[MutationResult[ProductProfile]]):
    def get_step_type(self) -> str:
        return "WaveArchiveProductCompleted"

    def execute(self, context: dex.Context, input: MutationResult[ProductProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ArchiveProductFlow(dex.Flow[ArchiveProductInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ArchiveProductCompleted()
        self._operation = new_archive_product_step(
            step_type="WaveArchiveProduct",
            step_input_type=ArchiveProductInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            archived=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveArchiveProductPython"

    def get_steps(self) -> dex.StepList[ArchiveProductInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the listed result."
class _ListInvoicesCompleted(dex.Step[QueryResult[InvoicePage]]):
    def get_step_type(self) -> str:
        return "WaveListInvoicesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InvoicePage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListInvoicesFlow(dex.Flow[ListInvoicesInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListInvoicesCompleted()
        self._operation = new_list_invoices_step(
            step_type="WaveListInvoices",
            step_input_type=ListInvoicesInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveListInvoicesPython"

    def get_steps(self) -> dex.StepList[ListInvoicesInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the found result."
class _GetInvoiceCompleted(dex.Step[QueryResult[InvoiceProfile]]):
    def get_step_type(self) -> str:
        return "WaveGetInvoiceCompleted"

    def execute(self, context: dex.Context, input: QueryResult[InvoiceProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetInvoiceFlow(dex.Flow[GetInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetInvoiceCompleted()
        self._operation = new_get_invoice_step(
            step_type="WaveGetInvoice",
            step_input_type=GetInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveGetInvoicePython"

    def get_steps(self) -> dex.StepList[GetInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the created result."
class _CreateInvoiceCompleted(dex.Step[MutationResult[InvoiceProfile]]):
    def get_step_type(self) -> str:
        return "WaveCreateInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InvoiceProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateInvoiceFlow(dex.Flow[CreateInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateInvoiceCompleted()
        self._operation = new_create_invoice_step(
            step_type="WaveCreateInvoice",
            step_input_type=CreateInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveCreateInvoicePython"

    def get_steps(self) -> dex.StepList[CreateInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the updated result."
class _UpdateInvoiceCompleted(dex.Step[MutationResult[InvoiceProfile]]):
    def get_step_type(self) -> str:
        return "WaveUpdateInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InvoiceProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateInvoiceFlow(dex.Flow[UpdateInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateInvoiceCompleted()
        self._operation = new_update_invoice_step(
            step_type="WaveUpdateInvoice",
            step_input_type=UpdateInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveUpdateInvoicePython"

    def get_steps(self) -> dex.StepList[UpdateInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the approved result."
class _ApproveInvoiceCompleted(dex.Step[MutationResult[InvoiceProfile]]):
    def get_step_type(self) -> str:
        return "WaveApproveInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[InvoiceProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ApproveInvoiceFlow(dex.Flow[ApproveInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ApproveInvoiceCompleted()
        self._operation = new_approve_invoice_step(
            step_type="WaveApproveInvoice",
            step_input_type=ApproveInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            approved=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveApproveInvoicePython"

    def get_steps(self) -> dex.StepList[ApproveInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the deleted result."
class _DeleteInvoiceCompleted(dex.Step[MutationResult[DeletedInvoice]]):
    def get_step_type(self) -> str:
        return "WaveDeleteInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DeletedInvoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteInvoiceFlow(dex.Flow[DeleteInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteInvoiceCompleted()
        self._operation = new_delete_invoice_step(
            step_type="WaveDeleteInvoice",
            step_input_type=DeleteInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveDeleteInvoicePython"

    def get_steps(self) -> dex.StepList[DeleteInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:wave group-label:"Wave"
# dex:explanation text:"Return the sent result."
class _SendInvoiceCompleted(dex.Step[MutationResult[SentInvoice]]):
    def get_step_type(self) -> str:
        return "WaveSendInvoiceCompleted"

    def execute(self, context: dex.Context, input: MutationResult[SentInvoice]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SendInvoiceFlow(dex.Flow[SendInvoiceInput]):
    """Replace the editorial fields of a Wave post."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SendInvoiceCompleted()
        self._operation = new_send_invoice_step(
            step_type="WaveSendInvoice",
            step_input_type=SendInvoiceInput,
            annotations={
                "groupId": "wave",
                "groupLabel": "Wave",
                "explanation": "Replace the editorial fields of a Wave post.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            sent=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "WaveSendInvoicePython"

    def get_steps(self) -> dex.StepList[SendInvoiceInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
