# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Braintree write Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.braintree import (
    CaptureTransactionInput,
    ChargePaymentMethodInput,
    Connection,
    CustomerDeleteResult,
    CustomerProfile,
    DeleteDisputeEvidenceInput,
    DisputeEvidenceDeleteResult,
    GetCustomerInput,
    GetPaymentMethodInput,
    GetTransactionInput,
    PaymentMethodDeleteResult,
    RefundProfile,
    RefundTransactionInput,
    TransactionProfile,
    UpdateCustomerInput,
    new_capture_transaction_step,
    new_charge_payment_method_step,
    new_delete_customer_step,
    new_delete_dispute_evidence_step,
    new_delete_payment_method_from_vault_step,
    new_refund_transaction_step,
    new_update_customer_step,
    new_void_transaction_step,
)

CONNECTION_NAME = "braintree"


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _DeleteDisputeEvidenceCompleted(dex.Step[MutationResult[DisputeEvidenceDeleteResult]]):
    def get_step_type(self) -> str:
        return "BraintreeDeleteDisputeEvidenceCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DisputeEvidenceDeleteResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteDisputeEvidenceFlow(dex.Flow[DeleteDisputeEvidenceInput]):
    """Remove evidence from an open dispute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteDisputeEvidenceCompleted()
        self._operation = new_delete_dispute_evidence_step(
            step_type="BraintreeDeleteDisputeEvidence",
            step_input_type=DeleteDisputeEvidenceInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Remove evidence from an open dispute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeDeleteDisputeEvidencePython"

    def get_steps(self) -> dex.StepList[DeleteDisputeEvidenceInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _ChargePaymentMethodCompleted(dex.Step[MutationResult[TransactionProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeChargePaymentMethodCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ChargePaymentMethodFlow(dex.Flow[ChargePaymentMethodInput]):
    """Charge a payment method with provider deduplication."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ChargePaymentMethodCompleted()
        self._operation = new_charge_payment_method_step(
            step_type="BraintreeChargePaymentMethod",
            step_input_type=ChargePaymentMethodInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Charge a payment method with provider deduplication.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            charged=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeChargePaymentMethodPython"

    def get_steps(self) -> dex.StepList[ChargePaymentMethodInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _CaptureTransactionCompleted(dex.Step[MutationResult[TransactionProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeCaptureTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CaptureTransactionFlow(dex.Flow[CaptureTransactionInput]):
    """Capture an authorized transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CaptureTransactionCompleted()
        self._operation = new_capture_transaction_step(
            step_type="BraintreeCaptureTransaction",
            step_input_type=CaptureTransactionInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Capture an authorized transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            captured=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeCaptureTransactionPython"

    def get_steps(self) -> dex.StepList[CaptureTransactionInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _VoidTransactionCompleted(dex.Step[MutationResult[TransactionProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeVoidTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[TransactionProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class VoidTransactionFlow(dex.Flow[GetTransactionInput]):
    """Void an unsettled transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _VoidTransactionCompleted()
        self._operation = new_void_transaction_step(
            step_type="BraintreeVoidTransaction",
            step_input_type=GetTransactionInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Void an unsettled transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            voided=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeVoidTransactionPython"

    def get_steps(self) -> dex.StepList[GetTransactionInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _RefundTransactionCompleted(dex.Step[MutationResult[RefundProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeRefundTransactionCompleted"

    def execute(self, context: dex.Context, input: MutationResult[RefundProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RefundTransactionFlow(dex.Flow[RefundTransactionInput]):
    """Refund a settled transaction."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RefundTransactionCompleted()
        self._operation = new_refund_transaction_step(
            step_type="BraintreeRefundTransaction",
            step_input_type=RefundTransactionInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Refund a settled transaction.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            refunded=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeRefundTransactionPython"

    def get_steps(self) -> dex.StepList[RefundTransactionInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _DeletePaymentMethodFromVaultCompleted(dex.Step[MutationResult[PaymentMethodDeleteResult]]):
    def get_step_type(self) -> str:
        return "BraintreeDeletePaymentMethodFromVaultCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentMethodDeleteResult]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeletePaymentMethodFromVaultFlow(dex.Flow[GetPaymentMethodInput]):
    """Delete a multi-use payment method from the vault."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeletePaymentMethodFromVaultCompleted()
        self._operation = new_delete_payment_method_from_vault_step(
            step_type="BraintreeDeletePaymentMethodFromVault",
            step_input_type=GetPaymentMethodInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Delete a multi-use payment method from the vault.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeDeletePaymentMethodFromVaultPython"

    def get_steps(self) -> dex.StepList[GetPaymentMethodInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _UpdateCustomerCompleted(dex.Step[MutationResult[CustomerProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeUpdateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCustomerFlow(dex.Flow[UpdateCustomerInput]):
    """Replace a customer's selected contact details."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCustomerCompleted()
        self._operation = new_update_customer_step(
            step_type="BraintreeUpdateCustomer",
            step_input_type=UpdateCustomerInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Replace a customer's selected contact details.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeUpdateCustomerPython"

    def get_steps(self) -> dex.StepList[UpdateCustomerInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _DeleteCustomerCompleted(dex.Step[MutationResult[CustomerDeleteResult]]):
    def get_step_type(self) -> str:
        return "BraintreeDeleteCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerDeleteResult]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class DeleteCustomerFlow(dex.Flow[GetCustomerInput]):
    """Delete a customer without vaulted payment methods."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _DeleteCustomerCompleted()
        self._operation = new_delete_customer_step(
            step_type="BraintreeDeleteCustomer",
            step_input_type=GetCustomerInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Delete a customer without vaulted payment methods.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            deleted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeDeleteCustomerPython"

    def get_steps(self) -> dex.StepList[GetCustomerInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
