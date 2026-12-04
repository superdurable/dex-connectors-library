# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Inspect the first invoice on a Chargebee page."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.chargebee import (
    Connection,
    GetInvoiceInput,
    InvoicePage,
    InvoiceStatus,
    ListInvoicesInput,
    new_get_invoice_step,
    new_list_invoices_step,
)

CONNECTION_NAME = "chargebee"


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Select the first invoice on the requested page."
class SelectInvoice(dex.Step[QueryResult[InvoicePage]]):
    def get_step_type(self) -> str:
        return "SelectBillingInvoice"

    def execute(self, context: dex.Context, input: QueryResult[InvoicePage]) -> dex.StepDecision:
        if not input.value.invoices:
            return dex.graceful_complete()
        return dex.go_to(dex.StepRef("ReadBillingInvoice"), GetInvoiceInput(input.value.invoices[0].id))


# dex:group group-id:chargebee group-label:"Chargebee"
# dex:explanation text:"Return the selected invoice metadata."
class ReturnInvoice(dex.Step[QueryResult[InvoiceStatus]]):
    def get_step_type(self) -> str:
        return "ReturnBillingInvoice"

    def execute(self, context: dex.Context, input: QueryResult[InvoiceStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class InspectInvoiceFlow(dex.Flow[ListInvoicesInput]):
    """Return the first listed invoice's current metadata; an empty page completes without a result."""

    def __init__(self, connection: Connection) -> None:
        self.select = SelectInvoice()
        self.complete = ReturnInvoice()
        self.page = new_list_invoices_step(
            step_type="ListBillingInvoices",
            step_input_type=ListInvoicesInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Read the requested invoice page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            listed=self.select,
        )
        self.read = new_get_invoice_step(
            step_type="ReadBillingInvoice",
            step_input_type=GetInvoiceInput,
            annotations={
                "groupId": "chargebee",
                "groupLabel": "Chargebee",
                "explanation": "Look up the invoice selected from the page.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda selection: selection,
            found=self.complete,
        )

    def get_flow_type(self) -> str:
        return "PythonChargebeeInspectInvoice"

    def get_steps(self) -> dex.StepList[ListInvoicesInput]:
        return dex.StepList.start_step(self.page).other_steps(self.select, self.read, self.complete)
