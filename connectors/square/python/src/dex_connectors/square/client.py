# Copyright (c) 2026 Super Durable
# SPDX-License-Identifier: MIT
"""Square provider reads and Go-compatible branch classification."""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import dataclass as dataclass
from datetime import UTC, datetime
from datetime import timedelta as timedelta
from typing import TYPE_CHECKING, Any, Literal, Never, TypeVar
from urllib.parse import quote, urlencode

import httpx
from dex_connectors.sdk import BranchDefinition as BranchDefinition
from dex_connectors.sdk import (
    Call,
    CredentialProvider,
    Failure,
    FailureKind,
    QueryAttempt,
    QueryDefinition,
    ReauthorizationRequiredError,
    Receipt,
)
from dex_connectors.sdk import OperationRef as OperationRef
from dex_connectors.sdk import SecretString as SecretString
from dex_connectors.sdk import StepDefaults as StepDefaults
from dex_connectors.sdk.providerhttp import (
    BodyTooLargeError,
    ProviderTransportError,
    is_header_safe_credential,
    new_provider_http_client,
    parse_retry_after,
    read_bounded_body,
    send_traced,
    validate_base_url,
)
from dex_connectors.sdk.retry_policy import (
    default_connector_step_execute_retry_policy as default_connector_step_execute_retry_policy,
)

from ._generated.config import (
    Config as Config,
)
from ._generated.config import (
    Credentials as Credentials,
)
from ._generated.definitions import (
    CONNECTOR_ID as CONNECTOR_ID,
)
from ._generated.definitions import (
    DEFECT as DEFECT,
)
from ._generated.definitions import (
    FOUND as FOUND,
)
from ._generated.definitions import (
    GET_PAYMENT_DEFINITION as GET_PAYMENT_DEFINITION,
)
from ._generated.definitions import (
    GET_PAYMENT_OPERATION_ID as GET_PAYMENT_OPERATION_ID,
)
from ._generated.definitions import (
    INVALID_RESPONSE as INVALID_RESPONSE,
)
from ._generated.definitions import (
    LIST_PAYMENTS_DEFINITION as LIST_PAYMENTS_DEFINITION,
)
from ._generated.definitions import (
    LIST_PAYMENTS_OPERATION_ID as LIST_PAYMENTS_OPERATION_ID,
)
from ._generated.definitions import (
    LISTED as LISTED,
)
from ._generated.definitions import (
    NOT_FOUND as NOT_FOUND,
)
from ._generated.definitions import (
    PROVIDER_REJECTED as PROVIDER_REJECTED,
)
from .models import GetPaymentInput, ListPaymentsInput, Money, Payment, PaymentPage

if TYPE_CHECKING:
    from . import mutations, queries

SQUARE_VERSION = "2026-09-16"
_DEFAULT_BASE_URL = "https://connect.squareup.com/v2"
_DEFAULT_TIMEOUT_SECONDS = 15
_DEFAULT_MAX_RESPONSE_BYTES = 2_097_152

Output = TypeVar("Output")


_REFUSAL_STATUSES = frozenset({400, 401, 403, 404, 411, 413, 414, 415, 422})


@dataclass(frozen=True, slots=True)
class _WriteExchange:
    status: int = 0
    body: bytes = b""
    retry_after: float = 0
    error: Literal["credential", "construction", "transport", "oversize"] | None = None


