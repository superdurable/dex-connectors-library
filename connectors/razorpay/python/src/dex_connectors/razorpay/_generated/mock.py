# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
# ruff: noqa

from datetime import datetime

from dex_connectors.sdk import ConnectionRef, Failure, FailureKind
from dex_connectors.sdk.connectormock import Case, Mutation, Query

from ..connection import Connection, new_connection_with_operations
from ..models import CancelPaymentLinkInput, CapturePaymentInput, CreateNormalRefundInput, CreateOrderInput, CreatePaymentLinkInput, GetOrderInput, GetPaymentInput, GetPaymentLinkInput, GetRefundInput, ListOrdersInput, ListPaymentLinksInput, ListPaymentsInput, ListRefundsInput, OrderPage, OrderSummary, PaymentLinkPage, PaymentLinkSummary, PaymentPage, PaymentStatus, RefundPage, RefundStatus
from .definitions import CONNECTOR_ID, CANCELLED, CANCEL_PAYMENT_LINK_DEFINITION, CAPTURED, CAPTURE_PAYMENT_DEFINITION, CREATED, CREATE_NORMAL_REFUND_DEFINITION, CREATE_ORDER_DEFINITION, CREATE_PAYMENT_LINK_DEFINITION, DEFECT, FOUND, GET_ORDER_DEFINITION, GET_PAYMENT_DEFINITION, GET_PAYMENT_LINK_DEFINITION, GET_REFUND_DEFINITION, INVALID_RESPONSE, LISTED, LIST_ORDERS_DEFINITION, LIST_PAYMENTS_DEFINITION, LIST_PAYMENT_LINKS_DEFINITION, LIST_REFUNDS_DEFINITION, NOT_FOUND, PROVIDER_REJECTED

