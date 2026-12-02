# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Braintree write Flows."""

import dex
from dex_connectors.sdk import MutationResult

from dex_connectors.braintree import (
    Connection,
    CreateCustomerInput,
    CreateDisputeFileEvidenceInput,
    CreateDisputeTextEvidenceInput,
    CustomerProfile,
    DisputeEvidenceProfile,
    DisputeProfile,
    DisputeTextEvidenceProfile,
    GetDisputeInput,
    PaymentMethodProfile,
    UpdateCreditCardBillingAddressInput,
    UpdateCreditCardCardholderNameInput,
    UpdateCreditCardExpirationDateInput,
    VaultPaymentMethodInput,
    new_accept_dispute_step,
    new_create_customer_step,
    new_create_dispute_file_evidence_step,
    new_create_dispute_text_evidence_step,
    new_finalize_dispute_step,
    new_update_credit_card_billing_address_step,
    new_update_credit_card_cardholder_name_step,
    new_update_credit_card_expiration_date_step,
    new_vault_payment_method_step,
)

CONNECTION_NAME = "braintree"


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _AcceptDisputeCompleted(dex.Step[MutationResult[DisputeProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeAcceptDisputeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DisputeProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class AcceptDisputeFlow(dex.Flow[GetDisputeInput]):
    """Accept the liability for an open dispute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _AcceptDisputeCompleted()
        self._operation = new_accept_dispute_step(
            step_type="BraintreeAcceptDispute",
            step_input_type=GetDisputeInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Accept the liability for an open dispute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            accepted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeAcceptDisputePython"

    def get_steps(self) -> dex.StepList[GetDisputeInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _CreateDisputeTextEvidenceCompleted(dex.Step[MutationResult[DisputeTextEvidenceProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeCreateDisputeTextEvidenceCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DisputeTextEvidenceProfile]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDisputeTextEvidenceFlow(dex.Flow[CreateDisputeTextEvidenceInput]):
    """Attach categorized text to an open dispute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDisputeTextEvidenceCompleted()
        self._operation = new_create_dispute_text_evidence_step(
            step_type="BraintreeCreateDisputeTextEvidence",
            step_input_type=CreateDisputeTextEvidenceInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Attach categorized text to an open dispute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeCreateDisputeTextEvidencePython"

    def get_steps(self) -> dex.StepList[CreateDisputeTextEvidenceInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _CreateDisputeFileEvidenceCompleted(dex.Step[MutationResult[DisputeEvidenceProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeCreateDisputeFileEvidenceCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[DisputeEvidenceProfile]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateDisputeFileEvidenceFlow(dex.Flow[CreateDisputeFileEvidenceInput]):
    """Upload a verified evidence file to an open dispute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateDisputeFileEvidenceCompleted()
        self._operation = new_create_dispute_file_evidence_step(
            step_type="BraintreeCreateDisputeFileEvidence",
            step_input_type=CreateDisputeFileEvidenceInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Upload a verified evidence file to an open dispute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeCreateDisputeFileEvidencePython"

    def get_steps(self) -> dex.StepList[CreateDisputeFileEvidenceInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _FinalizeDisputeCompleted(dex.Step[MutationResult[DisputeProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeFinalizeDisputeCompleted"

    def execute(self, context: dex.Context, input: MutationResult[DisputeProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class FinalizeDisputeFlow(dex.Flow[GetDisputeInput]):
    """Submit the collected evidence for an open dispute."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _FinalizeDisputeCompleted()
        self._operation = new_finalize_dispute_step(
            step_type="BraintreeFinalizeDispute",
            step_input_type=GetDisputeInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Submit the collected evidence for an open dispute.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            finalized=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeFinalizeDisputePython"

    def get_steps(self) -> dex.StepList[GetDisputeInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _VaultPaymentMethodCompleted(dex.Step[MutationResult[PaymentMethodProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeVaultPaymentMethodCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentMethodProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class VaultPaymentMethodFlow(dex.Flow[VaultPaymentMethodInput]):
    """Save a single-use payment method in the vault."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _VaultPaymentMethodCompleted()
        self._operation = new_vault_payment_method_step(
            step_type="BraintreeVaultPaymentMethod",
            step_input_type=VaultPaymentMethodInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Save a single-use payment method in the vault.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            vaulted=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeVaultPaymentMethodPython"

    def get_steps(self) -> dex.StepList[VaultPaymentMethodInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _UpdateCreditCardCardholderNameCompleted(dex.Step[MutationResult[PaymentMethodProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeUpdateCreditCardCardholderNameCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentMethodProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCreditCardCardholderNameFlow(dex.Flow[UpdateCreditCardCardholderNameInput]):
    """Replace the vaulted cardholder's name."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCreditCardCardholderNameCompleted()
        self._operation = new_update_credit_card_cardholder_name_step(
            step_type="BraintreeUpdateCreditCardCardholderName",
            step_input_type=UpdateCreditCardCardholderNameInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Replace the vaulted cardholder's name.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeUpdateCreditCardCardholderNamePython"

    def get_steps(self) -> dex.StepList[UpdateCreditCardCardholderNameInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _UpdateCreditCardExpirationDateCompleted(dex.Step[MutationResult[PaymentMethodProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeUpdateCreditCardExpirationDateCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentMethodProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCreditCardExpirationDateFlow(dex.Flow[UpdateCreditCardExpirationDateInput]):
    """Replace the expiration date of a vaulted card."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCreditCardExpirationDateCompleted()
        self._operation = new_update_credit_card_expiration_date_step(
            step_type="BraintreeUpdateCreditCardExpirationDate",
            step_input_type=UpdateCreditCardExpirationDateInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Replace the expiration date of a vaulted card.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeUpdateCreditCardExpirationDatePython"

    def get_steps(self) -> dex.StepList[UpdateCreditCardExpirationDateInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _UpdateCreditCardBillingAddressCompleted(dex.Step[MutationResult[PaymentMethodProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeUpdateCreditCardBillingAddressCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentMethodProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateCreditCardBillingAddressFlow(dex.Flow[UpdateCreditCardBillingAddressInput]):
    """Replace the billing address of a vaulted card."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateCreditCardBillingAddressCompleted()
        self._operation = new_update_credit_card_billing_address_step(
            step_type="BraintreeUpdateCreditCardBillingAddress",
            step_input_type=UpdateCreditCardBillingAddressInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Replace the billing address of a vaulted card.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            updated=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeUpdateCreditCardBillingAddressPython"

    def get_steps(self) -> dex.StepList[UpdateCreditCardBillingAddressInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:braintree group-label:"Braintree"
# dex:explanation text:"Return the successful result."
class _CreateCustomerCompleted(dex.Step[MutationResult[CustomerProfile]]):
    def get_step_type(self) -> str:
        return "BraintreeCreateCustomerCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CustomerProfile]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreateCustomerFlow(dex.Flow[CreateCustomerInput]):
    """Create a customer profile."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreateCustomerCompleted()
        self._operation = new_create_customer_step(
            step_type="BraintreeCreateCustomer",
            step_input_type=CreateCustomerInput,
            annotations={
                "groupId": "braintree",
                "groupLabel": "Braintree",
                "explanation": "Create a customer profile.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda value: value,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow identity."""
        return "BraintreeCreateCustomerPython"

    def get_steps(self) -> dex.StepList[CreateCustomerInput]:
        """Register the Braintree operation and completion Steps."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