class Client:
    """One redirect-safe HTTP client and call-time credential source."""

    def __init__(
        self,
        config: Config,
        credentials: CredentialProvider[Credentials],
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if config is None:
            raise ValueError("Square configuration is required")
        if credentials is None:
            raise ValueError("Square credential source is required")
        if config.timeout_seconds < 0 or config.max_response_bytes < 0:
            raise ValueError("timeout and maxResponseBytes must be positive")
        self.base_url = validate_base_url(config.base_url or _DEFAULT_BASE_URL)
        self.max_response_bytes = config.max_response_bytes or _DEFAULT_MAX_RESPONSE_BYTES
        self.credentials = credentials
        self.http_client = http_client or new_provider_http_client(
            config.timeout_seconds or _DEFAULT_TIMEOUT_SECONDS
        )

    def list_payments(self) -> ListPaymentsOperation:
        """Bind the payment page Query to this client."""
        return ListPaymentsOperation(self)

    def get_payment(self) -> GetPaymentOperation:
        """Bind the payment lookup Query to this client."""
        return GetPaymentOperation(self)

    def list_refunds(self) -> queries.ListRefundsOperation:
        """Bind the listRefunds Query."""
        from .queries import ListRefundsOperation

        return ListRefundsOperation(self)

    def get_refund(self) -> queries.GetRefundOperation:
        """Bind the getRefund Query."""
        from .queries import GetRefundOperation

        return GetRefundOperation(self)

    def list_customers(self) -> queries.ListCustomersOperation:
        """Bind the listCustomers Query."""
        from .queries import ListCustomersOperation

        return ListCustomersOperation(self)

    def search_customers(self) -> queries.SearchCustomersOperation:
        """Bind the searchCustomers Query."""
        from .queries import SearchCustomersOperation

        return SearchCustomersOperation(self)

    def get_customer(self) -> queries.GetCustomerOperation:
        """Bind the getCustomer Query."""
        from .queries import GetCustomerOperation

        return GetCustomerOperation(self)

    def search_orders(self) -> queries.SearchOrdersOperation:
        """Bind the searchOrders Query."""
        from .queries import SearchOrdersOperation

        return SearchOrdersOperation(self)

    def get_order(self) -> queries.GetOrderOperation:
        """Bind the getOrder Query."""
        from .queries import GetOrderOperation

        return GetOrderOperation(self)

    def list_catalog_objects(self) -> queries.ListCatalogObjectsOperation:
        """Bind the listCatalogObjects Query."""
        from .queries import ListCatalogObjectsOperation

        return ListCatalogObjectsOperation(self)

    def search_catalog_objects(self) -> queries.SearchCatalogObjectsOperation:
        """Bind the searchCatalogObjects Query."""
        from .queries import SearchCatalogObjectsOperation

        return SearchCatalogObjectsOperation(self)

    def get_catalog_object(self) -> queries.GetCatalogObjectOperation:
        """Bind the getCatalogObject Query."""
        from .queries import GetCatalogObjectOperation

        return GetCatalogObjectOperation(self)

    def retrieve_inventory_count(self) -> queries.RetrieveInventoryCountOperation:
        """Bind the retrieveInventoryCount Query."""
        from .queries import RetrieveInventoryCountOperation

        return RetrieveInventoryCountOperation(self)

    def list_invoices(self) -> queries.ListInvoicesOperation:
        """Bind the listInvoices Query."""
        from .queries import ListInvoicesOperation

        return ListInvoicesOperation(self)

    def get_invoice(self) -> queries.GetInvoiceOperation:
        """Bind the getInvoice Query."""
        from .queries import GetInvoiceOperation

        return GetInvoiceOperation(self)

    def list_locations(self) -> queries.ListLocationsOperation:
        """Bind the listLocations Query."""
        from .queries import ListLocationsOperation

        return ListLocationsOperation(self)

    def get_location(self) -> queries.GetLocationOperation:
        """Bind the getLocation Query."""
        from .queries import GetLocationOperation

        return GetLocationOperation(self)

    def create_payment(self) -> mutations.CreatePaymentOperation:
        """Bind the createPayment Mutation."""
        from .mutations import CreatePaymentOperation

        return CreatePaymentOperation(self)

    def update_payment(self) -> mutations.UpdatePaymentOperation:
        """Bind the updatePayment Mutation."""
        from .mutations import UpdatePaymentOperation

        return UpdatePaymentOperation(self)

    def cancel_payment(self) -> mutations.CancelPaymentOperation:
        """Bind the cancelPayment Mutation."""
        from .mutations import CancelPaymentOperation

        return CancelPaymentOperation(self)

    def complete_payment(self) -> mutations.CompletePaymentOperation:
        """Bind the completePayment Mutation."""
        from .mutations import CompletePaymentOperation

        return CompletePaymentOperation(self)

    def refund_payment(self) -> mutations.RefundPaymentOperation:
        """Bind the refundPayment Mutation."""
        from .mutations import RefundPaymentOperation

        return RefundPaymentOperation(self)

    def create_customer(self) -> mutations.CreateCustomerOperation:
        """Bind the createCustomer Mutation."""
        from .mutations import CreateCustomerOperation

        return CreateCustomerOperation(self)

    def update_customer(self) -> mutations.UpdateCustomerOperation:
        """Bind the updateCustomer Mutation."""
        from .mutations import UpdateCustomerOperation

        return UpdateCustomerOperation(self)

    def delete_customer(self) -> mutations.DeleteCustomerOperation:
        """Bind the deleteCustomer Mutation."""
        from .mutations import DeleteCustomerOperation

        return DeleteCustomerOperation(self)

    def create_order(self) -> mutations.CreateOrderOperation:
        """Bind the createOrder Mutation."""
        from .mutations import CreateOrderOperation

        return CreateOrderOperation(self)

    def update_order(self) -> mutations.UpdateOrderOperation:
        """Bind the updateOrder Mutation."""
        from .mutations import UpdateOrderOperation

        return UpdateOrderOperation(self)

    def upsert_catalog_object(self) -> mutations.UpsertCatalogObjectOperation:
        """Bind the upsertCatalogObject Mutation."""
        from .mutations import UpsertCatalogObjectOperation

        return UpsertCatalogObjectOperation(self)

    def delete_catalog_object(self) -> mutations.DeleteCatalogObjectOperation:
        """Bind the deleteCatalogObject Mutation."""
        from .mutations import DeleteCatalogObjectOperation

        return DeleteCatalogObjectOperation(self)

    def create_invoice(self) -> mutations.CreateInvoiceOperation:
        """Bind the createInvoice Mutation."""
        from .mutations import CreateInvoiceOperation

        return CreateInvoiceOperation(self)

    def update_invoice(self) -> mutations.UpdateInvoiceOperation:
        """Bind the updateInvoice Mutation."""
        from .mutations import UpdateInvoiceOperation

        return UpdateInvoiceOperation(self)

    def publish_invoice(self) -> mutations.PublishInvoiceOperation:
        """Bind the publishInvoice Mutation."""
        from .mutations import PublishInvoiceOperation

        return PublishInvoiceOperation(self)

    def cancel_invoice(self) -> mutations.CancelInvoiceOperation:
        """Bind the cancelInvoice Mutation."""
        from .mutations import CancelInvoiceOperation

        return CancelInvoiceOperation(self)

    def delete_invoice(self) -> mutations.DeleteInvoiceOperation:
        """Bind the deleteInvoice Mutation."""
        from .mutations import DeleteInvoiceOperation

        return DeleteInvoiceOperation(self)

    def set_inventory_physical_count(self) -> mutations.SetInventoryPhysicalCountOperation:
        """Bind the setInventoryPhysicalCount Mutation."""
        from .mutations import SetInventoryPhysicalCountOperation

        return SetInventoryPhysicalCountOperation(self)

    async def aclose(self) -> None:
        """Close the owned provider HTTP client after application shutdown."""
        await self.http_client.aclose()

    async def authorize(self, call: Call) -> dict[str, str] | None:
        """Return the authentication headers, or None when credentials are unusable."""
        try:
            credentials = await self.credentials.resolve(call)
        except (ValueError, LookupError, OSError, ReauthorizationRequiredError):
            return None
        token = credentials.access_token.reveal()
        if not token or not is_header_safe_credential(token):
            return None
        return {"Authorization": "Bearer " + token, "Square-Version": SQUARE_VERSION}

    async def _write_exchange(
        self,
        call: Call,
        method: str,
        path: str,
        payload: dict[str, object] | None,
    ) -> _WriteExchange:
        headers = await self.authorize(call)
        if headers is None:
            return _WriteExchange(error="credential")
        try:
            request = self.http_client.build_request(
                method,
                self.base_url + path,
                headers={"Accept": "application/json", **headers},
                json=payload,
            )
        except (httpx.HTTPError, ValueError, TypeError, OverflowError):
            return _WriteExchange(error="construction")
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _WriteExchange(error="transport")
        try:
            status = response.status_code
            delay = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if not (200 <= status < 300 or status in _REFUSAL_STATUSES):
                return _WriteExchange(status=status, retry_after=delay)
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _WriteExchange(status=status, retry_after=delay, error="oversize")
            except ProviderTransportError:
                return _WriteExchange(status=status, retry_after=delay, error="transport")
            return _WriteExchange(status, body, delay)
        finally:
            await response.aclose()

    async def execute_read(
        self,
        call: Call,
        operation: str,
        path: str,
        query: dict[str, str],
        empty: Output,
        success: str,
        decode: Callable[[Any], Output],
        *,
        not_found: str = NOT_FOUND,
        payload: dict[str, object] | None = None,
    ) -> QueryAttempt[Output]:
        """Send a GET or read-only POST and classify the Square response."""
        endpoint = self.base_url + path
        fields = sorted((key, value) for key, value in query.items() if value)
        if fields:
            endpoint += "?" + urlencode(fields)
        headers = await self.authorize(call)
        if headers is None:
            return _failed(
                operation, DEFECT, empty, FailureKind.AUTHENTICATION, "Square credentials are unavailable"
            )
        try:
            request = self.http_client.build_request(
                "POST" if payload is not None else "GET",
                endpoint,
                headers={"Accept": "application/json", **headers},
                json=payload,
            )
        except (httpx.HTTPError, ValueError):
            return _failed(
                operation, DEFECT, empty, FailureKind.LOCAL_DEFECT, "provider request could not be built"
            )
        try:
            response, _ = await send_traced(self.http_client, request)
        except ProviderTransportError:
            return _retry(operation, FailureKind.AVAILABILITY, "provider read failed", 0)
        try:
            status = response.status_code
            retry_after = parse_retry_after(response.headers.get("Retry-After", ""), datetime.now(UTC))
            if status == 429:
                return _retry(
                    operation, FailureKind.RATE_LIMIT, "provider rate limited the read", retry_after
                )
            if status == 408 or status >= 500:
                return _retry(
                    operation,
                    FailureKind.AVAILABILITY,
                    "provider read is temporarily unavailable",
                    retry_after,
                )
            successful = 200 <= status < 300 if payload is not None else status == 200
            if payload is not None and not successful:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected search with HTTP {status}",
                )
            if status == 404:
                return _failed(
                    operation, not_found, empty, FailureKind.PROVIDER_REJECTION, "resource was not found"
                )
            if status == 401:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.AUTHENTICATION,
                    "provider rejected credentials",
                )
            if status == 403:
                return _failed(
                    operation, PROVIDER_REJECTED, empty, FailureKind.AUTHORIZATION, "provider denied access"
                )
            if not successful:
                return _failed(
                    operation,
                    PROVIDER_REJECTED,
                    empty,
                    FailureKind.PROVIDER_REJECTION,
                    f"provider rejected read with HTTP {status}",
                )
            try:
                body = await read_bounded_body(response, self.max_response_bytes)
            except BodyTooLargeError:
                return _failed(
                    operation,
                    INVALID_RESPONSE,
                    empty,
                    FailureKind.RESPONSE_TOO_LARGE,
                    "provider response exceeded the configured limit",
                )
            except ProviderTransportError:
                return _retry(operation, FailureKind.AVAILABILITY, "provider response was interrupted", 0)
            try:
                value = decode(json.loads(body, parse_constant=_reject_json_constant))
            except (ValueError, TypeError, UnicodeDecodeError):
                return _failed(
                    operation, INVALID_RESPONSE, empty, FailureKind.PROTOCOL, "provider returned invalid JSON"
                )
            return QueryAttempt.branch_result(success, value, Receipt())
        finally:
            await response.aclose()