def get_payment_found(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payment_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_not_found(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payment_not_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_provider_rejected(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payment_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_invalid_response(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payment_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_defect(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payment_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_payment_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_found_default() -> Case[PaymentStatus]:
    return Case.branch_result(FOUND, PaymentStatus(id='pay_DG4ZdRK8ZnXC3k', status='captured', amount=100, currency_code='INR'))

setattr(get_payment_found_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_listed(value: PaymentLinkPage, failure: Failure | None = None) -> Case[PaymentLinkPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_payment_links_listed, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_provider_rejected(value: PaymentLinkPage, failure: Failure | None = None) -> Case[PaymentLinkPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_payment_links_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_invalid_response(value: PaymentLinkPage, failure: Failure | None = None) -> Case[PaymentLinkPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_payment_links_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_defect(value: PaymentLinkPage, failure: Failure | None = None) -> Case[PaymentLinkPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_payment_links_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkPage]:
    return Case.retry(failure, after_seconds)

setattr(list_payment_links_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payment_links_listed_default() -> Case[PaymentLinkPage]:
    return Case.branch_result(LISTED, PaymentLinkPage(links=(PaymentLinkSummary(id='plink_ExjpAUN3gVHrPJ', status='created', amount=1000, currency_code='INR', reference_id='dex_0123456789abcdef0123456789abcdef', short_url='https://rzp.io/i/example'),)))

setattr(list_payment_links_listed_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_found(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_payment_link_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_not_found(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_payment_link_not_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_provider_rejected(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_payment_link_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_invalid_response(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_payment_link_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_defect(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_payment_link_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_payment_link_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_payment_link_found_default() -> Case[PaymentLinkSummary]:
    return Case.branch_result(FOUND, PaymentLinkSummary(id='plink_ExjpAUN3gVHrPJ', status='created', amount=1000, currency_code='INR', reference_id='dex_0123456789abcdef0123456789abcdef', short_url='https://rzp.io/i/example'))

setattr(get_payment_link_found_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_payment_link_created(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_payment_link_created, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_payment_link_provider_rejected(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_payment_link_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_payment_link_defect(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_payment_link_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_payment_link_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_payment_link_created_default() -> Case[PaymentLinkSummary]:
    return Case.branch_result(CREATED, PaymentLinkSummary(id='plink_ExjpAUN3gVHrPJ', status='created', amount=1000, currency_code='INR', reference_id='dex_0123456789abcdef0123456789abcdef', short_url='https://rzp.io/i/example'))

setattr(create_payment_link_created_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def cancel_payment_link_cancelled(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(CANCELLED, value, failure)

setattr(cancel_payment_link_cancelled, '__module__', "dex_connectors.razorpay.razorpaymock")

def cancel_payment_link_provider_rejected(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(cancel_payment_link_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def cancel_payment_link_defect(value: PaymentLinkSummary, failure: Failure | None = None) -> Case[PaymentLinkSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(cancel_payment_link_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def cancel_payment_link_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentLinkSummary]:
    return Case.retry(failure, after_seconds)

setattr(cancel_payment_link_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def cancel_payment_link_cancelled_default() -> Case[PaymentLinkSummary]:
    return Case.branch_result(CANCELLED, PaymentLinkSummary(id='plink_ExjpAUN3gVHrPJ', status='cancelled', amount=1000, currency_code='INR', reference_id='dex_0123456789abcdef0123456789abcdef', short_url='https://rzp.io/i/example'))

setattr(cancel_payment_link_cancelled_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_listed(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_refunds_listed, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_provider_rejected(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_refunds_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_invalid_response(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_refunds_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_defect(value: RefundPage, failure: Failure | None = None) -> Case[RefundPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_refunds_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundPage]:
    return Case.retry(failure, after_seconds)

setattr(list_refunds_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_refunds_listed_default() -> Case[RefundPage]:
    return Case.branch_result(LISTED, RefundPage(refunds=(RefundStatus(id='rfnd_FP8QHiV938haTz', payment_id='pay_DG4ZdRK8ZnXC3k', status='processed', amount=100, currency_code='INR'),), count=1))

setattr(list_refunds_listed_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_found(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_refund_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_not_found(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_refund_not_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_provider_rejected(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_refund_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_invalid_response(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_refund_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_defect(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_refund_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundStatus]:
    return Case.retry(failure, after_seconds)

setattr(get_refund_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_refund_found_default() -> Case[RefundStatus]:
    return Case.branch_result(FOUND, RefundStatus(id='rfnd_FP8QHiV938haTz', payment_id='pay_DG4ZdRK8ZnXC3k', status='processed', amount=100, currency_code='INR'))

setattr(get_refund_found_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_normal_refund_created(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_normal_refund_created, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_normal_refund_provider_rejected(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_normal_refund_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_normal_refund_defect(value: RefundStatus, failure: Failure | None = None) -> Case[RefundStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_normal_refund_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_normal_refund_retry(failure: Failure, after_seconds: float = 0) -> Case[RefundStatus]:
    return Case.retry(failure, after_seconds)

setattr(create_normal_refund_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_normal_refund_created_default() -> Case[RefundStatus]:
    return Case.branch_result(CREATED, RefundStatus(id='rfnd_FP8QHiV938haTz', payment_id='pay_DG4ZdRK8ZnXC3k', status='processed', amount=100, currency_code='INR'))

setattr(create_normal_refund_created_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_listed(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_payments_listed, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_provider_rejected(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_payments_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_invalid_response(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_payments_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_defect(value: PaymentPage, failure: Failure | None = None) -> Case[PaymentPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_payments_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentPage]:
    return Case.retry(failure, after_seconds)

setattr(list_payments_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_payments_listed_default() -> Case[PaymentPage]:
    return Case.branch_result(LISTED, PaymentPage(payments=(PaymentStatus(id='pay_DG4ZdRK8ZnXC3k', status='captured', amount=100, currency_code='INR'),), count=1))

setattr(list_payments_listed_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def capture_payment_captured(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(CAPTURED, value, failure)

setattr(capture_payment_captured, '__module__', "dex_connectors.razorpay.razorpaymock")

def capture_payment_provider_rejected(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(capture_payment_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def capture_payment_defect(value: PaymentStatus, failure: Failure | None = None) -> Case[PaymentStatus]:
    return Case.branch_result(DEFECT, value, failure)

setattr(capture_payment_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def capture_payment_retry(failure: Failure, after_seconds: float = 0) -> Case[PaymentStatus]:
    return Case.retry(failure, after_seconds)

setattr(capture_payment_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def capture_payment_captured_default() -> Case[PaymentStatus]:
    return Case.branch_result(CAPTURED, PaymentStatus(id='pay_DG4ZdRK8ZnXC3k', status='captured', amount=100, currency_code='INR'))

setattr(capture_payment_captured_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_listed(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(LISTED, value, failure)

setattr(list_orders_listed, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_provider_rejected(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(list_orders_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_invalid_response(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(list_orders_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_defect(value: OrderPage, failure: Failure | None = None) -> Case[OrderPage]:
    return Case.branch_result(DEFECT, value, failure)

setattr(list_orders_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderPage]:
    return Case.retry(failure, after_seconds)

setattr(list_orders_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def list_orders_listed_default() -> Case[OrderPage]:
    return Case.branch_result(LISTED, OrderPage(orders=(OrderSummary(id='order_RB58MiP5SPFYyM', status='created', amount=5000, currency_code='INR', receipt='receipt-1'),), count=1))

setattr(list_orders_listed_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_found(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(FOUND, value, failure)

setattr(get_order_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_not_found(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(NOT_FOUND, value, failure)

setattr(get_order_not_found, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_provider_rejected(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(get_order_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_invalid_response(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(INVALID_RESPONSE, value, failure)

setattr(get_order_invalid_response, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_defect(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(get_order_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderSummary]:
    return Case.retry(failure, after_seconds)

setattr(get_order_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def get_order_found_default() -> Case[OrderSummary]:
    return Case.branch_result(FOUND, OrderSummary(id='order_RB58MiP5SPFYyM', status='created', amount=5000, currency_code='INR', receipt='receipt-1'))

setattr(get_order_found_default, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_order_created(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(CREATED, value, failure)

setattr(create_order_created, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_order_provider_rejected(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(PROVIDER_REJECTED, value, failure)

setattr(create_order_provider_rejected, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_order_defect(value: OrderSummary, failure: Failure | None = None) -> Case[OrderSummary]:
    return Case.branch_result(DEFECT, value, failure)

setattr(create_order_defect, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_order_retry(failure: Failure, after_seconds: float = 0) -> Case[OrderSummary]:
    return Case.retry(failure, after_seconds)

setattr(create_order_retry, '__module__', "dex_connectors.razorpay.razorpaymock")

def create_order_created_default() -> Case[OrderSummary]:
    return Case.branch_result(CREATED, OrderSummary(id='order_RB58MiP5SPFYyM', status='created', amount=5000, currency_code='INR', receipt='dex_0123456789abcdef0123456789abcdef'))

setattr(create_order_created_default, '__module__', "dex_connectors.razorpay.razorpaymock")


class Mock:

    def __init__(self, connection_name: str = "razorpay") -> None:
        self.get_payment_script: Query[GetPaymentInput, PaymentStatus] = Query(GET_PAYMENT_DEFINITION)
        self.get_payment_script.default(get_payment_found_default())
        self.list_payment_links_script: Query[ListPaymentLinksInput, PaymentLinkPage] = Query(LIST_PAYMENT_LINKS_DEFINITION)
        self.list_payment_links_script.default(list_payment_links_listed_default())
        self.get_payment_link_script: Query[GetPaymentLinkInput, PaymentLinkSummary] = Query(GET_PAYMENT_LINK_DEFINITION)
        self.get_payment_link_script.default(get_payment_link_found_default())
        self.create_payment_link_script: Mutation[CreatePaymentLinkInput, PaymentLinkSummary] = Mutation(CREATE_PAYMENT_LINK_DEFINITION)
        self.create_payment_link_script.default(create_payment_link_created_default())
        self.cancel_payment_link_script: Mutation[CancelPaymentLinkInput, PaymentLinkSummary] = Mutation(CANCEL_PAYMENT_LINK_DEFINITION)
        self.cancel_payment_link_script.default(cancel_payment_link_cancelled_default())
        self.list_refunds_script: Query[ListRefundsInput, RefundPage] = Query(LIST_REFUNDS_DEFINITION)
        self.list_refunds_script.default(list_refunds_listed_default())
        self.get_refund_script: Query[GetRefundInput, RefundStatus] = Query(GET_REFUND_DEFINITION)
        self.get_refund_script.default(get_refund_found_default())
        self.create_normal_refund_script: Mutation[CreateNormalRefundInput, RefundStatus] = Mutation(CREATE_NORMAL_REFUND_DEFINITION)
        self.create_normal_refund_script.default(create_normal_refund_created_default())
        self.list_payments_script: Query[ListPaymentsInput, PaymentPage] = Query(LIST_PAYMENTS_DEFINITION)
        self.list_payments_script.default(list_payments_listed_default())
        self.capture_payment_script: Mutation[CapturePaymentInput, PaymentStatus] = Mutation(CAPTURE_PAYMENT_DEFINITION)
        self.capture_payment_script.default(capture_payment_captured_default())
        self.list_orders_script: Query[ListOrdersInput, OrderPage] = Query(LIST_ORDERS_DEFINITION)
        self.list_orders_script.default(list_orders_listed_default())
        self.get_order_script: Query[GetOrderInput, OrderSummary] = Query(GET_ORDER_DEFINITION)
        self.get_order_script.default(get_order_found_default())
        self.create_order_script: Mutation[CreateOrderInput, OrderSummary] = Mutation(CREATE_ORDER_DEFINITION)
        self.create_order_script.default(create_order_created_default())
        self._connection = new_connection_with_operations(
            get_payment=self.get_payment_script,
            list_payment_links=self.list_payment_links_script,
            get_payment_link=self.get_payment_link_script,
            create_payment_link=self.create_payment_link_script,
            cancel_payment_link=self.cancel_payment_link_script,
            list_refunds=self.list_refunds_script,
            get_refund=self.get_refund_script,
            create_normal_refund=self.create_normal_refund_script,
            list_payments=self.list_payments_script,
            capture_payment=self.capture_payment_script,
            list_orders=self.list_orders_script,
            get_order=self.get_order_script,
            create_order=self.create_order_script,
            reference=ConnectionRef(CONNECTOR_ID, connection_name),
        )

    def connection(self) -> Connection:
        return self._connection

setattr(Mock, '__module__', "dex_connectors.razorpay.razorpaymock")

__all__ = [
    "Mock",
    "get_payment_found",
    "get_payment_not_found",
    "get_payment_provider_rejected",
    "get_payment_invalid_response",
    "get_payment_defect",
    "get_payment_retry",
    "get_payment_found_default",
    "list_payment_links_listed",
    "list_payment_links_provider_rejected",
    "list_payment_links_invalid_response",
    "list_payment_links_defect",
    "list_payment_links_retry",
    "list_payment_links_listed_default",
    "get_payment_link_found",
    "get_payment_link_not_found",
    "get_payment_link_provider_rejected",
    "get_payment_link_invalid_response",
    "get_payment_link_defect",
    "get_payment_link_retry",
    "get_payment_link_found_default",
    "create_payment_link_created",
    "create_payment_link_provider_rejected",
    "create_payment_link_defect",
    "create_payment_link_retry",
    "create_payment_link_created_default",
    "cancel_payment_link_cancelled",
    "cancel_payment_link_provider_rejected",
    "cancel_payment_link_defect",
    "cancel_payment_link_retry",
    "cancel_payment_link_cancelled_default",
    "list_refunds_listed",
    "list_refunds_provider_rejected",
    "list_refunds_invalid_response",
    "list_refunds_defect",
    "list_refunds_retry",
    "list_refunds_listed_default",
    "get_refund_found",
    "get_refund_not_found",
    "get_refund_provider_rejected",
    "get_refund_invalid_response",
    "get_refund_defect",
    "get_refund_retry",
    "get_refund_found_default",
    "create_normal_refund_created",
    "create_normal_refund_provider_rejected",
    "create_normal_refund_defect",
    "create_normal_refund_retry",
    "create_normal_refund_created_default",
    "list_payments_listed",
    "list_payments_provider_rejected",
    "list_payments_invalid_response",
    "list_payments_defect",
    "list_payments_retry",
    "list_payments_listed_default",
    "capture_payment_captured",
    "capture_payment_provider_rejected",
    "capture_payment_defect",
    "capture_payment_retry",
    "capture_payment_captured_default",
    "list_orders_listed",
    "list_orders_provider_rejected",
    "list_orders_invalid_response",
    "list_orders_defect",
    "list_orders_retry",
    "list_orders_listed_default",
    "get_order_found",
    "get_order_not_found",
    "get_order_provider_rejected",
    "get_order_invalid_response",
    "get_order_defect",
    "get_order_retry",
    "get_order_found_default",
    "create_order_created",
    "create_order_provider_rejected",
    "create_order_defect",
    "create_order_retry",
    "create_order_created_default",
]
