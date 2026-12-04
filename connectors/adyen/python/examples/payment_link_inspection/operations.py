# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Runnable Adyen read and write Flows."""

import dex
from dex_connectors.sdk import MutationResult, QueryResult

from dex_connectors.adyen import (
    CardBrands,
    Connection,
    CreatedPaymentLink,
    CreatePaymentLinkInput,
    ExpirePaymentLinkInput,
    ListPaymentMethodsInput,
    LookupCardBrandsByBINInput,
    PaymentLinkStatus,
    PaymentMethodPage,
    PaymentModificationInput,
    PaymentModificationReceipt,
    PaymentReferenceModificationInput,
    new_cancel_payment_step,
    new_capture_payment_step,
    new_create_payment_link_step,
    new_expire_payment_link_step,
    new_list_payment_methods_step,
    new_lookup_card_brands_by_bin_step,
    new_refund_payment_step,
    new_reverse_payment_step,
    new_update_authorised_amount_step,
)

CONNECTION_NAME = "adyen"


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the found result."
class _LookupCardBrandsByBINCompleted(dex.Step[QueryResult[CardBrands]]):
    def get_step_type(self) -> str:
        return "AdyenLookupCardBrandsByBINCompleted"

    def execute(self, context: dex.Context, input: QueryResult[CardBrands]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class LookupCardBrandsByBINFlow(dex.Flow[LookupCardBrandsByBINInput]):
    """Look up the supported schemes for a six-digit issuer BIN."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _LookupCardBrandsByBINCompleted()
        self._operation = new_lookup_card_brands_by_bin_step(
            step_type="AdyenLookupCardBrandsByBIN",
            step_input_type=LookupCardBrandsByBINInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Look up the supported schemes for a six-digit issuer BIN.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            found=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenLookupCardBrandsByBINPython"

    def get_steps(self) -> dex.StepList[LookupCardBrandsByBINInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the received result."
class _CapturePaymentCompleted(dex.Step[MutationResult[PaymentModificationReceipt]]):
    def get_step_type(self) -> str:
        return "AdyenCapturePaymentCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentModificationReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CapturePaymentFlow(dex.Flow[PaymentModificationInput]):
    """Request capture of an authorized payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CapturePaymentCompleted()
        self._operation = new_capture_payment_step(
            step_type="AdyenCapturePayment",
            step_input_type=PaymentModificationInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Request capture of an authorized payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            received=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenCapturePaymentPython"

    def get_steps(self) -> dex.StepList[PaymentModificationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the received result."
class _CancelPaymentCompleted(dex.Step[MutationResult[PaymentModificationReceipt]]):
    def get_step_type(self) -> str:
        return "AdyenCancelPaymentCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentModificationReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CancelPaymentFlow(dex.Flow[PaymentReferenceModificationInput]):
    """Request cancellation of an authorized payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CancelPaymentCompleted()
        self._operation = new_cancel_payment_step(
            step_type="AdyenCancelPayment",
            step_input_type=PaymentReferenceModificationInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Request cancellation of an authorized payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            received=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenCancelPaymentPython"

    def get_steps(self) -> dex.StepList[PaymentReferenceModificationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the received result."
class _RefundPaymentCompleted(dex.Step[MutationResult[PaymentModificationReceipt]]):
    def get_step_type(self) -> str:
        return "AdyenRefundPaymentCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentModificationReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class RefundPaymentFlow(dex.Flow[PaymentModificationInput]):
    """Request a refund for a captured payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _RefundPaymentCompleted()
        self._operation = new_refund_payment_step(
            step_type="AdyenRefundPayment",
            step_input_type=PaymentModificationInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Request a refund for a captured payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            received=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenRefundPaymentPython"

    def get_steps(self) -> dex.StepList[PaymentModificationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the received result."
class _ReversePaymentCompleted(dex.Step[MutationResult[PaymentModificationReceipt]]):
    def get_step_type(self) -> str:
        return "AdyenReversePaymentCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentModificationReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ReversePaymentFlow(dex.Flow[PaymentReferenceModificationInput]):
    """Request reversal of a payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ReversePaymentCompleted()
        self._operation = new_reverse_payment_step(
            step_type="AdyenReversePayment",
            step_input_type=PaymentReferenceModificationInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Request reversal of a payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            received=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenReversePaymentPython"

    def get_steps(self) -> dex.StepList[PaymentReferenceModificationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the received result."
class _UpdateAuthorisedAmountCompleted(dex.Step[MutationResult[PaymentModificationReceipt]]):
    def get_step_type(self) -> str:
        return "AdyenUpdateAuthorisedAmountCompleted"

    def execute(
        self, context: dex.Context, input: MutationResult[PaymentModificationReceipt]
    ) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class UpdateAuthorisedAmountFlow(dex.Flow[PaymentModificationInput]):
    """Set the new amount of an authorized payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _UpdateAuthorisedAmountCompleted()
        self._operation = new_update_authorised_amount_step(
            step_type="AdyenUpdateAuthorisedAmount",
            step_input_type=PaymentModificationInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Set the new amount of an authorized payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            received=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenUpdateAuthorisedAmountPython"

    def get_steps(self) -> dex.StepList[PaymentModificationInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the listed result."
class _ListPaymentMethodsCompleted(dex.Step[QueryResult[PaymentMethodPage]]):
    def get_step_type(self) -> str:
        return "AdyenListPaymentMethodsCompleted"

    def execute(self, context: dex.Context, input: QueryResult[PaymentMethodPage]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ListPaymentMethodsFlow(dex.Flow[ListPaymentMethodsInput]):
    """List the methods available for a proposed payment."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ListPaymentMethodsCompleted()
        self._operation = new_list_payment_methods_step(
            step_type="AdyenListPaymentMethods",
            step_input_type=ListPaymentMethodsInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "List the methods available for a proposed payment.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            listed=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenListPaymentMethodsPython"

    def get_steps(self) -> dex.StepList[ListPaymentMethodsInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the created result."
class _CreatePaymentLinkCompleted(dex.Step[MutationResult[CreatedPaymentLink]]):
    def get_step_type(self) -> str:
        return "AdyenCreatePaymentLinkCompleted"

    def execute(self, context: dex.Context, input: MutationResult[CreatedPaymentLink]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class CreatePaymentLinkFlow(dex.Flow[CreatePaymentLinkInput]):
    """Create a hosted Adyen payment link."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _CreatePaymentLinkCompleted()
        self._operation = new_create_payment_link_step(
            step_type="AdyenCreatePaymentLink",
            step_input_type=CreatePaymentLinkInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Create a hosted Adyen payment link.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            created=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenCreatePaymentLinkPython"

    def get_steps(self) -> dex.StepList[CreatePaymentLinkInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)


# dex:group group-id:adyen group-label:"Adyen"
# dex:explanation text:"Return the expired result."
class _ExpirePaymentLinkCompleted(dex.Step[MutationResult[PaymentLinkStatus]]):
    def get_step_type(self) -> str:
        return "AdyenExpirePaymentLinkCompleted"

    def execute(self, context: dex.Context, input: MutationResult[PaymentLinkStatus]) -> dex.StepDecision:
        return dex.graceful_complete(input.value)


class ExpirePaymentLinkFlow(dex.Flow[ExpirePaymentLinkInput]):
    """Set an existing payment link to expired."""

    def __init__(self, connection: Connection) -> None:
        """Bind the named provider connection."""
        self._completed = _ExpirePaymentLinkCompleted()
        self._operation = new_expire_payment_link_step(
            step_type="AdyenExpirePaymentLink",
            step_input_type=ExpirePaymentLinkInput,
            annotations={
                "groupId": "adyen",
                "groupLabel": "Adyen",
                "explanation": "Set an existing payment link to expired.",
            },
            connection=connection,
            connection_name=CONNECTION_NAME,
            map_to_operation_input=lambda input: input,
            expired=self._completed,
        )

    def get_flow_type(self) -> str:
        """Return the stable example Flow type."""
        return "AdyenExpirePaymentLinkPython"

    def get_steps(self) -> dex.StepList[ExpirePaymentLinkInput]:
        """Run the operation and return its result."""
        return dex.StepList.start_step(self._operation).other_steps(self._completed)