class ListPaymentsOperation:
    """Read one page of Square payments."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Square client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return LIST_PAYMENTS_DEFINITION

    async def invoke(self, call: Call, input: ListPaymentsInput) -> QueryAttempt[PaymentPage]:
        """Read once, then select a branch or safe retry."""
        operation = LIST_PAYMENTS_OPERATION_ID
        if not isinstance(input, ListPaymentsInput) or not isinstance(input.cursor, str):
            return _failed(operation, DEFECT, PaymentPage(), FailureKind.VALIDATION, "cursor must be text")
        query = {"cursor": input.cursor} if input.cursor else {}
        return await self.client.execute_read(
            call, operation, "/payments", query, PaymentPage(), LISTED, _decode_payment_page
        )


class GetPaymentOperation:
    """Read one Square payment by ID."""

    def __init__(self, client: Client) -> None:
        if client is None:
            raise ValueError("Square client is required")
        self.client = client

    def definition(self) -> QueryDefinition:
        """Return manifest identity, branches, and retry defaults."""
        return GET_PAYMENT_DEFINITION

    async def invoke(self, call: Call, input: GetPaymentInput) -> QueryAttempt[Payment]:
        """Validate the payment ID, read once, then select a branch or safe retry."""
        operation = GET_PAYMENT_OPERATION_ID
        if not isinstance(input, GetPaymentInput) or not is_valid_path_segment(input.payment_id):
            return _failed(
                operation, DEFECT, Payment(), FailureKind.VALIDATION, "paymentId must be a path segment"
            )
        path = "/payments/" + quote(input.payment_id, safe="$&+=:@")
        return await self.client.execute_read(
            call, operation, path, {}, Payment(), FOUND, _decode_payment_envelope
        )


def is_valid_path_segment(value: object) -> bool:
    """Accept one non-dot path segment without separators or control characters."""
    return (
        isinstance(value, str)
        and value not in ("", ".", "..")
        and not any(character in "/?#" for character in value)
        and all(ord(character) >= 32 for character in value)
    )


def _failed(
    operation: str, branch: str, value: Output, kind: FailureKind, message: str
) -> QueryAttempt[Output]:
    return QueryAttempt.branch_result(
        branch, value, Receipt(), Failure(kind, CONNECTOR_ID, operation, message)
    )


def _retry(operation: str, kind: FailureKind, message: str, after_seconds: float) -> QueryAttempt[Any]:
    return QueryAttempt.retry(Failure(kind, CONNECTOR_ID, operation, message), after_seconds)


def _reject_json_constant(_token: str) -> Never:
    raise ValueError("Square returned a non-JSON numeric constant")


def _decode_payment_page(document: Any) -> PaymentPage:
    document = _object(document)
    payments = document.get("payments")
    if payments is None:
        payments = []
    if not isinstance(payments, list):
        raise ValueError
    return PaymentPage(tuple(_decode_payment(payment) for payment in payments), _string(document, "cursor"))


def _decode_payment_envelope(document: Any) -> Payment:
    payment = _decode_payment(_object(document).get("payment") or {})
    if not payment.id:
        raise ValueError
    return payment


def _decode_payment(document: Any) -> Payment:
    document = _object(document)
    money = document.get("amount_money")
    money = _object({} if money is None else money)
    amount = money.get("amount")
    if amount is None:
        amount = 0
    if type(amount) is not int:
        raise ValueError
    return Payment(
        _string(document, "id"), _string(document, "status"), Money(amount, _string(money, "currency"))
    )


def _object(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError
    return value


def _string(document: dict[str, Any], name: str) -> str:
    value = document.get(name)
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ValueError
    return value


Config.__doc__ = "Square HTTP settings; zero or blank values use manifest defaults."
Credentials.__doc__ = "Square access token, resolved anew for every provider attempt."
