# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import AvailablePaymentMethod, CardBrand, CardBrands, CreatePaymentLinkInput, CreatedPaymentLink, ExpirePaymentLinkInput, GetPaymentLinkInput, ListPaymentMethodsInput, LookupCardBrandsByBINInput, PaymentLinkStatus, PaymentMethodPage, PaymentModificationInput, PaymentModificationReceipt, PaymentReferenceModificationInput
from .definitions import CONNECTOR_ID, CANCEL_PAYMENT_DEFINITION, CAPTURE_PAYMENT_DEFINITION, CREATED, CREATE_PAYMENT_LINK_DEFINITION, DEFECT, EXPIRED, EXPIRE_PAYMENT_LINK_DEFINITION, FOUND, GET_PAYMENT_LINK_DEFINITION, INVALID_RESPONSE, LISTED, LIST_PAYMENT_METHODS_DEFINITION, LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION, NOT_FOUND, PROVIDER_REJECTED, RECEIVED, REFUND_PAYMENT_DEFINITION, REVERSE_PAYMENT_DEFINITION, UPDATE_AUTHORISED_AMOUNT_DEFINITION

def get_payment_link_found(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payment_link_found, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_not_found(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payment_link_not_found, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_provider_rejected(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payment_link_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_invalid_response(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payment_link_invalid_response, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_defect(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payment_link_defect, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_payment_link_retry, '__module__', "dex_connectors.adyen.adyenmock")

def get_payment_link_found_default() -> Case[PaymentLinkStatus]:
    return Case.branch_result(FOUND, PaymentLinkStatus(id='PL50C5F751CED39G71', status='completed', currency_code='EUR'))

setattr(get_payment_link_found_default, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_found(value: CardBrands, failure: Failure | None = None) -> Case[CardBrands]:
    return Case.branch_result(FOUND, value, failure)

setattr(lookup_card_brands_by_bin_found, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_provider_rejected(value: CardBrands, failure: Failure | None = None) -> Case[CardBrands]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(lookup_card_brands_by_bin_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_invalid_response(value: CardBrands, failure: Failure | None = None) -> Case[CardBrands]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(lookup_card_brands_by_bin_invalid_response, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_defect(value: CardBrands, failure: Failure | None = None) -> Case[CardBrands]:
    return Case.branch_result(DEFECT, value, failure)

setattr(lookup_card_brands_by_bin_defect, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_retry(failure: Failure, after_seconds: float = 0) -> Case[CardBrands]:
    return Case.retry(failure, after_seconds)

setattr(lookup_card_brands_by_bin_retry, '__module__', "dex_connectors.adyen.adyenmock")

def lookup_card_brands_by_bin_found_default() -> Case[CardBrands]:
    return Case.branch_result(FOUND, CardBrands(brands=(CardBrand(type='visa', supported=True),)))

setattr(lookup_card_brands_by_bin_found_default, '__module__', "dex_connectors.adyen.adyenmock")

def capture_payment_received(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(capture_payment_received, '__module__', "dex_connectors.adyen.adyenmock")

def capture_payment_provider_rejected(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(capture_payment_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def capture_payment_defect(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(capture_payment_defect, '__module__', "dex_connectors.adyen.adyenmock")

def capture_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentModificationReceipt]:
    return Case.retry(failure, after_seconds)

setattr(capture_payment_retry, '__module__', "dex_connectors.adyen.adyenmock")

def capture_payment_received_default() -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, PaymentModificationReceipt(payment_psp_reference='881617891407032C', modification_psp_reference='991617891407032C', status='received'))

setattr(capture_payment_received_default, '__module__', "dex_connectors.adyen.adyenmock")

def cancel_payment_received(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(cancel_payment_received, '__module__', "dex_connectors.adyen.adyenmock")

def cancel_payment_provider_rejected(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_payment_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def cancel_payment_defect(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_payment_defect, '__module__', "dex_connectors.adyen.adyenmock")

def cancel_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentModificationReceipt]:
    return Case.retry(failure, after_seconds)

setattr(cancel_payment_retry, '__module__', "dex_connectors.adyen.adyenmock")

def cancel_payment_received_default() -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, PaymentModificationReceipt(payment_psp_reference='881617891407032C', modification_psp_reference='991617891407032C', status='received'))

setattr(cancel_payment_received_default, '__module__', "dex_connectors.adyen.adyenmock")

def refund_payment_received(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(refund_payment_received, '__module__', "dex_connectors.adyen.adyenmock")

def refund_payment_provider_rejected(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(refund_payment_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def refund_payment_defect(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(refund_payment_defect, '__module__', "dex_connectors.adyen.adyenmock")

def refund_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentModificationReceipt]:
    return Case.retry(failure, after_seconds)

setattr(refund_payment_retry, '__module__', "dex_connectors.adyen.adyenmock")

def refund_payment_received_default() -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, PaymentModificationReceipt(payment_psp_reference='881617891407032C', modification_psp_reference='991617891407032C', status='received'))

setattr(refund_payment_received_default, '__module__', "dex_connectors.adyen.adyenmock")

def reverse_payment_received(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(reverse_payment_received, '__module__', "dex_connectors.adyen.adyenmock")

def reverse_payment_provider_rejected(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(reverse_payment_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def reverse_payment_defect(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(reverse_payment_defect, '__module__', "dex_connectors.adyen.adyenmock")

def reverse_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentModificationReceipt]:
    return Case.retry(failure, after_seconds)

setattr(reverse_payment_retry, '__module__', "dex_connectors.adyen.adyenmock")

def reverse_payment_received_default() -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, PaymentModificationReceipt(payment_psp_reference='881617891407032C', modification_psp_reference='991617891407032C', status='received'))

setattr(reverse_payment_received_default, '__module__', "dex_connectors.adyen.adyenmock")

def update_authorised_amount_received(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, value, failure)

setattr(update_authorised_amount_received, '__module__', "dex_connectors.adyen.adyenmock")

def update_authorised_amount_provider_rejected(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(update_authorised_amount_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def update_authorised_amount_defect(value: PaymentModificationReceipt, failure: Failure | None = None) -> Case[PaymentModificationReceipt]:
    return Case.branch_result(DEFECT, value, failure)

setattr(update_authorised_amount_defect, '__module__', "dex_connectors.adyen.adyenmock")

def update_authorised_amount_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentModificationReceipt]:
    return Case.retry(failure, after_seconds)

setattr(update_authorised_amount_retry, '__module__', "dex_connectors.adyen.adyenmock")

def update_authorised_amount_received_default() -> Case[PaymentModificationReceipt]:
    return Case.branch_result(RECEIVED, PaymentModificationReceipt(payment_psp_reference='881617891407032C', modification_psp_reference='991617891407032C', status='received'))

setattr(update_authorised_amount_received_default, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_listed(value: PaymentMethodPage, failure: Failure | None = None) -> Case[PaymentMethodPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_payment_methods_listed, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_provider_rejected(value: PaymentMethodPage, failure: Failure | None = None) -> Case[PaymentMethodPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_payment_methods_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_invalid_response(value: PaymentMethodPage, failure: Failure | None = None) -> Case[PaymentMethodPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_payment_methods_invalid_response, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_defect(value: PaymentMethodPage, failure: Failure | None = None) -> Case[PaymentMethodPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_payment_methods_defect, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentMethodPage]:
    return Case.retry(failure, after_seconds)

setattr(list_payment_methods_retry, '__module__', "dex_connectors.adyen.adyenmock")

def list_payment_methods_listed_default() -> Case[PaymentMethodPage]:
    return Case.branch_result(LISTED, PaymentMethodPage(methods=(AvailablePaymentMethod(type='scheme', name='Cards'), AvailablePaymentMethod(type='ideal', name='iDEAL'))))

setattr(list_payment_methods_listed_default, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_created(value: CreatedPaymentLink, failure: Failure | None = None) -> Case[CreatedPaymentLink]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_payment_link_created, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_provider_rejected(value: CreatedPaymentLink, failure: Failure | None = None) -> Case[CreatedPaymentLink]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_payment_link_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_invalid_response(value: CreatedPaymentLink, failure: Failure | None = None) -> Case[CreatedPaymentLink]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(create_payment_link_invalid_response, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_defect(value: CreatedPaymentLink, failure: Failure | None = None) -> Case[CreatedPaymentLink]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_payment_link_defect, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[CreatedPaymentLink]:
    return Case.retry(failure, after_seconds)

setattr(create_payment_link_retry, '__module__', "dex_connectors.adyen.adyenmock")

def create_payment_link_created_default() -> Case[CreatedPaymentLink]:
    return Case.branch_result(CREATED, CreatedPaymentLink(id='PL50C5F751CED39G71', status='active', currency_code='EUR', amount_minor_units=1200, url='https://test.adyen.link/PL50C5F751CED39G71'))

setattr(create_payment_link_created_default, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_expired(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(EXPIRED, value, failure)

setattr(expire_payment_link_expired, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_not_found(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(expire_payment_link_not_found, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_provider_rejected(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(expire_payment_link_provider_rejected, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_invalid_response(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(expire_payment_link_invalid_response, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_defect(value: PaymentLinkStatus, failure: Failure | None = None) -> Case[PaymentLinkStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(expire_payment_link_defect, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkStatus]:
    return Case.retry(failure, after_seconds)

setattr(expire_payment_link_retry, '__module__', "dex_connectors.adyen.adyenmock")

def expire_payment_link_expired_default() -> Case[PaymentLinkStatus]:
    return Case.branch_result(EXPIRED, PaymentLinkStatus(id='PL50C5F751CED39G71', status='expired', currency_code='EUR'))

setattr(expire_payment_link_expired_default, '__module__', "dex_connectors.adyen.adyenmock")


class Mock:

    def __init__(self, connection_name: str = "adyen") -> None:
        self.get_payment_link_script: Query[GetPaymentLinkInput, PaymentLinkStatus] = Query(GET_PAYMENT_LINK_DEFINITION)
        self.get_payment_link_script.default(get_payment_link_found_default())
        self.lookup_card_brands_by_bin_script: Query[LookupCardBrandsByBINInput, CardBrands] = Query(LOOKUP_CARD_BRANDS_BY_BIN_DEFINITION)
        self.lookup_card_brands_by_bin_script.default(lookup_card_brands_by_bin_found_default())
        self.capture_payment_script: Mutation[PaymentModificationInput, PaymentModificationReceipt] = Mutation(CAPTURE_PAYMENT_DEFINITION)
        self.capture_payment_script.default(capture_payment_received_default())
        self.cancel_payment_script: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt] = Mutation(CANCEL_PAYMENT_DEFINITION)
        self.cancel_payment_script.default(cancel_payment_received_default())
        self.refund_payment_script: Mutation[PaymentModificationInput, PaymentModificationReceipt] = Mutation(REFUND_PAYMENT_DEFINITION)
        self.refund_payment_script.default(refund_payment_received_default())
        self.reverse_payment_script: Mutation[PaymentReferenceModificationInput, PaymentModificationReceipt] = Mutation(REVERSE_PAYMENT_DEFINITION)
        self.reverse_payment_script.default(reverse_payment_received_default())
        self.update_authorised_amount_script: Mutation[PaymentModificationInput, PaymentModificationReceipt] = Mutation(UPDATE_AUTHORISED_AMOUNT_DEFINITION)
        self.update_authorised_amount_script.default(update_authorised_amount_received_default())
        self.list_payment_methods_script: Query[ListPaymentMethodsInput, PaymentMethodPage] = Query(LIST_PAYMENT_METHODS_DEFINITION)
        self.list_payment_methods_script.default(list_payment_methods_listed_default())
        self.create_payment_link_script: Mutation[CreatePaymentLinkInput, CreatedPaymentLink] = Mutation(CREATE_PAYMENT_LINK_DEFINITION)
        self.create_payment_link_script.default(create_payment_link_created_default())
        self.expire_payment_link_script: Mutation[ExpirePaymentLinkInput, PaymentLinkStatus] = Mutation(EXPIRE_PAYMENT_LINK_DEFINITION)
        self.expire_payment_link_script.default(expire_payment_link_expired_default())
        self._connection = new_connection_with_operations(
            get_payment_link=self.get_payment_link_script,
            lookup_card_brands_by_bin=self.lookup_card_brands_by_bin_script,
            capture_payment=self.capture_payment_script,
            cancel_payment=self.cancel_payment_script,
            refund_payment=self.refund_payment_script,
            reverse_payment=self.reverse_payment_script,
            update_authorised_amount=self.update_authorised_amount_script,
            list_payment_methods=self.list_payment_methods_script,
            create_payment_link=self.create_payment_link_script,
            expire_payment_link=self.expire_payment_link_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.adyen.adyenmock")

__all__ = [
    "Mock",
    "get_payment_link_found",
    "get_payment_link_not_found",
    "get_payment_link_provider_rejected",
    "get_payment_link_invalid_response",
    "get_payment_link_defect",
    "get_payment_link_retry",
    "get_payment_link_found_default",
    "lookup_card_brands_by_bin_found",
    "lookup_card_brands_by_bin_provider_rejected",
    "lookup_card_brands_by_bin_invalid_response",
    "lookup_card_brands_by_bin_defect",
    "lookup_card_brands_by_bin_retry",
    "lookup_card_brands_by_bin_found_default",
    "capture_payment_received",
    "capture_payment_provider_rejected",
    "capture_payment_defect",
    "capture_payment_retry",
    "capture_payment_received_default",
    "cancel_payment_received",
    "cancel_payment_provider_rejected",
    "cancel_payment_defect",
    "cancel_payment_retry",
    "cancel_payment_received_default",
    "refund_payment_received",
    "refund_payment_provider_rejected",
    "refund_payment_defect",
    "refund_payment_retry",
    "refund_payment_received_default",
    "reverse_payment_received",
    "reverse_payment_provider_rejected",
    "reverse_payment_defect",
    "reverse_payment_retry",
    "reverse_payment_received_default",
    "update_authorised_amount_received",
    "update_authorised_amount_provider_rejected",
    "update_authorised_amount_defect",
    "update_authorised_amount_retry",
    "update_authorised_amount_received_default",
    "list_payment_methods_listed",
    "list_payment_methods_provider_rejected",
    "list_payment_methods_invalid_response",
    "list_payment_methods_defect",
    "list_payment_methods_retry",
    "list_payment_methods_listed_default",
    "create_payment_link_created",
    "create_payment_link_provider_rejected",
    "create_payment_link_invalid_response",
    "create_payment_link_defect",
    "create_payment_link_retry",
    "create_payment_link_created_default",
    "expire_payment_link_expired",
    "expire_payment_link_not_found",
    "expire_payment_link_provider_rejected",
    "expire_payment_link_invalid_response",
    "expire_payment_link_defect",
    "expire_payment_link_retry",
    "expire_payment_link_expired_default",
]
