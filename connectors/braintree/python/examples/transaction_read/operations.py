# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Braintree metadata Flows."""

import dex
from dex_connectors.sdk import QueryResult

from dex_connectors.braintree import (
    Connection,
    CustomerProfile,
    DisputeProfile,
    DisputesPage,
    GetCustomerInput,
    GetDisputeInput,
    GetPaymentMethodInput,
    GetRefundInput,
    PaymentMethodProfile,
    RefundProfile,
    SearchDisputesInput,
    SearchTransactionsInput,
    TransactionsPage,
    new_get_customer_step,
    new_get_dispute_step,
    new_get_payment_method_step,
    new_get_refund_step,
    new_search_disputes_step,
    new_search_transactions_step,
)

CONNECTION_NAME = "braintree"


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _GetDisputeCompleted(dex.Step[QueryResult[DisputeProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeGetDisputeCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DisputeProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetDisputeFlow(dex.Flow[GetDisputeInput]):
    """Read one dispute and its evidence."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetDisputeCompleted()
        self._operation = new_get_dispute_step(
            step_type="BraintreeGetDispute",
            step_input_type=GetDisputeInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Read one dispute and its evidence.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeGetDisputePython"

    def get_steps(self) -> dex.StepList[GetDisputeInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _SearchDisputesCompleted(dex.Step[QueryResult[DisputesPage]]):
    def get_step_type(self) -> str:
        return "BraintreeSearchDisputesCompleted"

    def execute(self, context: dex.Context, input: QueryResult[DisputesPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchDisputesFlow(dex.Flow[SearchDisputesInput]):
    """Search disputes by ID or status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchDisputesCompleted()
        self._operation = new_search_disputes_step(
            step_type="BraintreeSearchDisputes",
            step_input_type=SearchDisputesInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Search disputes by ID or status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeSearchDisputesPython"

    def get_steps(self) -> dex.StepList[SearchDisputesInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _SearchTransactionsCompleted(dex.Step[QueryResult[TransactionsPage]]):
    def get_step_type(self) -> str:
        return "BraintreeSearchTransactionsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[TransactionsPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class SearchTransactionsFlow(dex.Flow[SearchTransactionsInput]):
    """Search transactions by ID or order ID."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _SearchTransactionsCompleted()
        self._operation = new_search_transactions_step(
            step_type="BraintreeSearchTransactions",
            step_input_type=SearchTransactionsInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Search transactions by ID or order ID.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            searched=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeSearchTransactionsPython"

    def get_steps(self) -> dex.StepList[SearchTransactionsInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _GetCustomerCompleted(dex.Step[QueryResult[CustomerProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeGetCustomerCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CustomerProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetCustomerFlow(dex.Flow[GetCustomerInput]):
    """Read a Braintree customer ID, name, and email."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetCustomerCompleted()
        self._operation = new_get_customer_step(
            step_type="BraintreeGetCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Read a Braintree customer ID, name, and email.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeGetCustomerPython"

    def get_steps(self) -> dex.StepList[GetCustomerInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _GetPaymentMethodCompleted(dex.Step[QueryResult[PaymentMethodProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeGetPaymentMethodCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaymentMethodProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetPaymentMethodFlow(dex.Flow[GetPaymentMethodInput]):
    """Read a Braintree payment method ID and usage."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetPaymentMethodCompleted()
        self._operation = new_get_payment_method_step(
            step_type="BraintreeGetPaymentMethod",
            step_input_type=GetPaymentMethodInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Read a Braintree payment method ID and usage.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeGetPaymentMethodPython"

    def get_steps(self) -> dex.StepList[GetPaymentMethodInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _GetRefundCompleted(dex.Step[QueryResult[RefundProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeGetRefundCompleted"

    def execute(self, context: dex.Context, input: QueryResult[RefundProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class GetRefundFlow(dex.Flow[GetRefundInput]):
    """Read a Braintree refund ID and status."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _GetRefundCompleted()
        self._operation = new_get_refund_step(
            step_type="BraintreeGetRefund",
            step_input_type=GetRefundInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Read a Braintree refund ID and status.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeGetRefundPython"

    def get_steps(self) -> dex.StepList[GetRefundInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
